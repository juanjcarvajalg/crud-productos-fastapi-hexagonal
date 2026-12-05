
from decimal import Decimal

from domain.entities import Producto
from infrastructure.memory_repo import InMemoryProductoRepository


def crear_producto(nombre="Teclado", precio="2000.25", stock=10):
    return Producto(
        id=None,
        nombre=nombre,
        precio=Decimal(precio),
        stock=stock
    )


def test_guardar_producto():
    repo = InMemoryProductoRepository()

    producto = crear_producto()
    resultado = repo.guardar(producto)

    assert resultado.id == 1
    assert resultado.nombre == "Teclado"
    assert repo._db[1] == producto


def test_guardar_varios_productos_asigna_ids_secuenciales():
    repo = InMemoryProductoRepository()

    producto1 = repo.guardar(crear_producto("Mouse"))
    producto2 = repo.guardar(crear_producto("Monitor"))

    assert producto1.id == 1
    assert producto2.id == 2


def test_obtener_producto_existente():
    repo = InMemoryProductoRepository()

    producto = repo.guardar(crear_producto())

    resultado = repo.obtener_por_id(producto.id)

    assert resultado is producto


def test_obtener_producto_inexistente():
    repo = InMemoryProductoRepository()

    resultado = repo.obtener_por_id(999)

    assert resultado is None


def test_listar_productos():
    repo = InMemoryProductoRepository()

    repo.guardar(crear_producto("Teclado"))
    repo.guardar(crear_producto("Mouse"))

    resultado = repo.listar()

    assert len(resultado) == 2
    assert resultado[0].nombre == "Teclado"
    assert resultado[1].nombre == "Mouse"


def test_listar_sin_productos():
    repo = InMemoryProductoRepository()

    resultado = repo.listar()

    assert resultado == []


def test_actualizar_producto_existente():
    repo = InMemoryProductoRepository()

    producto = repo.guardar(crear_producto())

    actualizado = crear_producto(
        nombre="Teclado mecánico",
        precio="3500.75",
        stock=20
    )

    resultado = repo.actualizar(producto.id, actualizado)

    assert resultado is actualizado
    assert resultado.id == producto.id
    assert resultado.nombre == "Teclado mecánico"
    assert resultado.precio == Decimal("3500.75")
    assert resultado.stock == 20


def test_actualizar_producto_inexistente():
    repo = InMemoryProductoRepository()

    actualizado = crear_producto("Producto nuevo")

    resultado = repo.actualizar(999, actualizado)

    assert resultado is None


def test_eliminar_producto_existente():
    repo = InMemoryProductoRepository()

    producto = repo.guardar(crear_producto())

    resultado = repo.eliminar(producto.id)

    assert resultado is True
    assert repo.obtener_por_id(producto.id) is None


def test_eliminar_producto_inexistente():
    repo = InMemoryProductoRepository()

    resultado = repo.eliminar(999)

    assert resultado is False
