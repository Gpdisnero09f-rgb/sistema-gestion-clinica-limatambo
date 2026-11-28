import pytest
from src.models.persona import Persona, ValidacionError
from src.models.paciente import Paciente
from src.models.inventario import Medicamento, Inventario, StockInsuficiente
from src.security.crypto import get_cifrador

# ---- Persona / Paciente (validaciones) ----
def test_dni_valido_y_enmascarado():
    p = Persona("74839201", "Ana Gomez", 25)
    assert p.dni_enmascarado == "74****01"

@pytest.mark.parametrize("dni", ["123", "1234567", "123456789", "abcdefgh", "1234567a", "", None, 12345678,
                                 "１２３４５６７８", " 12345678", "12345678\n"])
def test_dni_invalido_rechazado(dni):
    with pytest.raises(ValidacionError): Persona(dni, "Ana", 20)

@pytest.mark.parametrize("edad", [-1, 121, 999, "25", 25.5, None, True])
def test_edad_invalida(edad):
    with pytest.raises(ValidacionError): Persona("74839201", "Ana", edad)

@pytest.mark.parametrize("edad", [0, 120])
def test_edad_limites_validos(edad):
    assert Persona("74839201", "Ana", edad).edad == edad

@pytest.mark.parametrize("nombre", ["", "   ", "12345", "Ana123", "A" * 101, None, "Ana; DROP TABLE", "<script>"])
def test_nombre_invalido(nombre):
    with pytest.raises(ValidacionError): Persona("74839201", nombre, 20)

def test_nombre_con_tildes_y_espacios_extra():
    assert Persona("74839201", "  María   Ñañez ", 20).nombre == "María Ñañez"

def test_condicion_invalida_y_normalizacion():
    with pytest.raises(ValidacionError): Paciente("74839201", "Ana", 20, "Grave", "tos")
    assert Paciente("74839201", "Ana", 20, " urgente ", "tos").es_urgente()

def test_sintomas_cifrados_en_reposo():
    p = Paciente("74839201", "Ana", 20, "Estable", "dolor torácico")
    assert b"dolor" not in p._sintomas_cif
    assert p.sintomas == "dolor torácico"

def test_cifrado_detecta_manipulacion():
    c = get_cifrador(); tok = bytearray(c.cifrar("x")); tok[-3] ^= 1
    with pytest.raises(ValueError): c.descifrar(bytes(tok))

def test_mostrar_datos_no_expone_dni_ni_sintomas():
    t = Paciente("74839201", "Ana", 20, "Estable", "secreto").mostrar_datos()
    assert "74839201" not in t and "secreto" not in t

# ---- Inventario ----
def test_dispensar_descuenta_stock():
    i = Inventario(); i.registrar(Medicamento("A", "Amox", 10, 2)); i.dispensar({"A": 4})
    assert i._items["A"].stock == 6

def test_dispensar_es_atomico():
    i = Inventario(); i.registrar(Medicamento("A", "A", 10)); i.registrar(Medicamento("B", "B", 1))
    with pytest.raises(StockInsuficiente): i.dispensar({"A": 5, "B": 2})
    assert i._items["A"].stock == 10

@pytest.mark.parametrize("cant", [0, -3, 2.5, "3", True])
def test_cantidad_invalida(cant):
    i = Inventario(); i.registrar(Medicamento("A", "A", 10))
    with pytest.raises(ValidacionError): i.agregar_stock("A", cant)

def test_stock_bajo():
    i = Inventario(); i.registrar(Medicamento("A", "A", 3, 5)); i.registrar(Medicamento("B", "B", 50, 5))
    assert [m.codigo for m in i.stock_bajo()] == ["A"]
