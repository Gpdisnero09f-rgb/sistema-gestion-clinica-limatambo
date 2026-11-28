"""Interfaz de consola con inicio de sesión y menú según rol."""
from datetime import datetime
from src.security.auth import AuthService, AutenticacionError, AccesoDenegado, SesionExpirada
from src.security.roles import Rol
from src.services.clinica_service import ClinicaService

def pedir(msg): return input(msg).strip()

def ejecutar(fn, *a):
    try:
        return fn(*a)
    except Exception as e:
        print(f"[Error]: {e}")

def menu(srv, sesion):
    print(f"\n== MENÚ ({sesion.usuario} - {sesion.rol.value}) ==")
    print("1 Registrar paciente | 2 Listar | 3 Buscar por DNI | 4 Filtrar condición | 5 Estadísticas")
    print("6 Agendar cita | 7 Atender cita | 8 Ver historial | 9 Stock bajo | 10 Auditoría | 0 Salir")
    return pedir("Opción: ")

def main():
    srv = ClinicaService()
    auth = AuthService(srv.auditoria)
    auth.crear_usuario_inicial(pedir("Cree usuario administrador: "), pedir("Contraseña: "))
    while True:
        try:
            sesion = auth.login(pedir("Usuario: "), pedir("Contraseña: "))
            break
        except AutenticacionError as e:
            print(f"[Error]: {e}")
    while True:
        op = menu(srv, sesion)
        if op == "0":
            auth.logout(sesion); break
        elif op == "1":
            ejecutar(lambda: srv.registrar_paciente(sesion, pedir("DNI: "), pedir("Nombre: "),
                     int(pedir("Edad: ")), pedir("Condición (Urgente/Estable): "), pedir("Síntomas: ")))
        elif op == "2":
            ejecutar(lambda: [print(v) for v in srv.listar_pacientes(sesion)])
        elif op == "3":
            ejecutar(lambda: print(srv.buscar_por_dni(sesion, pedir("DNI: "))))
        elif op == "4":
            ejecutar(lambda: [print(v) for v in srv.filtrar_por_condicion(sesion, pedir("Condición: "))])
        elif op == "5":
            ejecutar(lambda: print(srv.obtener_estadisticas(sesion)))
        elif op == "9":
            ejecutar(lambda: print(srv.alertas_stock_bajo(sesion)))
        elif op == "10":
            ejecutar(lambda: [print(e) for e in srv.ver_auditoria(sesion)])
        else:
            print("Opción no disponible en esta demostración de consola.")

if __name__ == "__main__":
    main()
