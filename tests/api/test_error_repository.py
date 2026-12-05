
from fastapi.testclient import TestClient
from unittest.mock import patch

from main import app
from domain.entities import Usuario, RolUsuario
from infrastructure.auth_dependencies import get_current_user
from domain.exceptions import RepositoryError


client = TestClient(app)


def test_error_global_repository():

    usuario_consulta = Usuario(
        id=1,
        nombre="Usuario de prueba",
        email="consulta@test.com",
        password_hash="hash_de_prueba",
        rol=RolUsuario.CONSULTA,
        activo=True
    )

    overrides_originales = app.dependency_overrides.copy()

    try:
        # Simular un usuario autenticado para esta prueba.
        app.dependency_overrides[get_current_user] = (
            lambda: usuario_consulta
        )

        with patch(
            "infrastructure.postgres_repo.PostgresProductoRepository.listar",
            side_effect=RepositoryError("Error simulado de PostgreSQL")
        ):

            response = client.get("/productos/")

            assert response.status_code == 500

            assert response.json() == {
                "detail": "Error interno al acceder a la base de datos."
            }

    finally:
        # Restaurar las dependencias originales de la aplicación.
        app.dependency_overrides.clear()
        app.dependency_overrides.update(overrides_originales)
