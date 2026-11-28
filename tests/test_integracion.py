"""Flujos completos entre módulos: paciente → cita → atención → historial → inventario."""
import pytest
from datetime import datetime, timedelta
from src.models.persona import ValidacionError
from src.models.inventario import StockInsuficiente
from src.services.clinica_service import (DuplicadoError, NoEncontradoError, ConflictoAgendaError,
                                          RespaldoCorruptoError, ClinicaService)
from src.security.auth import AccesoDenegado

def test_flujo_completo_registro_a_historial(entorno):
    s, e = entorno.srv, entorno
    cita = s.agendar_cita(e.recep, "74839201", "40111222", e.futuro)
    at = s.atender_cita(e.medico, cita.id, "Faringitis", "Reposo e hidratación", {"PARA500": 6})
    assert at.diagnostico == "Faringitis"
    h = s.ver_historial(e.medico, "74839201")
    assert len(h) == 1 and h[0]["medicamentos"] == {"PARA500": 6}
    assert s.citas_de_paciente(e.recep, "74839201")[0]["estado"] == "atendida"
    assert s._inventario._items["PARA500"].stock == 14

def test_atender_con_stock_insuficiente_no_deja_rastro(entorno):
    s, e = entorno.srv, entorno
    cita = s.agendar_cita(e.recep, "74839201", "40111222", e.futuro)
    with pytest.raises(StockInsuficiente): s.atender_cita(e.medico, cita.id, "Dx", "Tx", {"PARA500": 999})
    assert s.ver_historial(e.medico, "74839201") == []
    assert s._citas[cita.id].estado == "programada"
    assert s._inventario._items["PARA500"].stock == 20

def test_no_se_atiende_dos_veces_ni_cancelada(entorno):
    s, e = entorno.srv, entorno
    c1 = s.agendar_cita(e.recep, "74839201", "40111222", e.futuro)
    s.atender_cita(e.medico, c1.id, "Dx", "Tx")
    with pytest.raises(ValidacionError): s.atender_cita(e.medico, c1.id, "Dx", "Tx")
    c2 = s.agendar_cita(e.recep, "74839201", "40111222", e.futuro + timedelta(hours=3))
    s.cancelar_cita(e.recep, c2.id)
    with pytest.raises(ValidacionError): s.atender_cita(e.medico, c2.id, "Dx", "Tx")
    with pytest.raises(ValidacionError): s.cancelar_cita(e.recep, c2.id)

def test_conflicto_de_agenda_y_liberacion_por_cancelacion(entorno):
    s, e = entorno.srv, entorno
    c = s.agendar_cita(e.recep, "74839201", "40111222", e.futuro)
    with pytest.raises(ConflictoAgendaError): s.agendar_cita(e.recep, "74839201", "40111222", e.futuro + timedelta(minutes=10))
    s.agendar_cita(e.recep, "74839201", "40111222", e.futuro + timedelta(minutes=30))   # límite permitido
    s.cancelar_cita(e.recep, c.id)

def test_citas_errores(entorno):
    s, e = entorno.srv, entorno
    with pytest.raises(NoEncontradoError): s.agendar_cita(e.recep, "99999999", "40111222", e.futuro)
    with pytest.raises(NoEncontradoError): s.agendar_cita(e.recep, "74839201", "99999999", e.futuro)
    with pytest.raises(ValidacionError): s.agendar_cita(e.recep, "74839201", "40111222", datetime.now() - timedelta(days=1))
    with pytest.raises(ValidacionError): s.agendar_cita(e.recep, "74839201", "40111222", "mañana")
    with pytest.raises(NoEncontradoError): s.cancelar_cita(e.recep, 999)

def test_agendar_con_personal_no_medico_falla(entorno):
    s, e = entorno.srv, entorno
    s.registrar_personal(e.admin, "40999888", "Lucia Diaz", 30, "Enfermero/a")
    with pytest.raises(NoEncontradoError): s.agendar_cita(e.recep, "74839201", "40999888", e.futuro)

