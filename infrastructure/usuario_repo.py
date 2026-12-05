
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from sqlalchemy import func

from domain.entities import Usuario, RolUsuario
from domain.ports import UsuarioRepositoryPort
from domain.exceptions import (
    RepositoryError,
    EmailUsuarioDuplicadoError
)

from infrastructure.database import UsuarioORM


class PostgresUsuarioRepository(UsuarioRepositoryPort):
    """Adaptador secundario: implementa el puerto de usuarios con PostgreSQL."""

    def __init__(self, db: Session):
        self.db = db

    def _a_entidad(self, modelo: UsuarioORM) -> Usuario:
        """Convierte un modelo ORM en una entidad de dominio."""

        return Usuario(
            id=modelo.id,
            nombre=modelo.nombre,
            email=modelo.email,
            password_hash=modelo.password_hash,
            rol=RolUsuario(modelo.rol),
            activo=modelo.activo
        )

    def _manejar_error(
        self,
        operacion: str,
        error: SQLAlchemyError
    ):
        """Revierte la transacción y comunica un error de persistencia."""

        try:
            self.db.rollback()

        except SQLAlchemyError as rollback_error:
            raise RepositoryError(
                f"Falló '{operacion}' y también el rollback."
            ) from rollback_error

        raise RepositoryError(
            f"No fue posible realizar '{operacion}' en la base de datos."
        ) from error

    def guardar(self, usuario: Usuario) -> Usuario:
        """Guarda un usuario nuevo."""

        email_normalizado = usuario.email.strip().lower()

        try:
            existente = self.obtener_por_email(email_normalizado)

            if existente:
                raise EmailUsuarioDuplicadoError(
                    "El correo electrónico ya está registrado."
                )

            nuevo = UsuarioORM(
                nombre=usuario.nombre.strip(),
                email=email_normalizado,
                password_hash=usuario.password_hash,
                rol=usuario.rol.value,
                activo=usuario.activo
            )

            self.db.add(nuevo)
            self.db.flush()
            self.db.refresh(nuevo)

            resultado = self._a_entidad(nuevo)

            self.db.commit()

            return resultado

        except EmailUsuarioDuplicadoError:
            raise

        except IntegrityError as error:
            self.db.rollback()
            raise EmailUsuarioDuplicadoError(
                "El correo electrónico ya está registrado."
            ) from error

        except SQLAlchemyError as error:
            self._manejar_error("guardar usuario", error)

    def obtener_por_email(self, email: str) -> Usuario | None:
        """Busca un usuario por correo, sin distinguir mayúsculas."""

        email_normalizado = email.strip().lower()

        try:
            modelo = (
                self.db.query(UsuarioORM)
                .filter(
                    func.lower(UsuarioORM.email) == email_normalizado
                )
                .first()
            )

            return self._a_entidad(modelo) if modelo else None

        except SQLAlchemyError as error:
            self._manejar_error("consultar usuario por email", error)

    def obtener_por_id(self, usuario_id: int) -> Usuario | None:
        """Busca un usuario por su identificador."""

        try:
            modelo = (
                self.db.query(UsuarioORM)
                .filter(UsuarioORM.id == usuario_id)
                .first()
            )

            return self._a_entidad(modelo) if modelo else None

        except SQLAlchemyError as error:
            self._manejar_error("consultar usuario por ID", error)
