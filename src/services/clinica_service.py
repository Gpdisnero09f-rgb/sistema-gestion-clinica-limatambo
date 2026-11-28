"""Servicio central (Singleton + Fachada). Cada operación exige sesión válida y permiso por rol, y queda auditada."""
import json
from datetime import datetime, timedelta
from functools import reduce, wraps
from cryptography.fernet import InvalidToken

from ..models.persona import ValidacionError
from ..models.paciente import Paciente, PacienteFactory
from ..models.personal import PersonalSalud
from ..models.cita import Cita
from ..models.historial import Atencion
from ..models.inventario import Inventario, Medicamento
from ..security.audit import AuditLog
from ..security.auth import AccesoDenegado, SesionExpirada
from ..security.crypto import get_cifrador

class DuplicadoError(ValidacionError): pass
class NoEncontradoError(LookupError): pass
class ConflictoAgendaError(ValidacionError): pass
class RespaldoCorruptoError(Exception): pass

DURACION_CITA = timedelta(minutes=30)

def requiere(permiso: str):
    def deco(fn):
        @wraps(fn)
        def wrapper(self, sesion, *a, **k):
            usuario = getattr(sesion, "usuario", "?")
            if sesion is None or not sesion.activa():
                self.auditoria.registrar(usuario, fn.__name__, permiso, "SESION_INVALIDA")
                raise SesionExpirada("Sesión inválida o expirada. Inicie sesión nuevamente.")
            if not sesion.tiene_permiso(permiso):
                self.auditoria.registrar(usuario, fn.__name__, permiso, "DENEGADO")
                raise AccesoDenegado(f"El rol {sesion.rol.value} no tiene el permiso {permiso}.")
            try:
                r = fn(self, sesion, *a, **k)
            except Exception as e:
                self.auditoria.registrar(usuario, fn.__name__, permiso, f"ERROR:{type(e).__name__}")
                raise
            self.auditoria.registrar(usuario, fn.__name__, permiso, "OK")
            return r
        return wrapper
    return deco

