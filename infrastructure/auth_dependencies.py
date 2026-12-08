
from typing import Generator

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from domain.entities import Usuario, RolUsuario
from infrastructure.database import SessionLocal
from infrastructure.usuario_repo import PostgresUsuarioRepository
from infrastructure.jwt_token import PyJWTAdapter


# Permite recibir el token mediante Authorization: Bearer.
# Swagger UI usa esta configuración para pedir email y contraseña
# y obtener el token desde /usuarios/token.
bearer_scheme = OAuth2PasswordBearer(
    tokenUrl="/usuarios/token",
    auto_error=False
)


def get_db() -> Generator[Session, None, None]:
    """Proporciona una sesión de base de datos por petición."""

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def get_current_user(
    token: str | None = Depends(bearer_scheme),
    db: Session = Depends(get_db)
) -> Usuario:
    """Obtiene el usuario autenticado a partir del JWT."""

    if token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Se requiere autenticación.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    jwt_adapter = PyJWTAdapter()

    payload = jwt_adapter.verificar_token(
        token
    )

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    try:
        usuario_id = int(payload["sub"])
    except (KeyError, TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    repo = PostgresUsuarioRepository(db=db)
    usuario = repo.obtener_por_id(usuario_id)

    if usuario is None or not usuario.activo:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario inexistente o inactivo.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return usuario


def require_admin(
    usuario: Usuario = Depends(get_current_user)
) -> Usuario:
    """Permite el acceso únicamente a usuarios administradores."""

    if usuario.rol != RolUsuario.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos para realizar esta operación."
        )

    return usuario
