from datetime import datetime
from .persona import ValidacionError
from ..security.crypto import get_cifrador

class Atencion:
    """Registro de una atención médica. Diagnóstico y tratamiento se guardan cifrados."""
    def __init__(self, id_cita, dni_paciente, dni_medico, fecha: datetime, diagnostico, tratamiento, medicamentos=None):
        if not diagnostico or not str(diagnostico).strip():
            raise ValidacionError("El diagnóstico es obligatorio.")
        c = get_cifrador()
        self.id_cita, self.dni_paciente, self.dni_medico, self.fecha = id_cita, dni_paciente, dni_medico, fecha
        self._diag = c.cifrar(str(diagnostico).strip())
        self._trat = c.cifrar(str(tratamiento or "").strip())
        self.medicamentos = dict(medicamentos or {})

    @property
    def diagnostico(self) -> str: return get_cifrador().descifrar(self._diag)
    @property
    def tratamiento(self) -> str: return get_cifrador().descifrar(self._trat)

    def to_dict(self) -> dict:
        return {"id_cita": self.id_cita, "dni_paciente": self.dni_paciente, "dni_medico": self.dni_medico,
                "fecha": self.fecha.isoformat(), "diagnostico": self.diagnostico,
                "tratamiento": self.tratamiento, "medicamentos": self.medicamentos}

    @staticmethod
    def desde_dict(d: dict) -> "Atencion":
        return Atencion(d["id_cita"], d["dni_paciente"], d["dni_medico"], datetime.fromisoformat(d["fecha"]),
                        d["diagnostico"], d["tratamiento"], d["medicamentos"])
