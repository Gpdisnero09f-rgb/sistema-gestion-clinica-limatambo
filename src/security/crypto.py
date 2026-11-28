"""Cifrado simétrico (Fernet = AES-128-CBC + HMAC-SHA256) para datos sensibles."""
import os
from cryptography.fernet import Fernet, InvalidToken

class Cifrador:
    def __init__(self, clave: bytes | None = None):
        self._fernet = Fernet(clave or os.environ.get("CLINICA_KEY", "").encode() or Fernet.generate_key())

    def cifrar(self, texto: str) -> bytes:
        return self._fernet.encrypt(texto.encode("utf-8"))

    def descifrar(self, token: bytes) -> str:
        try:
            return self._fernet.decrypt(token).decode("utf-8")
        except InvalidToken as e:
            raise ValueError("Dato cifrado inválido o clave incorrecta") from e

_cifrador = Cifrador()

def get_cifrador() -> Cifrador:
    return _cifrador

def configurar_clave(clave: bytes) -> None:
    global _cifrador
    _cifrador = Cifrador(clave)
