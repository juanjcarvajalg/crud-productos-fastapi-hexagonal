from dataclasses import dataclass
from decimal import Decimal
from enum import Enum


class RolUsuario(str, Enum):
    """Roles disponibles en el sistema."""
    ADMIN = "ADMIN"
    CONSULTA = "CONSULTA"


@dataclass
class Producto:
    """Entidad pura de negocio, independiente de frameworks."""

    id: int | None
    nombre: str
    precio: Decimal
    stock: int

    def validar(self) -> None:
        if self.precio <= 0:
            raise ValueError("El precio debe ser mayor a 0")

        if self.stock < 0:
            raise ValueError("El stock no puede ser negativo")


@dataclass
class Usuario:
    """Entidad de negocio para la gestión de usuarios."""

    id: int | None
    nombre: str
    email: str
    password_hash: str
    rol: RolUsuario
    activo: bool = True

    def validar(self) -> None:
        if not self.nombre.strip():
            raise ValueError("El nombre es obligatorio")

        if not self.email.strip():
            raise ValueError("El email es obligatorio")

        if not self.password_hash.strip():
            raise ValueError("El hash de la contraseña es obligatorio")

        if not isinstance(self.rol, RolUsuario):
            raise ValueError("El rol del usuario no es válido")
