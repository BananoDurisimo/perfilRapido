"""Tokens de acceso JWT (T07): firmados con HS256 y válidos por 15 minutos."""

from datetime import datetime

import jwt

from app.domain.errors import NoAutenticado
from app.domain.users.entities import VIGENCIA_ACCESO, NombreRol, Usuario
from app.domain.users.ports import DatosAcceso

ALGORITMO = "HS256"


class EmisorJWT:
    def __init__(self, clave_secreta: str) -> None:
        if len(clave_secreta) < 32:
            raise ValueError("JWT_SECRET_KEY debe tener al menos 32 caracteres.")
        self._clave = clave_secreta

    def emitir(self, usuario: Usuario, ahora: datetime) -> str:
        return jwt.encode(
            {
                "sub": str(usuario.id),
                "rol": usuario.rol.value,
                "tipo": "acceso",
                "iat": ahora,
                "exp": ahora + VIGENCIA_ACCESO,
            },
            self._clave,
            algorithm=ALGORITMO,
        )

    def validar(self, token: str) -> DatosAcceso:
        try:
            datos = jwt.decode(
                token,
                self._clave,
                algorithms=[ALGORITMO],
                options={"require": ["sub", "exp", "iat"]},
            )
            if datos.get("tipo") != "acceso":
                raise NoAutenticado()
            return DatosAcceso(usuario_id=int(datos["sub"]), rol=NombreRol(datos["rol"]))
        except (jwt.PyJWTError, KeyError, ValueError) as exc:
            raise NoAutenticado() from exc
