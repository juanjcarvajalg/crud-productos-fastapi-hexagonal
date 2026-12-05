from unittest.mock import MagicMock
from types import SimpleNamespace

import pytest
from sqlalchemy.exc import SQLAlchemyError

from domain.exceptions import RepositoryError
from infrastructure.postgres_repo import PostgresProductoRepository


def crear_repositorio():
    db = MagicMock()
    repo = PostgresProductoRepository(db)
    return repo, db


def test_error_si_falla_el_rollback():
    repo, db = crear_repositorio()

    db.rollback.side_effect = SQLAlchemyError("Error de rollback")

    with pytest.raises(RepositoryError, match="también el rollback"):
        repo._manejar_error(
            "consultar producto",
            SQLAlchemyError("Error de consulta")
        )

    db.rollback.assert_called_once()


def test_error_al_consultar_producto():
    repo, db = crear_repositorio()

    db.query.return_value.filter.return_value.first.side_effect = (
        SQLAlchemyError("Error de consulta")
    )

    with pytest.raises(RepositoryError, match="consultar producto"):
        repo.obtener_por_id(1)

    db.rollback.assert_called_once()


def test_error_al_listar_productos():
    repo, db = crear_repositorio()

    db.query.return_value.all.side_effect = (
        SQLAlchemyError("Error al listar")
    )

    with pytest.raises(RepositoryError, match="listar productos"):
        repo.listar()

    db.rollback.assert_called_once()


def test_error_al_eliminar_producto():
    repo, db = crear_repositorio()

    modelo = SimpleNamespace(id=1)
    db.query.return_value.filter.return_value.first.return_value = modelo

    db.delete.side_effect = SQLAlchemyError("Error al eliminar")

    with pytest.raises(RepositoryError, match="eliminar producto"):
        repo.eliminar(1)

    db.rollback.assert_called_once()