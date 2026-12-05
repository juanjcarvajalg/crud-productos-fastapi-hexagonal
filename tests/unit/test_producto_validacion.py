
import pytest
from decimal import Decimal

from domain.entities import Producto


def test_producto_rechaza_precio_cero():
    producto = Producto(
        id=None,
        nombre="Teclado",
        precio=Decimal("0"),
        stock=10
    )

    with pytest.raises(ValueError, match="El precio debe ser mayor a 0"):
        producto.validar()


def test_producto_rechaza_stock_negativo():
    producto = Producto(
        id=None,
        nombre="Mouse",
        precio=Decimal("100"),
        stock=-1
    )

    with pytest.raises(ValueError, match="El stock no puede ser negativo"):
        producto.validar()
