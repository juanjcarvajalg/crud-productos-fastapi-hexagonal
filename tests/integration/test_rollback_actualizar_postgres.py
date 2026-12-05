
import unittest
from decimal import Decimal
from uuid import uuid4

from domain.entities import Producto
from domain.exceptions import RepositoryError
from infrastructure.database import SessionLocal, ProductoORM
from infrastructure.postgres_repo import PostgresProductoRepository


class TestRollbackActualizarPostgres(unittest.TestCase):

    def setUp(self):
        self.db = SessionLocal()
        self.repo = PostgresProductoRepository(db=self.db)

    def tearDown(self):
        self.db.close()

    def test_rollback_real_actualizar(self):
        nombre_prueba = f"PRUEBA_UPDATE_{uuid4().hex}"

        # 1. Crear un producto válido
        producto = Producto(
            id=None,
            nombre=nombre_prueba,
            precio=Decimal("200.25"),
            stock=10
        )

        producto_guardado = self.repo.guardar(producto)
        producto_id = producto_guardado.id

        try:
            # 2. Intentar actualizar con un precio inválido
            producto_actualizado = Producto(
                id=producto_id,
                nombre="Nombre modificado",
                precio=Decimal("100000000.00"),
                stock=50
            )

            with self.assertRaises(RepositoryError):
                self.repo.actualizar(
                    producto_id,
                    producto_actualizado
                )

            # 3. Consultar nuevamente el producto
            producto_db = (
                self.db.query(ProductoORM)
                .filter(ProductoORM.id == producto_id)
                .first()
            )

            # 4. Comprobar que conserva los valores originales
            self.assertIsNotNone(producto_db)
            self.assertEqual(producto_db.nombre, nombre_prueba)
            self.assertEqual(
                producto_db.precio,
                Decimal("200.25")
            )
            self.assertEqual(producto_db.stock, 10)

            print("ROLLBACK REAL DE ACTUALIZAR: CORRECTO")
            print("PostgreSQL rechazó la actualización.")
            print("El producto conserva sus valores originales.")

        finally:
            # 5. Limpiar el producto utilizado en la prueba
            self.repo.eliminar(producto_id)


if __name__ == "__main__":
    unittest.main(verbosity=2)
