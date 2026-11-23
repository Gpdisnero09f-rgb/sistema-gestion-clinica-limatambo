import sys
import os

# Agregamos la ruta de src para que Python encuentre los módulos sin problema
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.paciente import Paciente
from services.clinica_service import ClinicaService

def main():
    clinica = ClinicaService()

    # Precargamos algunos datos para la demo
    try:
        clinica.registrar_paciente(Paciente("74839201", "Ana Gomez", 25, "Urgente", "Fiebre alta y dolor torácico"))
        clinica.registrar_paciente(Paciente("48392019", "Carlos Perez", 16, "Estable", "Control rutinario"))
        clinica.registrar_paciente(Paciente("12345678", "Maria Lopez", 30, "Urgente", "Presión arterial elevada"))
    except:
        pass

    opcion = ""
    while opcion != "5":
        print("\n==============================================")
        print("   SISTEMA DE GESTIÓN - CLÍNICA LIMATAMBO")
        print("   (Desafío Cognitivo - UPN)")
        print("==============================================")
        print("1. Registrar nuevo paciente")
        print("2. Mostrar lista de todos los pacientes")
        print("3. Buscar paciente por DNI")
        print("4. Filtrar pacientes por condición (Urgente/Estable)")
        print("5. Salir del sistema")
        print("==============================================")
        
        opcion = input("Elige una opción (1-5): ")

        if opcion == "1":
            print("\n--- REGISTRO DE NUEVO PACIENTE ---")
            try:
                dni = input("Ingrese DNI (8 dígitos): ")
                if len(dni) != 8 or not dni.isdigit():
                    raise ValueError("El DNI debe tener exactamente 8 números.")
                
                nombre = input("Ingrese Nombre completo: ")
                if not nombre.strip():
                    raise ValueError("El nombre no puede estar vacío.")

                edad = int(input("Ingrese Edad: "))
                if edad <= 0 or edad > 120:
                    raise ValueError("Ingrese una edad válida.")

                condicion = input("Ingrese Condición (Urgente / Estable): ")
                sintomas = input("Ingrese síntomas principales: ")

                nuevo = Paciente(dni, nombre, edad, condicion, sintomas)
                clinica.registrar_paciente(nuevo)
                print("\n[Éxito] ¡Paciente registrado correctamente en el sistema!")

            except ValueError as error:
                print(f"\n[Error de validación]: {error}")
            except Exception as e:
                print(f"\n[Error inesperado]: {e}")

        elif opcion == "2":
            print("\n--- LISTA GENERAL DE PACIENTES ---")
            pacientes = clinica.obtener_todos()
            if not pacientes:
                print("No hay pacientes registrados todavía.")
            else:
                for p in pacientes:
                    print(p)
                total, urgentes, estables = clinica.obtener_estadisticas()
                print(f"\n[Estadísticas] Total: {total} | Urgentes: {urgentes} | Estables: {estables}")

        elif opcion == "3":
            print("\n--- BÚSQUEDA DE PACIENTE ---")
            dni_buscar = input("Ingrese el DNI a buscar: ")
            encontrado = clinica.buscar_por_dni(dni_buscar)
            if encontrado:
                print("\n¡Paciente encontrado!")
                print(encontrado)
            else:
                print("\n[Aviso] No se encontró ningún paciente con ese DNI.")

        elif opcion == "4":
            print("\n--- FILTRAR POR CONDICIÓN ---")
            cond = input("¿Qué condición desea buscar? (Urgente/Estable): ")
            filtrados = clinica.filtrar_por_condicion(cond)
            if not filtrados:
                print(f"No hay pacientes con la condición '{cond}'.")
            else:
                print(f"\nResultados para '{cond}':")
                for p in filtrados:
                    print(p)

        elif opcion == "5":
            print("\nSaliendo del sistema de la Clínica Limatambo... ¡Mucho éxito en el proyecto!")
        else:
            print("\n[Opción inválida] Por favor, elija un número del 1 al 5.")

if __name__ == "__main__":
    main()