
import pytest

from decimal import Decimal

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from infrastructure.database import Base
from infrastructure.api_router import router, get_use_cases
from infrastructure.postgres_repo import PostgresProductoRepository
from application.use_cases import ProductoUseCases

from domain.entities import Usuario, RolUsuario
from infrastructure.auth_dependencies import (
    get_current_user,
    require_admin
)

# Base de datos SQLite en memoria: aislada de productosdb.
TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


# Dependencia de sesión para las pruebas.
def get_test_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# Construye los casos de uso con el repositorio de pruebas.
def get_test_use_cases(
    db: Session = Depends(get_test_db)
):
    repo = PostgresProductoRepository(db=db)
    return ProductoUseCases(repo=repo)


# Aplicación independiente: no importa main.py ni conecta a productosdb.
app_test = FastAPI()
app_test.include_router(router)

# Usuario ADMIN simulado para las pruebas.
usuario_admin = Usuario(
    id=1,
    nombre="Administrador de prueba",
    email="admin@test.com",
    password_hash="hash_de_prueba",
    rol=RolUsuario.ADMIN,
    activo=True
)

# Sustitución de dependencias.
app_test.dependency_overrides[get_use_cases] = get_test_use_cases

app_test.dependency_overrides[get_current_user] = (
    lambda: usuario_admin
)

app_test.dependency_overrides[require_admin] = (
    lambda: usuario_admin
)

@pytest.fixture
def client():
    # Crear las tablas antes de cada prueba.
    Base.metadata.create_all(bind=test_engine)

    with TestClient(app_test) as test_client:
        yield test_client

    # Eliminar las tablas después de cada prueba.
    Base.metadata.drop_all(bind=test_engine)


def test_crear_producto(client):
    response = client.post(
        "/productos/",
        json={
            "nombre": "Teclado",
            "precio": 2000.25,
            "stock": 10
        }
    )

    assert response.status_code == 201

    data = response.json()
    assert data["id"] is not None
    assert data["nombre"] == "Teclado"
    assert Decimal(data["precio"]) == Decimal("2000.25")
    assert data["stock"] == 10


def test_listar_productos(client):
    client.post(
        "/productos/",
        json={
            "nombre": "Mouse",
            "precio": 500.50,
            "stock": 20
        }
    )

    response = client.get("/productos/")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["nombre"] == "Mouse"


def test_obtener_producto(client):
    creado = client.post(
        "/productos/",
        json={
            "nombre": "Monitor",
            "precio": 3500.75,
            "stock": 5
        }
    )

    producto_id = creado.json()["id"]

    response = client.get(f"/productos/{producto_id}")

    assert response.status_code == 200
    assert response.json()["nombre"] == "Monitor"
    assert Decimal(response.json()["precio"]) == Decimal("3500.75")


def test_actualizar_producto(client):
    creado = client.post(
        "/productos/",
        json={
            "nombre": "Laptop",
            "precio": 15000.00,
            "stock": 3
        }
    )

    producto_id = creado.json()["id"]

    response = client.put(
        f"/productos/{producto_id}",
        json={
            "nombre": "Laptop actualizada",
            "precio": 18000.50,
            "stock": 7
        }
    )

    assert response.status_code == 200
    assert response.json()["nombre"] == "Laptop actualizada"
    assert Decimal(response.json()["precio"]) == Decimal("18000.50")
    assert response.json()["stock"] == 7


def test_eliminar_producto(client):
    creado = client.post(
        "/productos/",
        json={
            "nombre": "Audífonos",
            "precio": 800.00,
            "stock": 15
        }
    )

    producto_id = creado.json()["id"]

    response = client.delete(f"/productos/{producto_id}")

    assert response.status_code == 204

    # Confirmar que ya no existe.
    response_get = client.get(f"/productos/{producto_id}")
    assert response_get.status_code == 404


@pytest.mark.parametrize(
    "datos",
    [
        {"nombre": "Producto", "precio": 0, "stock": 5},
        {"nombre": "Producto", "precio": -10, "stock": 5},
        {"nombre": "Producto", "precio": 10.123, "stock": 5},
        {"nombre": "Producto", "precio": 10, "stock": -1},
    ]
)
def test_rechazar_datos_invalidos(client, datos):
    response = client.post("/productos/", json=datos)

    assert response.status_code == 422


def test_obtener_producto_inexistente(client):
    response = client.get("/productos/99999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Producto no encontrado"


def test_actualizar_producto_inexistente(client):
    response = client.put(
        "/productos/99999",
        json={
            "nombre": "No existe",
            "precio": 100,
            "stock": 1
        }
    )

    assert response.status_code == 404


def test_eliminar_producto_inexistente(client):
    response = client.delete("/productos/99999")

    assert response.status_code == 404
