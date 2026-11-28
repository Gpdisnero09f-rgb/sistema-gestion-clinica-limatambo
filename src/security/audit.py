"""Auditoría de accesos con cadena de hashes (detecta manipulación del registro)."""
import hashlib, json
from datetime import datetime

class AuditLog:
    def __init__(self, reloj=datetime.now):
        self._reloj = reloj
        self._entradas: list[dict] = []

    def registrar(self, usuario: str, accion: str, recurso: str, resultado: str) -> dict:
        previo = self._entradas[-1]["hash"] if self._entradas else "0" * 64
        e = {"n": len(self._entradas) + 1, "fecha": self._reloj().isoformat(timespec="seconds"),
             "usuario": usuario, "accion": accion, "recurso": recurso, "resultado": resultado, "prev": previo}
        e["hash"] = self._hash(e)
        self._entradas.append(e)
        return e

    @staticmethod
    def _hash(e: dict) -> str:
        base = {k: v for k, v in e.items() if k != "hash"}
        return hashlib.sha256(json.dumps(base, sort_keys=True).encode()).hexdigest()

    def verificar_integridad(self) -> bool:
        previo = "0" * 64
        for e in self._entradas:
            if e["prev"] != previo or e["hash"] != self._hash(e):
                return False
            previo = e["hash"]
        return True

    def entradas(self) -> list[dict]:
        return [dict(e) for e in self._entradas]
