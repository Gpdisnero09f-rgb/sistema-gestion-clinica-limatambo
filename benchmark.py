"""Métricas de rendimiento reales (mediana y p95 de 30 repeticiones por operación)."""
import statistics as st, time, json, tempfile, os
from datetime import datetime, timedelta
from src.services.clinica_service import ClinicaService
from src.security.auth import AuthService
from src.security.roles import Rol
from src.models.paciente import Paciente

def medir(fn, n=30):
    t = []
    for _ in range(n):
        a = time.perf_counter(); fn(); t.append((time.perf_counter() - a) * 1000)
    t.sort()
    return {"mediana_ms": round(st.median(t), 4), "p95_ms": round(t[int(0.95 * n) - 1], 4)}

def preparar(n):
    ClinicaService.reiniciar(); s = ClinicaService(); au = AuthService(s.auditoria)
    au.crear_usuario_inicial("admin", "Admin2026x"); ad = au.login("admin", "Admin2026x")
    au.crear_usuario(ad, "recep1", "Clave2026x", Rol.RECEPCION); au.crear_usuario(ad, "med1", "Clave2026x", Rol.MEDICO)
    s.registrar_personal(ad, "40111222", "Rosa Quispe", 40, "Médico")
    rc, md = au.login("recep1", "Clave2026x"), au.login("med1", "Clave2026x")
    for i in range(n):
        s.registrar_paciente(rc, f"{i:08d}", "Paciente Prueba", 20 + i % 60, "Urgente" if i % 3 == 0 else "Estable", "Tos")
    return s, au, ad, rc, md

R = {}
au0 = AuthService(ClinicaService().auditoria); 
for n in (100, 1_000, 10_000):
    s, au, ad, rc, md = preparar(n)
    R[f"buscar_dni_{n}"] = medir(lambda: s.buscar_por_dni(md, f"{n-1:08d}"))
    R[f"estadisticas_{n}"] = medir(lambda: s.obtener_estadisticas(md), 10)
    R[f"filtrar_{n}"] = medir(lambda: s.filtrar_por_condicion(md, "Urgente"), 10)
    # búsqueda lineal de la versión 1 (lista recorrida) para comparar
    lista = list(s._pacientes.values())
    R[f"buscar_lineal_v1_{n}"] = medir(lambda: next((p for p in lista if p.dni == f"{n-1:08d}"), None))
s, au, ad, rc, md = preparar(1000)
R["registrar_paciente"] = medir(lambda: (s._pacientes.pop("99999999", None), s.registrar_paciente(rc, "99999999", "Ana Gomez", 30, "Estable", "Tos")))
R["login_pbkdf2"] = medir(lambda: au.login("recep1", "Clave2026x"), 10)
R["cifrar_sintomas"] = medir(lambda: Paciente("74839201", "Ana", 20, "Estable", "Fiebre alta y dolor torácico"), 100)
# agenda con muchas citas
base = datetime.now() + timedelta(days=1)
for i in range(2000):
    s.agendar_cita(rc, f"{i % 1000:08d}", "40111222", base + timedelta(minutes=30 * i))
cnt = iter(range(1000))
R["agendar_cita_con_2000_previas"] = medir(lambda: s.agendar_cita(rc, "00000001", "40111222", base + timedelta(days=400, hours=next(cnt))), 10)
for i in range(10_000): s.auditoria.registrar("u", "a", "r", "OK")
a = time.perf_counter(); ok = s.auditoria.verificar_integridad(); R["verificar_auditoria_%d" % len(s.auditoria._entradas)] = {"mediana_ms": round((time.perf_counter() - a) * 1000, 2), "ok": ok}
f = os.path.join(tempfile.mkdtemp(), "r.bin")
a = time.perf_counter(); s.exportar_respaldo(ad, f); R["exportar_respaldo_1000p_2000c_ms"] = round((time.perf_counter() - a) * 1000, 1)
R["respaldo_kb"] = round(os.path.getsize(f) / 1024, 1)
a = time.perf_counter(); s.importar_respaldo(ad, f); R["importar_respaldo_ms"] = round((time.perf_counter() - a) * 1000, 1)
json.dump(R, open("bench.json", "w"), indent=1, ensure_ascii=False)
for k, v in R.items(): print(k, v)
