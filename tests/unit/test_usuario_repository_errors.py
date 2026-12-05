
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

from domain.entities import RolUsuario
from domain.exceptions import (
    RepositoryError,
    EmailUsuarioDuplicadoError
)
from infrastructure.usuario_repo import PostgresUsuarioRepository


def crear_repositorio():
    db = MagicMock()
    repo = PostgresUsuarioRepository(db)
    return repo, db


def crear_usuario():
    return SimpleNamespace(
        id=None,
        nombre="Usuario de prueba",
        email="usuario@test.com",
        password_hash="hash_de_prueba",
        rol=RolUsuario.CONSULTA,
        activo=True
    )


def test_error_si_falla_el_rollback():
    repo, db = crear_repositorio()

    db.rollback.side_effect = SQLAlchemyError(
        "Error de rollback"
    )

    with pytest.raises(RepositoryError, match="rollback"):
        repo._manejar_error(
            "consultar usuario",
            SQLAlchemyError("Error de consulta")
        )

    db.rollback.assert_called_once()


def test_error_al_consultar_usuario_por_email():
    repo, db = crear_repositorio()

    db.query.return_value.filter.return_value.first.side_effect = (
        SQLAlchemyError("Error de consulta")
    )

    with pytest.raises(
        RepositoryError,
        match="consultar usuario por email"
    ):
        repo.obtener_por_email("usuario@test.com")

    db.rollback.assert_called_once()


def test_error_al_consultar_usuario_por_id():
    repo, db = crear_repositorio()

    db.query.return_value.filter.return_value.first.side_effect = (
        SQLAlchemyError("Error de consulta")
    )

    with pytest.raises(
        RepositoryError,
        match="consultar usuario por ID"
    ):
        repo.obtener_por_id(1)

    db.rollback.assert_called_once()


def test_guardar_rechaza_email_duplicado():
    repo, db = crear_repositorio()

    repo.obtener_por_email = MagicMock(
        return_value=MagicMock()
    )

    with pytest.raises(EmailUsuarioDuplicadoError):
        repo.guardar(crear_usuario())

    repo.obtener_por_email.assert_called_once()
    db.add.assert_not_called()
    db.commit.assert_not_called()


def test_guardar_maneja_error_de_integridad():
    repo, db = crear_repositorio()

    repo.obtener_por_email = MagicMock(
        return_value=None
    )

    db.flush.side_effect = IntegrityError(
        "INSERT usuario",
        {},
        Exception("Violación de restricción UNIQUE")
    )

    with pytest.raises(EmailUsuarioDuplicadoError):
        repo.guardar(crear_usuario())

    db.rollback.assert_called_once()
    db.commit.assert_not_called()


def test_guardar_maneja_error_sqlalchemy():
    repo, db = crear_repositorio()

    repo.obtener_por_email = MagicMock(
        return_value=None
    )

    db.flush.side_effect = SQLAlchemyError(
        "Error al guardar usuario"
    )

    with pytest.raises(
        RepositoryError,
        match="guardar usuario"
    ):
        repo.guardar(crear_usuario())

    db.rollback.assert_called_once()
    db.commit.assert_not_called()


def test_error_de_consulta_email_revierte_transaccion():
    repo, db = crear_repositorio()

    db.query.return_value.filter.return_value.first.side_effect = (
        SQLAlchemyError("Error al consultar email")
    )

    with pytest.raises(RepositoryError):
        repo.obtener_por_email("usuario@test.com")

    db.rollback.assert_called_once()
