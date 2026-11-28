import pytest
from src.security.auth import AuthService, AutenticacionError, CuentaBloqueada, AccesoDenegado, SesionExpirada
from src.security.roles import Rol
from src.security.audit import AuditLog
from src.services.clinica_service import ClinicaService

@pytest.mark.parametrize("pw", ["corta1A", "sinmayus123", "SINMINUS123", "SinNumeros", ""])
def test_politica_password(pw):
    with pytest.raises(ValueError): AuthService.validar_password(pw)

def test_login_correcto_y_incorrecto(entorno):
    with pytest.raises(AutenticacionError): entorno.auth.login("medico1", "mala")
    with pytest.raises(AutenticacionError): entorno.auth.login("noexiste", "Clave2026x")
    assert entorno.auth.login("MEDICO1", "Clave2026x").rol == Rol.MEDICO

def test_password_no_se_guarda_en_claro(entorno):
    u = entorno.auth._usuarios["medico1"]
    assert b"Clave2026x" not in u.hash_pw and len(u.sal) == 16

def test_hashes_distintos_misma_clave(entorno):
    a, b = entorno.auth._usuarios["medico1"], entorno.auth._usuarios["recep1"]
    assert a.hash_pw != b.hash_pw

def test_bloqueo_por_intentos_y_desbloqueo(entorno, reloj):
    for _ in range(3):
        with pytest.raises(AutenticacionError): entorno.auth.login("enf1", "x")
    with pytest.raises(CuentaBloqueada): entorno.auth.login("enf1", "Clave2026x")
    reloj.t += 301
    assert entorno.auth.login("enf1", "Clave2026x").activa()

def test_sesion_expira(entorno, reloj):
    reloj.t += 901
    assert not entorno.medico.activa()
    with pytest.raises(SesionExpirada): entorno.srv.listar_pacientes(entorno.medico)

def test_logout_invalida_sesion(entorno):
    entorno.auth.logout(entorno.recep)
    with pytest.raises(SesionExpirada): entorno.srv.listar_pacientes(entorno.recep)

def test_sesion_none_rechazada(entorno):
    with pytest.raises(SesionExpirada): entorno.srv.listar_pacientes(None)

def test_admin_inicial_solo_una_vez(entorno):
    with pytest.raises(AccesoDenegado): entorno.auth.crear_usuario_inicial("otro", "Clave2026x")

def test_usuario_duplicado_y_nombre_invalido(entorno):
    with pytest.raises(ValueError): entorno.auth.crear_usuario(entorno.admin, "MEDICO1", "Clave2026x", Rol.MEDICO)
    with pytest.raises(ValueError): entorno.auth.crear_usuario(entorno.admin, "a b", "Clave2026x", Rol.MEDICO)

def test_solo_admin_crea_usuarios(entorno):
    with pytest.raises(AccesoDenegado): entorno.auth.crear_usuario(entorno.medico, "x_user", "Clave2026x", Rol.ADMIN)

# ---- control de roles (matriz) ----
def test_recepcion_no_ve_historial(entorno):
    with pytest.raises(AccesoDenegado): entorno.srv.ver_historial(entorno.recep, "74839201")

def test_enfermeria_no_registra_ni_agenda(entorno):
    with pytest.raises(AccesoDenegado): entorno.srv.registrar_paciente(entorno.enf, "11111111", "Luis", 30, "Estable", "tos")
    with pytest.raises(AccesoDenegado): entorno.srv.agendar_cita(entorno.enf, "74839201", "40111222", entorno.futuro)

def test_medico_no_gestiona_inventario_ni_auditoria(entorno):
    with pytest.raises(AccesoDenegado): entorno.srv.registrar_medicamento(entorno.medico, "X", "X", 1)
    with pytest.raises(AccesoDenegado): entorno.srv.ver_auditoria(entorno.medico)

def test_sintomas_solo_visibles_para_rol_clinico(entorno):
    assert "sintomas" not in entorno.srv.buscar_por_dni(entorno.recep, "74839201")
    assert entorno.srv.buscar_por_dni(entorno.medico, "74839201")["sintomas"] == "Fiebre alta"

def test_listado_enmascara_dni(entorno):
    v = entorno.srv.listar_pacientes(entorno.recep)[0]
    assert v["dni"] == "74****01" and "sintomas" not in v

# ---- auditoría ----
def test_auditoria_registra_ok_denegado_y_error(entorno):
    s = entorno.srv
    with pytest.raises(AccesoDenegado): s.ver_historial(entorno.recep, "74839201")
    with pytest.raises(Exception): s.registrar_paciente(entorno.recep, "74839201", "Dup", 20, "Estable", "x")
    res = {e["resultado"] for e in s.auditoria.entradas()}
    assert {"OK", "DENEGADO", "ERROR:DuplicadoError"} <= res

def test_auditoria_integra_y_detecta_manipulacion(entorno):
    a = entorno.srv.auditoria
    assert a.verificar_integridad()
    a._entradas[2]["resultado"] = "OK"; a._entradas[2]["usuario"] = "otro"
    assert not a.verificar_integridad()

def test_auditoria_detecta_borrado_intermedio():
    a = AuditLog()
    for i in range(5): a.registrar("u", "x", "r", "OK")
    del a._entradas[2]
    assert not a.verificar_integridad()

def test_auditoria_no_guarda_contrasenas(entorno):
    texto = str(entorno.srv.auditoria.entradas())
    assert "Clave2026x" not in texto and "Admin2026x" not in texto
