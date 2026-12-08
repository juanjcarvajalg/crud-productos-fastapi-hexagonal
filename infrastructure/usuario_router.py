
import re

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, ConfigDict, Field, field_validator

from application.usuario_use_cases import UsuarioUseCases
from domain.entities import RolUsuario
from domain.exceptions import EmailUsuarioDuplicadoError


# --------------------------------------------------
# DTO de entrada
# --------------------------------------------------

class UsuarioRegistroInputDTO(BaseModel):
    nombre: str = Field(min_length=1, max_length=150)
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=12, max_length=128)

    @field_validator("email")
    @classmethod
    def validar_email(cls, valor: str) -> str:

        valor = valor.strip()

        patron = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.match(patron, valor):
            raise ValueError("El formato del correo electrónico no es válido.")

        return valor

class UsuarioLoginInputDTO(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=1, max_length=128)


class TokenOutputDTO(BaseModel):
    access_token: str
    token_type: str = "bearer"

# --------------------------------------------------
# DTO de salida
# --------------------------------------------------

class UsuarioOutputDTO(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    email: str
    rol: RolUsuario
    activo: bool


# --------------------------------------------------
# Router
# --------------------------------------------------

usuario_router = APIRouter(
    prefix="/usuarios",
    tags=["Usuarios"]
)


# Dependencia sustituible desde main.py
def get_usuario_use_cases() -> UsuarioUseCases:
    raise NotImplementedError


# --------------------------------------------------
# Endpoint de registro
# --------------------------------------------------

@usuario_router.post(
    "/registro",
    response_model=UsuarioOutputDTO,
    status_code=status.HTTP_201_CREATED
)
def registrar_usuario(
    datos: UsuarioRegistroInputDTO,
    uc: UsuarioUseCases = Depends(get_usuario_use_cases)
):

    try:

        usuario = uc.registrar(
            nombre=datos.nombre,
            email=datos.email,
            password=datos.password
        )

        return usuario

    except EmailUsuarioDuplicadoError:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El correo electrónico ya está registrado."
        )

    except ValueError as error:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )
@usuario_router.post(
    "/login",
    response_model=TokenOutputDTO
)
def iniciar_sesion(
    datos: UsuarioLoginInputDTO,
    uc: UsuarioUseCases = Depends(get_usuario_use_cases)
):
    token = uc.iniciar_sesion(
        email=datos.email,
        password=datos.password
    )

    if token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return {
        "access_token": token,
        "token_type": "bearer"
    }


@usuario_router.post(
    "/token",
    response_model=TokenOutputDTO,
    summary="Token para Swagger (OAuth2)"
)
def obtener_token(
    datos: OAuth2PasswordRequestForm = Depends(),
    uc: UsuarioUseCases = Depends(get_usuario_use_cases)
):
    """Permite autorizar Swagger UI con email y contraseña."""

    token = uc.iniciar_sesion(
        email=datos.username,
        password=datos.password
    )

    if token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return {
        "access_token": token,
        "token_type": "bearer"
    }