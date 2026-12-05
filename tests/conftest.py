
import pytest

from fastapi.testclient import TestClient

from main import app
from infrastructure.auth_dependencies import (
    get_current_user,
    require_admin
)
from domain.entities import Usuario, RolUsuario


@pytest.fixture
def client():
    usuario_admin = Usuario(
        id=1,
        nombre="Administrador de prueba",
        email="admin@test.com",
        password_hash="hash_de_prueba",
        rol=RolUsuario.ADMIN,
        activo=True
    )

    overrides_originales = app.dependency_overrides.copy()

    app.dependency_overrides[get_current_user] = (
        lambda: usuario_admin
    )
    app.dependency_overrides[require_admin] = (
        lambda: usuario_admin
    )

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(overrides_originales)
