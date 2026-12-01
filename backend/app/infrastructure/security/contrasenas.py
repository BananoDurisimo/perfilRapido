"""Hash de contraseñas con Argon2 (RNF-02)."""

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError


class HasherArgon2:
    def __init__(self) -> None:
        self._hasher = PasswordHasher()

    def hashear(self, contrasena: str) -> str:
        return self._hasher.hash(contrasena)

    def verificar(self, contrasena_hash: str, contrasena: str) -> bool:
        try:
            return self._hasher.verify(contrasena_hash, contrasena)
        except (VerificationError, InvalidHashError):
            return False
