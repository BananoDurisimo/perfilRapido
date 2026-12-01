"""Tokens de un solo uso para los enlaces de verificación y recuperación.

El token se envía al usuario y en la base solo se guarda su hash SHA-256: si la
base se filtra, los enlaces no se pueden reconstruir.
"""

import hashlib
import secrets


class GeneradorTokensSeguro:
    def generar(self) -> str:
        return secrets.token_urlsafe(32)

    def hashear(self, token: str) -> str:
        return hashlib.sha256(token.encode()).hexdigest()
