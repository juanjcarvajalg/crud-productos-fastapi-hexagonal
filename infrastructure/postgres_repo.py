
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from domain.entities import Producto
from domain.ports import ProductoRepositoryPort
from domain.exceptions import RepositoryError

from infrastructure.database import ProductoORM


class PostgresProductoRepository(ProductoRepositoryPort):
    """Adaptador secundario: implementa el puerto usando PostgreSQL."""

    def __init__(self, db: Session):
        self.db = db

    def _a_entidad(self, modelo: ProductoORM) -> Producto:
        return Producto(
            id=modelo.id,
            nombre=modelo.nombre,
            precio=modelo.precio,
            stock=modelo.stock
        )

    def _manejar_error(self, operacion: str, error: SQLAlchemyError):
        """Revierte la transacción y comunica un error de persistencia."""
        try:
            self.db.rollback()
        except SQLAlchemyError as rollback_error:
            raise RepositoryError(
                f"Falló la operación '{operacion}' y también el rollback."
            ) from rollback_error

        raise RepositoryError(
            f"No fue posible realizar la operación '{operacion}' en la base de datos."
        ) from error

    def guardar(self, producto: Producto) -> Producto:
        try:
            nuevo = ProductoORM(
                nombre=producto.nombre,
                precio=producto.precio,
                stock=producto.stock
            )

            self.db.add(nuevo)
            self.db.flush()
            self.db.refresh(nuevo)
            resultado = self._a_entidad(nuevo)
            self.db.commit()

            return resultado

        except SQLAlchemyError as e:
            self._manejar_error("guardar producto", e)

    def obtener_por_id(self, producto_id: int) -> Producto | None:
        try:
            modelo = (
                self.db.query(ProductoORM)
                .filter(ProductoORM.id == producto_id)
                .first()
            )

            return self._a_entidad(modelo) if modelo else None

        except SQLAlchemyError as e:
            self._manejar_error("consultar producto", e)

    def listar(self) -> list[Producto]:
        try:
            modelos = self.db.query(ProductoORM).all()
            return [self._a_entidad(m) for m in modelos]

        except SQLAlchemyError as e:
            self._manejar_error("listar productos", e)

    def actualizar(
        self,
        producto_id: int,
        producto: Producto
    ) -> Producto | None:
        try:
            modelo = (
                self.db.query(ProductoORM)
                .filter(ProductoORM.id == producto_id)
                .first()
            )

            if not modelo:
                return None

            modelo.nombre = producto.nombre
            modelo.precio = producto.precio
            modelo.stock = producto.stock

            self.db.flush()
            self.db.refresh(modelo)
            resultado = self._a_entidad(modelo)
            self.db.commit()

            return resultado

        except SQLAlchemyError as e:
            self._manejar_error("actualizar producto", e)

    def eliminar(self, producto_id: int) -> bool:
        try:
            modelo = (
                self.db.query(ProductoORM)
                .filter(ProductoORM.id == producto_id)
                .first()
            )

            if not modelo:
                return False

            self.db.delete(modelo)
            self.db.commit()

            return True

        except SQLAlchemyError as e:
            self._manejar_error("eliminar producto", e)
