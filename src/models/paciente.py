from src.models.persona import Persona


class Paciente(Persona):
    """Representa a un paciente de la Clínica Limatambo heredando de Persona"""

    CONDICIONES_VALIDAS = ("Urgente", "Estable")

    def __init__(self, dni: str, nombre: str, edad: int, condicion: str, sintomas: str) -> None:
        super().__init__(dni, nombre, edad)
        self._condicion = self._validar_condicion(condicion)
        self._sintomas = self._validar_sintomas(sintomas)

    @staticmethod
    def _validar_condicion(condicion: str) -> str:
        normalizada = str(condicion).strip().capitalize()
        if normalizada not in Paciente.CONDICIONES_VALIDAS:
            raise ValueError("La condición debe ser 'Urgente' o 'Estable'.")
        return normalizada

    @staticmethod
    def _validar_sintomas(sintomas: str) -> str:
        sintomas_limpios = str(sintomas).strip()
        if not sintomas_limpios:
            raise ValueError("Los síntomas principales no pueden estar vacíos.")
        return sintomas_limpios

    @property
    def condicion(self) -> str:
        return self._condicion

    @condicion.setter
    def condicion(self, nueva_condicion: str) -> None:
        self._condicion = self._validar_condicion(nueva_condicion)

    @property
    def sintomas(self) -> str:
        return self._sintomas

    @sintomas.setter
    def sintomas(self, nuevos_sintomas: str) -> None:
        self._sintomas = self._validar_sintomas(nuevos_sintomas)

    def es_urgente(self) -> bool:
        return self._condicion == "Urgente"

    def resumen_seguro(self) -> str:
        """Muestra datos básicos sin exponer el DNI completo ni detalle clínico sensible."""
        return (
            f"ID: {self.dni_enmascarado} | Nombre: {self._nombre} | "
            f"Edad: {self._edad} | Condición: {self._condicion}"
        )

    def mostrar_datos(self) -> str:
        return (
            f"DNI: {self.dni_enmascarado} | Nombre: {self._nombre} | "
            f"Edad: {self._edad} años | Condición: {self._condicion} | Síntomas: {self._sintomas}"
        )

    def __str__(self) -> str:
        return self.mostrar_datos()


class PersonalSalud(Persona):
    """Representa al personal de salud para evidenciar herencia y polimorfismo"""

    def __init__(self, dni: str, nombre: str, edad: int, cargo: str, especialidad: str) -> None:
        super().__init__(dni, nombre, edad)
        self.cargo = cargo
        self.especialidad = especialidad

    def mostrar_datos(self) -> str:
        return (
            f"Personal: {self._nombre} ({self.dni_enmascarado}) | "
            f"Cargo: {self.cargo} | Especialidad: {self.especialidad}"
        )


class PacienteFactory:
    """Patrón Factory para construir y validar objetos Paciente de forma centralizada"""

    @staticmethod
    def crear_paciente(
        dni: str, nombre: str, edad: int, condicion: str, sintomas: str
    ) -> Paciente:
        return Paciente(
            dni=dni,
            nombre=nombre,
            edad=edad,
            condicion=condicion,
            sintomas=sintomas,
        )