from datetime import datetime, timedelta
from src.services.clinica_service import ClinicaService
from src.security.auth import AuthService, AccesoDenegado, AutenticacionError
from src.security.roles import Rol
srv = ClinicaService(); au = AuthService(srv.auditoria)
au.crear_usuario_inicial("admin", "Admin2026x"); ad = au.login("admin", "Admin2026x")
au.crear_usuario(ad, "dra_quispe", "Clave2026x", Rol.MEDICO); au.crear_usuario(ad, "recep_ana", "Clave2026x", Rol.RECEPCION)
srv.registrar_personal(ad, "40111222", "Rosa Quispe", 40, "Médico", "Medicina General")
srv.registrar_medicamento(ad, "PARA500", "Paracetamol 500 mg", 20, 5)
rc = au.login("recep_ana", "Clave2026x"); md = au.login("dra_quispe", "Clave2026x")
print("--- 1. Registro por RECEPCION ---")
srv.registrar_paciente(rc, "74839201", "Ana Gomez", 25, "Urgente", "Fiebre alta y dolor torácico")
srv.registrar_paciente(rc, "48392019", "Carlos Perez", 16, "Estable", "Control rutinario")
for v in srv.listar_pacientes(rc): print(v)
print("--- 2. Acceso denegado por rol ---")
try: srv.ver_historial(rc, "74839201")
except AccesoDenegado as e: print("[Acceso denegado]", e)
print("--- 3. Cita, atención e historial (MEDICO) ---")
f = datetime.now() + timedelta(days=1)
c = srv.agendar_cita(rc, "74839201", "40111222", f); print("Cita", c.id, c.estado)
srv.atender_cita(md, c.id, "Faringitis aguda", "Reposo e hidratación", {"PARA500": 6})
print(srv.ver_historial(md, "74839201")[0]["diagnostico"], "| stock restante PARA500:", srv._inventario._items["PARA500"].stock)
print("--- 4. Validaciones ---")
for dni in ("123", "74839201"):
    try: srv.registrar_paciente(rc, dni, "Prueba", 22, "Urgente", "Dolor")
    except Exception as e: print(f"[{type(e).__name__}] {e}")
print("--- 5. Login fallido y bloqueo ---")
for _ in range(4):
    try: au.login("recep_ana", "incorrecta")
    except Exception as e: print(f"[{type(e).__name__}] {e}")
print("--- 6. Estadísticas ---"); print(srv.obtener_estadisticas(md))
print("--- 7. Auditoría (últimas 6) ---")
for e in srv.ver_auditoria(ad)[-6:]: print(e["n"], e["usuario"], e["accion"], e["resultado"], e["hash"][:10])
print("Integridad de auditoría:", srv.auditoria.verificar_integridad())
