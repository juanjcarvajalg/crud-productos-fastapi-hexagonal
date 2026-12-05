

from abc import ABC, abstractmethod

from domain.entities import Producto, Usuario


class ProductoRepositoryPort(ABC):
    """Puerto de salida: contrato del repositorio de productos."""

    @abstractmethod
    def guardar(self, producto: Producto) -> Producto:
        ...

    @abstractmethod
    def obtener_por_id(self, producto_id: int) -> Producto | None:
        ...

    @abstractmethod
    def listar(self) -> list[Producto]:
        ...

    @abstractmethod
    def actualizar(
        self,
        producto_id: int,
        producto: Producto
    ) -> Producto | None:
        ...

    @abstractmethod
    def eliminar(self, producto_id: int) -> bool:
        ...


class UsuarioRepositoryPort(ABC):
    """Puerto de salida: contrato del repositorio de usuarios."""

    @abstractmethod
    def guardar(self, usuario: Usuario) -> Usuario:
        ...

    @abstractmethod
    def obtener_por_email(self, email: str) -> Usuario | None:
        ...

    @abstractmethod
    def obtener_por_id(self, usuario_id: int) -> Usuario | None:
        ...


class PasswordHasherPort(ABC):
    """Puerto para generar y verificar hashes de contraseñas."""

    @abstractmethod
    def hash_password(self, password: str) -> str:
        ...

    @abstractmethod
    def verify_password(
        self,
        password: str,
        password_hash: str
    ) -> bool:
        ...

class JwtTokenPort(ABC):
    """Puerto para generar y verificar tokens JWT."""

    @abstractmethod
    def crear_token_acceso(
        self,
        usuario_id: int,
        rol: str
    ) -> str:
        """Genera un token de acceso para un usuario."""
        ...

    @abstractmethod
    def verificar_token(
        self,
        token: str
    ) -> dict | None:
        """Verifica un token y devuelve sus datos o None."""
        ...