
import unittest
from decimal import Decimal
from uuid import uuid4

from sqlalchemy.exc import SQLAlchemyError

from domain.entities import Producto
from domain.exceptions import RepositoryError
from infrastructure.database import SessionLocal, ProductoORM
from infrastructure.postgres_repo import PostgresProductoRepository


class TestRollbackPostgres(unittest.TestCase):

    def setUp(self):
        self.db = SessionLocal()
        self.repo = PostgresProductoRepository(db=self.db)

    def tearDown(self):
        self.db.close()

    def test_rollback_real_guardar(self):
        nombre_prueba = f"PRUEBA_ROLLBACK_{uuid4().hex}"

        producto = Producto(
            id=None,
            nombre=nombre_prueba,
            precio=Decimal("100000000.00"),
            stock=10
        )

        # PostgreSQL debe rechazar el precio porque excede
        # la precisión definida en Numeric(10,2).
        with self.assertRaises(RepositoryError):
            self.repo.guardar(producto)

        # Comprobar que el producto no quedó almacenado.
        producto_guardado = (
            self.db.query(ProductoORM)
            .filter(ProductoORM.nombre == nombre_prueba)
            .first()
        )

        self.assertIsNone(producto_guardado)

        print("ROLLBACK REAL EN POSTGRESQL: CORRECTO")
        print("PostgreSQL rechazó el producto.")
        print("El producto no quedó almacenado.")
        print("La transacción fue revertida correctamente.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