def test_duplicados(entorno):
    with pytest.raises(DuplicadoError): entorno.srv.registrar_paciente(entorno.recep, "74839201", "Otra", 30, "Estable", "x")
    with pytest.raises(DuplicadoError): entorno.srv.registrar_personal(entorno.admin, "40111222", "Rosa", 40, "Médico")

def test_estadisticas_vacias_y_con_datos(entorno):
    s, e = entorno.srv, entorno
    s.registrar_paciente(e.recep, "12345678", "Juan Perez", 41, "Estable", "Control")
    assert s.obtener_estadisticas(e.medico) == {"total": 2, "urgentes": 1, "estables": 1, "edad_promedio": 33.0}
    ClinicaService.reiniciar()
    nuevo = ClinicaService()
    assert nuevo._pacientes == {}

def test_estadisticas_sin_pacientes_no_divide_por_cero(entorno):
    entorno.srv._pacientes.clear()
    assert entorno.srv.obtener_estadisticas(entorno.medico)["edad_promedio"] == 0.0

def test_filtro_case_insensitive(entorno):
    assert len(entorno.srv.filtrar_por_condicion(entorno.enf, " URGENTE ")) == 1
    assert entorno.srv.filtrar_por_condicion(entorno.enf, "inexistente") == []

def test_resumen_atenciones(entorno):
    s, e = entorno.srv, entorno
    c = s.agendar_cita(e.recep, "74839201", "40111222", e.futuro); s.atender_cita(e.medico, c.id, "Dx", "Tx")
    c2 = s.agendar_cita(e.recep, "74839201", "40111222", e.futuro + timedelta(hours=2)); s.cancelar_cita(e.recep, c2.id)
    r = s.resumen_atenciones(e.medico)
    assert r["citas_por_estado"] == {"programada": 0, "atendida": 1, "cancelada": 1}
    assert r["atenciones_por_medico"] == {"40111222": 1}

def test_inventario_alertas_y_reposicion(entorno):
    s, e = entorno.srv, entorno
    s.dispensar(e.enf, {"PARA500": 16})
    assert s.alertas_stock_bajo(e.medico)[0]["stock"] == 4
    assert s.reponer_stock(e.admin, "PARA500", 30) == 34
    assert s.alertas_stock_bajo(e.medico) == []

def test_singleton_misma_instancia(entorno):
    assert ClinicaService() is entorno.srv

# ---- respaldo cifrado ----
def test_respaldo_cifrado_ida_y_vuelta(entorno, tmp_path):
    s, e = entorno.srv, entorno
    c = s.agendar_cita(e.recep, "74839201", "40111222", e.futuro); s.atender_cita(e.medico, c.id, "Faringitis", "Reposo", {"PARA500": 2})
    f = tmp_path / "respaldo.bin"
    s.exportar_respaldo(e.admin, f)
    crudo = f.read_bytes()
    assert b"Ana Gomez" not in crudo and b"Faringitis" not in crudo
    s._pacientes.clear(); s._historiales.clear(); s._citas.clear()
    s.importar_respaldo(e.admin, f)
    assert s.ver_historial(e.medico, "74839201")[0]["diagnostico"] == "Faringitis"
    assert s._inventario._items["PARA500"].stock == 18 and s._sig_cita == 2

def test_respaldo_alterado_es_rechazado(entorno, tmp_path):
    f = tmp_path / "r.bin"; entorno.srv.exportar_respaldo(entorno.admin, f)
    b = bytearray(f.read_bytes()); b[40] ^= 0xFF; f.write_bytes(bytes(b))
    with pytest.raises(RespaldoCorruptoError): entorno.srv.importar_respaldo(entorno.admin, f)
    assert "74839201" in entorno.srv._pacientes          # el estado no se corrompe

def test_respaldo_inexistente_y_permiso(entorno, tmp_path):
    with pytest.raises(FileNotFoundError): entorno.srv.importar_respaldo(entorno.admin, tmp_path / "no.bin")
    with pytest.raises(AccesoDenegado): entorno.srv.exportar_respaldo(entorno.medico, tmp_path / "x.bin")
