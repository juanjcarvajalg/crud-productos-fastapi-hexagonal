
import unittest
from decimal import Decimal
from unittest.mock import MagicMock

from sqlalchemy.exc import SQLAlchemyError

from domain.entities import Producto
from domain.exceptions import RepositoryError
from infrastructure.postgres_repo import PostgresProductoRepository


class TestRollbackRepositorio(unittest.TestCase):

    def setUp(self):
        self.db = MagicMock()
        self.repo = PostgresProductoRepository(db=self.db)

    def test_rollback_guardar(self):
        producto = Producto(
            id=None,
            nombre="Producto de prueba",
            precio=Decimal("150.00"),
            stock=10
        )

        # Simular un fallo durante la escritura
        self.db.flush.side_effect = SQLAlchemyError(
            "Fallo simulado al guardar"
        )

        with self.assertRaises(RepositoryError):
            self.repo.guardar(producto)

        # Verificar rollback y ausencia de commit
        self.db.rollback.assert_called_once()
        self.db.commit.assert_not_called()

        print("ROLLBACK GUARDAR: CORRECTO")

    def test_rollback_actualizar(self):
        modelo = MagicMock()
        modelo.id = 7
        modelo.nombre = "Producto anterior"
        modelo.precio = Decimal("100.00")
        modelo.stock = 5

        self.db.query.return_value.filter.return_value.first.return_value = modelo

        producto = Producto(
            id=7,
            nombre="Producto actualizado",
            precio=Decimal("200.00"),
            stock=20
        )

        # Simular un fallo durante la actualización
        self.db.flush.side_effect = SQLAlchemyError(
            "Fallo simulado al actualizar"
        )

        with self.assertRaises(RepositoryError):
            self.repo.actualizar(7, producto)

        # Verificar rollback y ausencia de commit
        self.db.rollback.assert_called_once()
        self.db.commit.assert_not_called()

        print("ROLLBACK ACTUALIZAR: CORRECTO")


if __name__ == "__main__":
    unittest.main(verbosity=2)
