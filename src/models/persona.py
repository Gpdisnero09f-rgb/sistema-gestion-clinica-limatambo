import re

class ValidacionError(ValueError):
    """Dato de entrada que no cumple las reglas de negocio."""

class Persona:
    def __init__(self, dni, nombre, edad):
        self._dni = self.validar_dni(dni)
        self._nombre = self.validar_nombre(nombre)
        self._edad = self.validar_edad(edad)

    @staticmethod
    def validar_dni(dni) -> str:
        if not isinstance(dni, str) or not re.fullmatch(r"[0-9]{8}", dni):
            raise ValidacionError("El DNI debe tener exactamente 8 dígitos numéricos.")
        return dni

    @staticmethod
    def validar_nombre(nombre) -> str:
        if not isinstance(nombre, str) or not nombre.strip():
            raise ValidacionError("El nombre no puede estar vacío.")
        n = " ".join(nombre.split())
        if len(n) > 100 or not re.fullmatch(r"[^\W\d_]+(?: [^\W\d_]+)*", n):
            raise ValidacionError("El nombre solo admite letras y espacios (máx. 100 caracteres).")
        return n

    @staticmethod
    def validar_edad(edad) -> int:
        if isinstance(edad, bool) or not isinstance(edad, int) or not 0 <= edad <= 120:
            raise ValidacionError("La edad debe ser un entero entre 0 y 120.")
        return edad

    @property
    def dni(self): return self._dni
    @property
    def nombre(self): return self._nombre
    @nombre.setter
    def nombre(self, nuevo): self._nombre = self.validar_nombre(nuevo)
    @property
    def edad(self): return self._edad

    @property
    def dni_enmascarado(self) -> str:
        return self._dni[:2] + "****" + self._dni[-2:]

    def mostrar_datos(self) -> str:
        return f"DNI: {self.dni_enmascarado} | Nombre: {self._nombre} | Edad: {self._edad}"
