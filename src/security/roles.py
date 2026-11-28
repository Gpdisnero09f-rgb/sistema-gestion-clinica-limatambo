from enum import Enum

class Rol(str, Enum):
    ADMIN = "ADMIN"
    MEDICO = "MEDICO"
    ENFERMERIA = "ENFERMERIA"
    RECEPCION = "RECEPCION"

PERMISOS = {
    Rol.ADMIN: {"paciente:registrar", "paciente:ver", "paciente:listar", "historial:ver", "historial:escribir",
                "cita:agendar", "cita:cancelar", "cita:ver", "cita:atender", "inventario:ver",
                "inventario:gestionar", "inventario:dispensar", "estadisticas:ver", "usuarios:gestionar",
                "auditoria:ver", "sistema:respaldo", "personal:gestionar"},
    Rol.MEDICO: {"paciente:ver", "paciente:listar", "historial:ver", "historial:escribir", "cita:ver",
                 "cita:atender", "inventario:ver", "inventario:dispensar", "estadisticas:ver"},
    Rol.ENFERMERIA: {"paciente:ver", "paciente:listar", "cita:ver", "inventario:ver", "inventario:dispensar"},
    Rol.RECEPCION: {"paciente:registrar", "paciente:ver", "paciente:listar", "cita:agendar", "cita:cancelar", "cita:ver"},
}
