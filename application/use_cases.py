from domain.entities import Producto
from domain.ports import ProductoRepositoryPort
from decimal import Decimal

class ProductoUseCases:
    """Orquesta las operaciones CRUD usando únicamente el puerto (interfaz)."""

    def __init__(self, repo: ProductoRepositoryPort):
        self.repo = repo

    def crear(self, nombre: str, precio: Decimal, stock: int) -> Producto:
        producto = Producto(id=None, nombre=nombre, precio=precio, stock=stock)
        producto.validar()
        return self.repo.guardar(producto)

    def obtener(self, producto_id: int) -> Producto:
        producto = self.repo.obtener_por_id(producto_id)
        if not producto:
            raise LookupError("Producto no encontrado")
        return producto

    def listar_todos(self) -> list[Producto]:
        return self.repo.listar()

    def actualizar(self, producto_id: int, nombre: str, precio: Decimal, stock: int) -> Producto:
        datos = Producto(id=producto_id, nombre=nombre, precio=precio, stock=stock)
        datos.validar()
        actualizado = self.repo.actualizar(producto_id, datos)
        if not actualizado:
            raise LookupError("Producto no encontrado")
        return actualizado

    def eliminar(self, producto_id: int) -> None:
        if not self.repo.eliminar(producto_id):
            raise LookupError("Producto no encontrado")
