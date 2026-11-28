from .persona import Persona, ValidacionError

class PersonalSalud(Persona):
    def __init__(self, dni, nombre, edad, cargo, especialidad="General"):
        super().__init__(dni, nombre, edad)
        if cargo not in ("Médico", "Enfermero/a", "Técnico"):
            raise ValidacionError("Cargo inválido.")
        self.cargo, self.especialidad = cargo, especialidad

    def mostrar_datos(self) -> str:
        return f"{super().mostrar_datos()} | {self.cargo} ({self.especialidad})"

    def to_dict(self) -> dict:
        return {"dni": self.dni, "nombre": self.nombre, "edad": self.edad,
                "cargo": self.cargo, "especialidad": self.especialidad}
