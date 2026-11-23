from src.models.paciente import PacienteFactory
from src.services.clinica_service import ClinicaService


def mostrar_menu() -> None:
    print("\n==============================================")
    print("   SISTEMA DE GESTIÓN - CLÍNICA LIMATAMBO")
    print("   (Cajamarca - Desafío Cognitivo UPN)")
    print("==============================================")
    print("1. Registrar nuevo paciente")
    print("2. Mostrar lista de todos los pacientes")
    print("3. Buscar paciente por DNI")
    print("4. Filtrar pacientes por condición (Urgente/Estable)")
    print("5. Ver estadísticas generales")
    print("6. Salir del sistema")
    print("==============================================")


def opcion_registrar(servicio: ClinicaService) -> None:
    print("\n--- REGISTRO DE NUEVO PACIENTE ---")
    dni = input("Ingrese DNI (8 dígitos): ").strip()
    nombre = input("Ingrese Nombre completo: ").strip()
    edad_texto = input("Ingrese Edad: ").strip()
    condicion = input("Ingrese Condición (Urgente / Estable): ").strip()
    sintomas = input("Ingrese síntomas principales: ").strip()

    try:
        edad = int(edad_texto)
        paciente = PacienteFactory.crear_paciente(dni, nombre, edad, condicion, sintomas)
        servicio.registrar_paciente(paciente)
        print(f"[Éxito] Paciente registrado: {paciente.resumen_seguro()}")
    except ValueError as exc:
        print(f"[Error de validación]: {exc}")
    except TypeError as exc:
        print(f"[Error de tipo]: {exc}")


def opcion_listar(servicio: ClinicaService) -> None:
    print("\n--- LISTA GENERAL DE PACIENTES ---")
    pacientes = servicio.obtener_todos()
    if not pacientes:
        print("No hay pacientes registrados en la sesión actual.")
        return

    for paciente in pacientes:
        print(paciente.resumen_seguro())


def opcion_buscar(servicio: ClinicaService) -> None:
    print("\n--- BUSCAR PACIENTE POR DNI ---")
    dni = input("Ingrese DNI a buscar (8 dígitos): ").strip()
    if not (dni.isdigit() and len(dni) == 8):
        print("[Error de validación]: Ingrese un DNI válido de 8 dígitos.")
        return

    paciente = servicio.buscar_por_dni(dni)
    if paciente is None:
        print("No se encontró ningún paciente con ese DNI.")
    else:
        print(f"Encontrado -> {paciente.mostrar_datos()}")


def opcion_filtrar(servicio: ClinicaService) -> None:
    print("\n--- FILTRAR PACIENTES POR CONDICIÓN ---")
    condicion = input("Ingrese condición (Urgente / Estable): ").strip()
    try:
        resultados = servicio.filtrar_por_condicion(condicion)
        if not resultados:
            print(f"No hay pacientes con condición '{condicion}'.")
            return
        for paciente in resultados:
            print(paciente.resumen_seguro())
    except ValueError as exc:
        print(f"[Error de validación]: {exc}")


def opcion_estadisticas(servicio: ClinicaService) -> None:
    print("\n--- ESTADÍSTICAS DE ATENCIÓN ---")
    stats = servicio.obtener_estadisticas()
    print(
        f"Total: {stats['total']} | Urgentes: {stats['urgentes']} | "
        f"Estables: {stats['estables']} | Edad promedio: {stats['edad_promedio']}"
    )


def ejecutar_sistema() -> None:
    servicio = ClinicaService()
    while True:
        mostrar_menu()
        opcion = input("Elige una opción (1-6): ").strip()

        if opcion == "1":
            opcion_registrar(servicio)
        elif opcion == "2":
            opcion_listar(servicio)
        elif opcion == "3":
            opcion_buscar(servicio)
        elif opcion == "4":
            opcion_filtrar(servicio)
        elif opcion == "5":
            opcion_estadisticas(servicio)
        elif opcion == "6":
            print("\nCerrando el Sistema de Gestión de Clínica Limatambo. ¡Hasta pronto!")
            break
        else:
            print("[Aviso]: Opción no válida. Elige un número del 1 al 6.")


if __name__ == "__main__":
    ejecutar_sistema()