class ClinicaService:
    _instancia = None

    def __new__(cls):
        if cls._instancia is None:
            obj = super().__new__(cls)
            obj._inicializar()
            cls._instancia = obj
        return cls._instancia

    @classmethod
    def reiniciar(cls):
        cls._instancia = None

    def _inicializar(self):
        self._pacientes: dict[str, Paciente] = {}        # índice por DNI: búsqueda O(1)
        self._personal: dict[str, PersonalSalud] = {}
        self._citas: dict[int, Cita] = {}
        self._historiales: dict[str, list[Atencion]] = {}
        self._inventario = Inventario()
        self._sig_cita = 1
        self.auditoria = AuditLog()
        self.ahora = datetime.now                        # inyectable en pruebas

    # ---------- Pacientes ----------
    @requiere("paciente:registrar")
    def registrar_paciente(self, sesion, dni, nombre, edad, condicion, sintomas) -> Paciente:
        if dni in self._pacientes:
            raise DuplicadoError("El DNI ingresado ya pertenece a un paciente registrado.")
        p = PacienteFactory.crear(dni, nombre, edad, condicion, sintomas)
        self._pacientes[dni] = p
        return p

    @staticmethod
    def _vista(p: Paciente, con_sintomas: bool) -> dict:
        v = {"dni": p.dni_enmascarado, "nombre": p.nombre, "edad": p.edad, "condicion": p.condicion}
        if con_sintomas:
            v["sintomas"] = p.sintomas
        return v

    @requiere("paciente:listar")
    def listar_pacientes(self, sesion) -> list[dict]:
        return [self._vista(p, False) for p in self._pacientes.values()]

    @requiere("paciente:ver")
    def buscar_por_dni(self, sesion, dni) -> dict | None:
        p = self._pacientes.get(dni)
        return self._vista(p, sesion.tiene_permiso("historial:ver")) if p else None

    @requiere("paciente:listar")
    def filtrar_por_condicion(self, sesion, condicion) -> list[dict]:
        cond = str(condicion).strip().lower()
        return list(map(lambda p: self._vista(p, False),
                        filter(lambda p: p.condicion.lower() == cond, self._pacientes.values())))

    @requiere("estadisticas:ver")
    def obtener_estadisticas(self, sesion) -> dict:
        ps = list(self._pacientes.values())
        total = len(ps)
        suma_edad = reduce(lambda a, p: a + p.edad, ps, 0)
        urg = len(list(filter(Paciente.es_urgente, ps)))
        return {"total": total, "urgentes": urg, "estables": total - urg,
                "edad_promedio": round(suma_edad / total, 1) if total else 0.0}

    # ---------- Personal ----------
    @requiere("personal:gestionar")
    def registrar_personal(self, sesion, dni, nombre, edad, cargo, especialidad="General") -> PersonalSalud:
        if dni in self._personal:
            raise DuplicadoError("El personal ya está registrado.")
        self._personal[dni] = PersonalSalud(dni, nombre, edad, cargo, especialidad)
        return self._personal[dni]

    # ---------- Citas ----------
    @requiere("cita:agendar")
    def agendar_cita(self, sesion, dni_paciente, dni_medico, fecha: datetime) -> Cita:
        if dni_paciente not in self._pacientes:
            raise NoEncontradoError("Paciente no registrado.")
        m = self._personal.get(dni_medico)
        if m is None or m.cargo != "Médico":
            raise NoEncontradoError("Médico no registrado.")
        if not isinstance(fecha, datetime) or fecha <= self.ahora():
            raise ValidacionError("La fecha de la cita debe ser futura.")
        for c in self._citas.values():
            if c.dni_medico == dni_medico and c.estado == "programada" and abs(c.fecha - fecha) < DURACION_CITA:
                raise ConflictoAgendaError("El médico ya tiene una cita en ese horario.")
        cita = Cita(self._sig_cita, dni_paciente, dni_medico, fecha)
        self._citas[cita.id] = cita
        self._sig_cita += 1
        return cita

    def _cita(self, id_cita) -> Cita:
        if id_cita not in self._citas:
            raise NoEncontradoError("Cita inexistente.")
        return self._citas[id_cita]

    @requiere("cita:cancelar")
    def cancelar_cita(self, sesion, id_cita) -> Cita:
        c = self._cita(id_cita)
        if c.estado != "programada":
            raise ValidacionError("Solo se pueden cancelar citas programadas.")
        c.estado = "cancelada"
        return c

    @requiere("cita:ver")
    def citas_de_paciente(self, sesion, dni) -> list[dict]:
        return [c.to_dict() for c in self._citas.values() if c.dni_paciente == dni]

    # ---------- Atención e historial ----------
    @requiere("cita:atender")
    def atender_cita(self, sesion, id_cita, diagnostico, tratamiento, medicamentos=None) -> Atencion:
        c = self._cita(id_cita)
        if c.estado != "programada":
            raise ValidacionError("La cita no está pendiente de atención.")
        at = Atencion(c.id, c.dni_paciente, c.dni_medico, self.ahora(), diagnostico, tratamiento, medicamentos)
        if medicamentos:
            self._inventario.dispensar(medicamentos)       # si falla, no se registra nada
        self._historiales.setdefault(c.dni_paciente, []).append(at)
        c.estado = "atendida"
        return at

    @requiere("historial:ver")
    def ver_historial(self, sesion, dni) -> list[dict]:
        if dni not in self._pacientes:
            raise NoEncontradoError("Paciente no registrado.")
        return [a.to_dict() for a in self._historiales.get(dni, [])]

    @requiere("estadisticas:ver")
    def resumen_atenciones(self, sesion) -> dict:
        por_estado = {e: 0 for e in ("programada", "atendida", "cancelada")}
        for c in self._citas.values():
            por_estado[c.estado] += 1
        por_medico: dict[str, int] = {}
        for lista in self._historiales.values():
            for a in lista:
                por_medico[a.dni_medico] = por_medico.get(a.dni_medico, 0) + 1
        return {"citas_por_estado": por_estado, "atenciones_por_medico": por_medico}

    # ---------- Inventario ----------
    @requiere("inventario:gestionar")
    def registrar_medicamento(self, sesion, codigo, nombre, stock, minimo=5) -> None:
        self._inventario.registrar(Medicamento(codigo, nombre, stock, minimo))

    @requiere("inventario:gestionar")
    def reponer_stock(self, sesion, codigo, cantidad) -> int:
        return self._inventario.agregar_stock(codigo, cantidad)

    @requiere("inventario:dispensar")
    def dispensar(self, sesion, pedido: dict) -> None:
        self._inventario.dispensar(pedido)

    @requiere("inventario:ver")
    def alertas_stock_bajo(self, sesion) -> list[dict]:
        return [m.to_dict() for m in self._inventario.stock_bajo()]

    # ---------- Auditoría y respaldo cifrado ----------
    @requiere("auditoria:ver")
    def ver_auditoria(self, sesion) -> list[dict]:
        return self.auditoria.entradas()

    @requiere("sistema:respaldo")
    def exportar_respaldo(self, sesion, ruta) -> None:
        datos = {"pacientes": [p.to_dict() for p in self._pacientes.values()],
                 "personal": [p.to_dict() for p in self._personal.values()],
                 "citas": [c.to_dict() for c in self._citas.values()],
                 "atenciones": [a.to_dict() for l in self._historiales.values() for a in l],
                 "inventario": [m.to_dict() for m in self._inventario.todos()]}
        with open(ruta, "wb") as f:
            f.write(get_cifrador().cifrar(json.dumps(datos)))

    @requiere("sistema:respaldo")
    def importar_respaldo(self, sesion, ruta) -> None:
        try:
            with open(ruta, "rb") as f:
                datos = json.loads(get_cifrador().descifrar(f.read()))
        except (ValueError, InvalidToken, json.JSONDecodeError) as e:
            raise RespaldoCorruptoError("El respaldo está alterado o la clave es incorrecta.") from e
        self._pacientes = {d["dni"]: PacienteFactory.desde_dict(d) for d in datos["pacientes"]}
        self._personal = {d["dni"]: PersonalSalud(**d) for d in datos["personal"]}
        self._citas = {d["id"]: Cita.desde_dict(d) for d in datos["citas"]}
        self._sig_cita = max(self._citas, default=0) + 1
        self._historiales = {}
        for d in datos["atenciones"]:
            self._historiales.setdefault(d["dni_paciente"], []).append(Atencion.desde_dict(d))
        self._inventario = Inventario()
        for d in datos["inventario"]:
            self._inventario.registrar(Medicamento(**d))
