
import os
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv
from jwt.exceptions import InvalidTokenError

from domain.ports import JwtTokenPort


class PyJWTAdapter(JwtTokenPort):
    """Adaptador de infraestructura para generar y verificar JWT."""

    def __init__(self):
        load_dotenv()

        self.secret_key = os.getenv("SECRET_KEY", "")
        self.algorithm = os.getenv("JWT_ALGORITHM", "")
        expiration = os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "")

        if len(self.secret_key.encode("utf-8")) < 32:
            raise RuntimeError(
                "SECRET_KEY debe tener al menos 32 bytes."
            )

        # Para esta implementación utilizaremos exclusivamente HS256.
        if self.algorithm != "HS256":
            raise RuntimeError(
                "JWT_ALGORITHM debe estar configurado como HS256."
            )

        try:
            self.expiration_minutes = int(expiration)
        except (TypeError, ValueError) as error:
            raise RuntimeError(
                "ACCESS_TOKEN_EXPIRE_MINUTES debe ser un entero."
            ) from error

        if self.expiration_minutes <= 0:
            raise RuntimeError(
                "La duración del token debe ser mayor que cero."
            )

    def crear_token_acceso(
        self,
        usuario_id: int,
        rol: str
    ) -> str:
        """Genera un JWT firmado para el usuario."""

        ahora = datetime.now(timezone.utc)

        payload = {
            "sub": str(usuario_id),
            "rol": rol,
            "tipo": "access",
            "iat": ahora,
            "exp": ahora + timedelta(
                minutes=self.expiration_minutes
            )
        }

        return jwt.encode(
            payload,
            self.secret_key,
            algorithm=self.algorithm
        )

    def verificar_token(
        self,
        token: str
    ) -> dict | None:
        """Verifica la firma, expiración y contenido del JWT."""

        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm],
                options={
                    "require": ["sub", "rol", "tipo", "iat", "exp"]
                }
            )

            if payload.get("tipo") != "access":
                return None

            usuario_id = int(payload["sub"])

            if usuario_id <= 0:
                return None

            if not isinstance(payload.get("rol"), str):
                return None

            return payload

        except (
            InvalidTokenError,
            TypeError,
            ValueError,
            KeyError
        ):
            return None
