from datetime import datetime
from .persona import ValidacionError

ESTADOS = ("programada", "atendida", "cancelada")

class Cita:
    def __init__(self, id_cita: int, dni_paciente: str, dni_medico: str, fecha: datetime, estado="programada"):
        if not isinstance(fecha, datetime):
            raise ValidacionError("La fecha de la cita es inválida.")
        if estado not in ESTADOS:
            raise ValidacionError("Estado de cita inválido.")
        self.id, self.dni_paciente, self.dni_medico = id_cita, dni_paciente, dni_medico
        self.fecha, self.estado = fecha, estado

    def to_dict(self) -> dict:
        return {"id": self.id, "dni_paciente": self.dni_paciente, "dni_medico": self.dni_medico,
                "fecha": self.fecha.isoformat(), "estado": self.estado}

    @staticmethod
    def desde_dict(d: dict) -> "Cita":
        return Cita(d["id"], d["dni_paciente"], d["dni_medico"], datetime.fromisoformat(d["fecha"]), d["estado"])
