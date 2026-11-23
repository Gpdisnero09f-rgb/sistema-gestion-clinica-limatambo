class Persona:
    """Clase base que representa a una persona con atributos encapsulados."""

    def __init__(self, dni: str, nombre: str, edad: int) -> None:
        self._dni = self._validar_dni(dni)
        self._nombre = self._validar_nombre(nombre)
        self._edad = self._validar_edad(edad)

    @staticmethod
    def _validar_dni(dni: str) -> str:
        dni_limpio = str(dni).strip()
        if not (dni_limpio.isdigit() and len(dni_limpio) == 8):
            raise ValueError("El DNI debe tener exactamente 8 dígitos numéricos.")
        return dni_limpio

    @staticmethod
    def _validar_nombre(nombre: str) -> str:
        nombre_limpio = str(nombre).strip()
        if not nombre_limpio:
            raise ValueError("El nombre no puede estar vacío ni ser solo numérico.")
        return nombre_limpio

    @staticmethod
    def _validar_edad(edad: int) -> int:
        if isinstance(edad, bool) or not isinstance(edad, int) or not (1 <= edad <= 120):
            raise ValueError("La edad debe ser un número entero entre 1 y 120.")
        return edad

    @property
    def dni(self) -> str:
        return self._dni

    @property
    def dni_enmascarado(self) -> str:
        """Devuelve el DNI parcialmente oculto para evitar exposición en texto plano."""
        return f"*****{self._dni[-3:]}"

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, nuevo_nombre: str) -> None:
        self._nombre = self._validar_nombre(nuevo_nombre)

    @property
    def edad(self) -> int:
        return self._edad

    @edad.setter
    def edad(self, nueva_edad: int) -> None:
        self._edad = self._validar_edad(nueva_edad)

    def mostrar_datos(self) -> str:
        return f"DNI: {self.dni_enmascarado} | Nombre: {self._nombre} | Edad: {self._edad} años"