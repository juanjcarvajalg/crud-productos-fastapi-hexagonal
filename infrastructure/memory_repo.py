from domain.entities import Producto
from domain.ports import ProductoRepositoryPort

class InMemoryProductoRepository(ProductoRepositoryPort):
    """Adaptador secundario: implementación en memoria para pruebas rápidas NO SE USA ya que se implemento PostgreSQL."""

    def __init__(self):
        self._db: dict[int, Producto] = {}
        self._seq: int = 1

    def guardar(self, producto: Producto) -> Producto:
        producto.id = self._seq
        self._db[self._seq] = producto
        self._seq += 1
        return producto

    def obtener_por_id(self, producto_id: int) -> Producto | None:
        return self._db.get(producto_id)

    def listar(self) -> list[Producto]:
        return list(self._db.values())

    def actualizar(self, producto_id: int, producto: Producto) -> Producto | None:
        if producto_id not in self._db:
            return None
        producto.id = producto_id
        self._db[producto_id] = producto
        return producto

    def eliminar(self, producto_id: int) -> bool:
        return self._db.pop(producto_id, None) is not None
