from .persona import Persona, ValidacionError
from ..security.crypto import get_cifrador

CONDICIONES = ("Urgente", "Estable")

class Paciente(Persona):
    def __init__(self, dni, nombre, edad, condicion, sintomas):
        super().__init__(dni, nombre, edad)
        c = str(condicion).strip().capitalize()
        if c not in CONDICIONES:
            raise ValidacionError("La condición debe ser Urgente o Estable.")
        if not isinstance(sintomas, str) or not sintomas.strip() or len(sintomas) > 500:
            raise ValidacionError("Los síntomas son obligatorios (máx. 500 caracteres).")
        self._condicion = c
        self._sintomas_cif = get_cifrador().cifrar(sintomas.strip())   # cifrado en reposo

    @property
    def condicion(self): return self._condicion
    @property
    def sintomas(self) -> str: return get_cifrador().descifrar(self._sintomas_cif)
    def es_urgente(self) -> bool: return self._condicion == "Urgente"

    def mostrar_datos(self) -> str:  # polimorfismo: no expone síntomas
        return f"{super().mostrar_datos()} | Condición: {self._condicion}"

    def to_dict(self) -> dict:
        return {"dni": self.dni, "nombre": self.nombre, "edad": self.edad,
                "condicion": self.condicion, "sintomas": self.sintomas}

class PacienteFactory:
    @staticmethod
    def crear(dni, nombre, edad, condicion, sintomas) -> Paciente:
        return Paciente(dni, nombre, edad, condicion, sintomas)

    @staticmethod
    def desde_dict(d: dict) -> Paciente:
        return Paciente(d["dni"], d["nombre"], d["edad"], d["condicion"], d["sintomas"])
