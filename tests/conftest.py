import pytest
from datetime import datetime, timedelta
from src.services.clinica_service import ClinicaService
from src.security.auth import AuthService
from src.security.roles import Rol

class Reloj:
    def __init__(self): self.t = 1_000_000.0
    def __call__(self): return self.t

@pytest.fixture
def reloj(): return Reloj()

@pytest.fixture
def entorno(reloj):
    ClinicaService.reiniciar()
    srv = ClinicaService()
    auth = AuthService(srv.auditoria, reloj=reloj)
    auth.crear_usuario_inicial("admin", "Admin2026x")
    admin = auth.login("admin", "Admin2026x")
    for u, r in (("medico1", Rol.MEDICO), ("recep1", Rol.RECEPCION), ("enf1", Rol.ENFERMERIA)):
        auth.crear_usuario(admin, u, "Clave2026x", r)
    class E: pass
    e = E()
    e.srv, e.auth, e.admin = srv, auth, admin
    e.medico, e.recep, e.enf = (auth.login(u, "Clave2026x") for u in ("medico1", "recep1", "enf1"))
    e.futuro = datetime.now() + timedelta(days=2)
    srv.registrar_personal(admin, "40111222", "Rosa Quispe", 40, "Médico", "Medicina General")
    srv.registrar_medicamento(admin, "PARA500", "Paracetamol 500 mg", 20, 5)
    srv.registrar_paciente(e.recep, "74839201", "Ana Gomez", 25, "Urgente", "Fiebre alta")
    return e
