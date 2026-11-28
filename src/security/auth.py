"""Autenticación: hash PBKDF2-HMAC-SHA256 con sal, bloqueo por intentos y sesiones con expiración."""
import hashlib, hmac, os, re, secrets, time
from dataclasses import dataclass
from .roles import Rol, PERMISOS

class AutenticacionError(Exception): pass
class CuentaBloqueada(AutenticacionError): pass
class SesionExpirada(AutenticacionError): pass
class AccesoDenegado(Exception): pass

ITERACIONES = 120_000

@dataclass
class Usuario:
    username: str
    rol: Rol
    sal: bytes
    hash_pw: bytes
    fallos: int = 0
    bloqueado_hasta: float = 0.0

class Sesion:
    def __init__(self, auth, token, username, rol, expira):
        self._auth, self.token, self.usuario, self.rol, self.expira = auth, token, username, rol, expira

    def activa(self) -> bool:
        return self._auth._sesion_activa(self.token)

    def tiene_permiso(self, permiso: str) -> bool:
        return permiso in PERMISOS[self.rol]

class AuthService:
    MAX_INTENTOS, BLOQUEO_SEG, TTL_SEG = 3, 300, 900

    def __init__(self, auditoria, reloj=time.time):
        self._aud, self._reloj = auditoria, reloj
        self._usuarios: dict[str, Usuario] = {}
        self._sesiones: dict[str, float] = {}

    @staticmethod
    def _hash(pw: str, sal: bytes) -> bytes:
        return hashlib.pbkdf2_hmac("sha256", pw.encode(), sal, ITERACIONES)

    @staticmethod
    def validar_password(pw: str) -> None:
        if len(pw) < 8 or not re.search(r"[a-z]", pw) or not re.search(r"[A-Z]", pw) or not re.search(r"\d", pw):
            raise ValueError("La contraseña requiere mínimo 8 caracteres con mayúscula, minúscula y número.")

    def _crear(self, username: str, pw: str, rol: Rol) -> None:
        if not re.fullmatch(r"[A-Za-z0-9_]{3,30}", username or ""):
            raise ValueError("Usuario inválido (3-30 caracteres alfanuméricos o guion bajo).")
        if username.lower() in self._usuarios:
            raise ValueError("El usuario ya existe.")
        self.validar_password(pw)
        sal = os.urandom(16)
        self._usuarios[username.lower()] = Usuario(username, Rol(rol), sal, self._hash(pw, sal))

    def crear_usuario_inicial(self, username: str, pw: str) -> None:
        if self._usuarios:
            raise AccesoDenegado("El administrador inicial ya fue creado.")
        self._crear(username, pw, Rol.ADMIN)
        self._aud.registrar(username, "crear_usuario_inicial", username, "OK")

    def crear_usuario(self, sesion: Sesion, username: str, pw: str, rol: Rol) -> None:
        if not sesion.activa() or not sesion.tiene_permiso("usuarios:gestionar"):
            self._aud.registrar(sesion.usuario, "crear_usuario", username, "DENEGADO")
            raise AccesoDenegado("Permiso insuficiente para gestionar usuarios.")
        self._crear(username, pw, rol)
        self._aud.registrar(sesion.usuario, "crear_usuario", username, "OK")

    def login(self, username: str, pw: str) -> Sesion:
        u = self._usuarios.get((username or "").lower())
        ahora = self._reloj()
        if u and u.bloqueado_hasta > ahora:
            self._aud.registrar(username, "login", "-", "BLOQUEADO")
            raise CuentaBloqueada("Cuenta bloqueada temporalmente por intentos fallidos.")
        ok = u is not None and hmac.compare_digest(self._hash(pw or "", u.sal), u.hash_pw)
        if not ok:
            if u:
                u.fallos += 1
                if u.fallos >= self.MAX_INTENTOS:
                    u.bloqueado_hasta, u.fallos = ahora + self.BLOQUEO_SEG, 0
            self._aud.registrar(username or "?", "login", "-", "FALLO")
            raise AutenticacionError("Credenciales inválidas.")
        u.fallos = 0
        token = secrets.token_urlsafe(24)
        self._sesiones[token] = ahora + self.TTL_SEG
        self._aud.registrar(u.username, "login", "-", "OK")
        return Sesion(self, token, u.username, u.rol, ahora + self.TTL_SEG)

    def logout(self, sesion: Sesion) -> None:
        self._sesiones.pop(sesion.token, None)
        self._aud.registrar(sesion.usuario, "logout", "-", "OK")

    def _sesion_activa(self, token: str) -> bool:
        exp = self._sesiones.get(token)
        if exp is None:
            return False
        if exp <= self._reloj():
            del self._sesiones[token]
            return False
        return True
