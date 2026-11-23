from functools import reduce
from typing import Optional
from src.models.paciente import Paciente


class ClinicaService:
    """Servicio con patrón Singleton que administra los registros de pacientes."""

    _instancia: Optional["ClinicaService"] = None

    def __new__(cls) -> "ClinicaService":
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._pacientes: list[Paciente] = []
        return cls._instancia

    def registrar_paciente(self, paciente: Paciente) -> Paciente:
        if not isinstance(paciente, Paciente):
            raise TypeError("Solo se pueden registrar objetos de tipo Paciente.")

        if self.buscar_por_dni(paciente.dni) is not None:
            raise ValueError(
                f"Ya existe un paciente registrado con el DNI {paciente.dni_enmascarado}."
            )

        self._pacientes.append(paciente)
        return paciente

    def obtener_todos(self) -> list[Paciente]:
        """Devuelve una copia superficial para proteger la lista interna."""
        return list(self._pacientes)

    def buscar_por_dni(self, dni: str) -> Optional[Paciente]:
        dni_buscado = str(dni).strip()
        coincidencias = list(filter(lambda p: p.dni == dni_buscado, self._pacientes))
        return coincidencias[0] if coincidencias else None

    def filtrar_por_condicion(self, condicion: str) -> list[Paciente]:
        """Filtra pacientes por condición ('Urgente' o 'Estable') usando filter()."""
        condicion_objetivo = str(condicion).strip().lower()
        if condicion_objetivo not in ("urgente", "estable"):
            raise ValueError("La condición de filtro debe ser 'Urgente' o 'Estable'.")
        return list(
            filter(lambda p: p.condicion.lower() == condicion_objetivo, self._pacientes)
        )

    def obtener_estadisticas(self) -> dict[str, float | int]:
        """Calcula métricas usando filter(), map() y reduce()."""
        total = len(self._pacientes)
        if total == 0:
            return {
                "total": 0,
                "urgentes": 0,
                "estables": 0,
                "edad_promedio": 0.0,
            }

        urgentes = len(list(filter(lambda p: p.es_urgente(), self._pacientes)))
        estables = len(list(filter(lambda p: not p.es_urgente(), self._pacientes)))
        edades = list(map(lambda p: p.edad, self._pacientes))
        suma_edades = reduce(lambda acumulado, edad: acumulado + edad, edades, 0)
        edad_promedio = round(suma_edades / total, 2)

        return {
            "total": total,
            "urgentes": urgentes,
            "estables": estables,
            "edad_promedio": edad_promedio,
        }

    def limpiar_registros(self) -> None:
        """Limpia la colección en memoria (útil para pruebas)."""
        self._pacientes.clear()

def test_singleton_clinica_service():
    instancia_a = ClinicaService()
    instancia_b = ClinicaService()
    assert instancia_a is instancia_b


def test_validacion_edad_fuera_de_rango():
    with pytest.raises(ValueError):
        PacienteFactory.crear_paciente(
            "87654321", "Pedro Diaz", 0, "Estable", "Control general"
        )