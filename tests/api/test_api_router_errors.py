from decimal import Decimal
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from infrastructure.api_router import router, get_use_cases
from domain.entities import Usuario, RolUsuario
from infrastructure.auth_dependencies import (
    get_current_user,
    require_admin
)


@pytest.fixture
def cliente():
    app = FastAPI()
    app.include_router(router)

    return app


def crear_cliente_con_use_cases(use_cases):
    app = FastAPI()
    app.include_router(router)

    usuario_admin = Usuario(
        id=1,
        nombre="Administrador de prueba",
        email="admin@test.com",
        password_hash="hash_de_prueba",
        rol=RolUsuario.ADMIN,
        activo=True
    )

    app.dependency_overrides[get_use_cases] = lambda: use_cases
    app.dependency_overrides[get_current_user] = lambda: usuario_admin
    app.dependency_overrides[require_admin] = lambda: usuario_admin

    return TestClient(app)



def test_get_use_cases_lanza_not_implemented():
    with pytest.raises(NotImplementedError):
        get_use_cases()


def test_crear_producto_maneja_value_error():
    uc = SimpleNamespace(
        crear=lambda *args: (_ for _ in ()).throw(
            ValueError("Error de validación")
        )
    )
    client = crear_cliente_con_use_cases(uc)

    response = client.post(
        "/productos/",
        json={
            "nombre": "Teclado",
            "precio": "100.00",
            "stock": 5
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Error de validación"


def test_actualizar_producto_maneja_value_error():
    uc = SimpleNamespace(
        actualizar=lambda *args: (_ for _ in ()).throw(
            ValueError("Precio inválido")
        )
    )
    client = crear_cliente_con_use_cases(uc)

    response = client.put(
        "/productos/1",
        json={
            "nombre": "Mouse",
            "precio": "150.00",
            "stock": 3
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Precio inválido"


def test_eliminar_producto_maneja_lookup_error():
    uc = SimpleNamespace(
        eliminar=lambda *args: (_ for _ in ()).throw(
            LookupError("Producto no encontrado")
        )
    )
    client = crear_cliente_con_use_cases(uc)

    response = client.delete("/productos/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Producto no encontrado"