import pytest
from src.models.paciente import PacienteFactory
from src.services.clinica_service import ClinicaService


@pytest.fixture(autouse=True)
def limpiar_servicio():
    servicio = ClinicaService()
    servicio.limpiar_registros()
    yield
    servicio.limpiar_registros()


def test_registro_y_busqueda():
    servicio = ClinicaService()
    paciente = PacienteFactory.crear_paciente(
        "74839201", "Ana Gomez", 25, "Urgente", "Fiebre alta"
    )
    servicio.registrar_paciente(paciente)

    encontrado = servicio.buscar_por_dni("74839201")
    assert encontrado is not None
    assert encontrado.nombre == "Ana Gomez"
    assert encontrado.dni_enmascarado == "*****201"


def test_bloqueo_dni_duplicado():
    servicio = ClinicaService()
    p1 = PacienteFactory.crear_paciente("12345678", "Juan Perez", 40, "Estable", "Control")
    p2 = PacienteFactory.crear_paciente("12345678", "Maria Lopez", 30, "Urgente", "Dolor")

    servicio.registrar_paciente(p1)
    with pytest.raises(ValueError):
        servicio.registrar_paciente(p2)


def test_validacion_dni_invalido():
    with pytest.raises(ValueError):
        PacienteFactory.crear_paciente("123", "Carlos Ruiz", 20, "Estable", "Chequeo")


def test_filtrado_y_estadisticas():
    servicio = ClinicaService()
    servicio.registrar_paciente(
        PacienteFactory.crear_paciente("11111111", "Luis Diaz", 20, "Urgente", "Dolor agudo")
    )
    servicio.registrar_paciente(
        PacienteFactory.crear_paciente("22222222", "Rosa Vega", 40, "Estable", "Consulta")
    )

    urgentes = servicio.filtrar_por_condicion("Urgente")
    stats = servicio.obtener_estadisticas()

    assert len(urgentes) == 1
    assert stats["total"] == 2
    assert stats["urgentes"] == 1
    assert stats["estables"] == 1
    assert stats["edad_promedio"] == 30.0