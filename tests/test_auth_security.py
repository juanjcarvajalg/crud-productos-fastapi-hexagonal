
from datetime import datetime, timedelta, timezone
import os

import jwt
import pytest

from fastapi import FastAPI, Depends
from fastapi.testclient import TestClient

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from application.use_cases import ProductoUseCases
from application.usuario_use_cases import UsuarioUseCases

from domain.entities import RolUsuario

from infrastructure.database import (
    Base,
    UsuarioORM
)

from infrastructure.auth_dependencies import get_db
from infrastructure.api_router import router, get_use_cases
from infrastructure.usuario_router import (
    usuario_router,
    get_usuario_use_cases
)

from infrastructure.postgres_repo import PostgresProductoRepository
from infrastructure.usuario_repo import PostgresUsuarioRepository
from infrastructure.password_hasher import Argon2PasswordHasher
from infrastructure.jwt_token import PyJWTAdapter


# --------------------------------------------------
# FIXTURE: APLICACIÓN Y BASE DE DATOS AISLADAS
# --------------------------------------------------

@pytest.fixture
def seguridad(monkeypatch):

    # Configuración JWT exclusiva para las pruebas.
    monkeypatch.setenv(
        "SECRET_KEY",
        "clave-segura-exclusiva-para-pruebas-123456789"
    )
    monkeypatch.setenv("JWT_ALGORITHM", "HS256")
    monkeypatch.setenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")

    # Base de datos SQLite en memoria.
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine
    )

    Base.metadata.create_all(bind=test_engine)

    # Sustituye exclusivamente la conexión a PostgreSQL.
    def override_get_db():

        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()

    # Casos de uso reales de productos.
    def get_test_use_cases(
        db=Depends(get_db)
    ):

        repo = PostgresProductoRepository(db=db)

        return ProductoUseCases(repo=repo)

    # Casos de uso reales de usuarios.
    def get_test_usuario_use_cases(
        db=Depends(get_db)
    ):

        repo = PostgresUsuarioRepository(db=db)

        return UsuarioUseCases(
            repo=repo,
            password_hasher=Argon2PasswordHasher(),
            jwt_token=PyJWTAdapter()
        )

    app_test = FastAPI()

    app_test.include_router(router)
    app_test.include_router(usuario_router)

    app_test.dependency_overrides[get_db] = override_get_db

    app_test.dependency_overrides[
        get_use_cases
    ] = get_test_use_cases

    app_test.dependency_overrides[
        get_usuario_use_cases
    ] = get_test_usuario_use_cases

    # IMPORTANTE:
    # No anulamos get_current_user ni require_admin.
    # Se ejecutará la autenticación real.

    try:

        with TestClient(app_test) as client:

            yield {
                "client": client,
                "session_factory": TestingSessionLocal
            }

    finally:

        app_test.dependency_overrides.clear()

        Base.metadata.drop_all(bind=test_engine)

        test_engine.dispose()


# --------------------------------------------------
# UTILIDADES PARA LAS PRUEBAS
# --------------------------------------------------

def crear_usuario(
    seguridad,
    rol=RolUsuario.CONSULTA,
    activo=True,
    password="PasswordSeguro123"
):

    session_factory = seguridad["session_factory"]

    password_hash = Argon2PasswordHasher().hash_password(
        password
    )

    with session_factory() as db:

        usuario = UsuarioORM(
            nombre="Usuario de prueba",
            email=f"{rol.value.lower()}@test.com",
            password_hash=password_hash,
            rol=rol.value,
            activo=activo
        )

        db.add(usuario)
        db.commit()
        db.refresh(usuario)

        return usuario.id


def crear_token(usuario_id, rol):

    return PyJWTAdapter().crear_token_acceso(
        usuario_id=usuario_id,
        rol=rol.value
    )


def headers_token(token):

    return {
        "Authorization": f"Bearer {token}"
    }


def crear_producto(client, token):

    return client.post(
        "/productos/",
        headers=headers_token(token),
        json={
            "nombre": "Producto de seguridad",
            "precio": 100.00,
            "stock": 10
        }
    )


# --------------------------------------------------
# 1. REGISTRO DE USUARIOS
# --------------------------------------------------

def test_registro_asigna_rol_consulta(seguridad):

    client = seguridad["client"]

    response = client.post(
        "/usuarios/registro",
        json={
            "nombre": "Usuario nuevo",
            "email": "nuevo@test.com",
            "password": "PasswordSeguro123"
        }
    )

    assert response.status_code == 201
    assert response.json()["rol"] == "CONSULTA"
    assert response.json()["activo"] is True

    assert "password" not in response.json()
    assert "password_hash" not in response.json()

    with seguridad["session_factory"]() as db:

        usuario = (
            db.query(UsuarioORM)
            .filter(
                UsuarioORM.email == "nuevo@test.com"
            )
            .first()
        )

        assert usuario is not None
        assert usuario.password_hash != "PasswordSeguro123"

        assert Argon2PasswordHasher().verify_password(
            "PasswordSeguro123",
            usuario.password_hash
        )


def test_registro_rechaza_email_duplicado(seguridad):

    client = seguridad["client"]

    datos = {
        "nombre": "Usuario",
        "email": "duplicado@test.com",
        "password": "PasswordSeguro123"
    }

    primera_respuesta = client.post(
        "/usuarios/registro",
        json=datos
    )

    segunda_respuesta = client.post(
        "/usuarios/registro",
        json=datos
    )

    assert primera_respuesta.status_code == 201
    assert segunda_respuesta.status_code == 409


# --------------------------------------------------
# 2. LOGIN
# --------------------------------------------------

def test_login_correcto_genera_token(seguridad):

    client = seguridad["client"]

    client.post(
        "/usuarios/registro",
        json={
            "nombre": "Usuario login",
            "email": "login@test.com",
            "password": "PasswordSeguro123"
        }
    )

    response = client.post(
        "/usuarios/login",
        json={
            "email": "LOGIN@test.com",
            "password": "PasswordSeguro123"
        }
    )

    assert response.status_code == 200

    datos = response.json()

    assert datos["token_type"] == "bearer"
    assert isinstance(datos["access_token"], str)

    payload = PyJWTAdapter().verificar_token(
        datos["access_token"]
    )

    assert payload is not None
    assert payload["rol"] == "CONSULTA"


def test_login_rechaza_password_incorrecto(seguridad):

    client = seguridad["client"]

    client.post(
        "/usuarios/registro",
        json={
            "nombre": "Usuario login",
            "email": "login-error@test.com",
            "password": "PasswordSeguro123"
        }
    )

    response = client.post(
        "/usuarios/login",
        json={
            "email": "login-error@test.com",
            "password": "PasswordIncorrecto123"
        }
    )

    assert response.status_code == 401


def test_login_rechaza_usuario_inactivo(seguridad):

    client = seguridad["client"]

    usuario_id = crear_usuario(
        seguridad,
        activo=False
    )

    response = client.post(
        "/usuarios/login",
        json={
            "email": "consulta@test.com",
            "password": "PasswordSeguro123"
        }
    )

    assert response.status_code == 401


# --------------------------------------------------
# 3. AUTENTICACIÓN JWT
# --------------------------------------------------

def test_acceso_sin_token_retorna_401(seguridad):

    client = seguridad["client"]

    response = client.get("/productos/")

    assert response.status_code == 401


def test_acceso_con_token_invalido_retorna_401(seguridad):

    client = seguridad["client"]

    response = client.get(
        "/productos/",
        headers=headers_token("token.invalido")
    )

    assert response.status_code == 401


def test_acceso_con_token_manipulado_retorna_401(seguridad):

    client = seguridad["client"]

    usuario_id = crear_usuario(seguridad)

    token = crear_token(
        usuario_id,
        RolUsuario.CONSULTA
    )

    partes = token.split(".")

    primera_letra = partes[2][0]

    partes[2] = (
        "A" if primera_letra != "A" else "B"
    ) + partes[2][1:]

    token_manipulado = ".".join(partes)

    response = client.get(
        "/productos/",
        headers=headers_token(token_manipulado)
    )

    assert response.status_code == 401


def test_acceso_con_token_expirado_retorna_401(seguridad):

    client = seguridad["client"]

    ahora = datetime.now(timezone.utc)

    payload = {
        "sub": "1",
        "rol": "ADMIN",
        "tipo": "access",
        "iat": ahora - timedelta(minutes=10),
        "exp": ahora - timedelta(minutes=5)
    }

    token_expirado = jwt.encode(
        payload,
        os.environ["SECRET_KEY"],
        algorithm="HS256"
    )

    response = client.get(
        "/productos/",
        headers=headers_token(token_expirado)
    )

    assert response.status_code == 401


def test_usuario_inexistente_retorna_401(seguridad):

    client = seguridad["client"]

    token = crear_token(
        99999,
        RolUsuario.CONSULTA
    )

    response = client.get(
        "/productos/",
        headers=headers_token(token)
    )

    assert response.status_code == 401


def test_usuario_inactivo_no_puede_usar_token(seguridad):

    client = seguridad["client"]

    usuario_id = crear_usuario(
        seguridad,
        activo=False
    )

    token = crear_token(
        usuario_id,
        RolUsuario.CONSULTA
    )

    response = client.get(
        "/productos/",
        headers=headers_token(token)
    )

    assert response.status_code == 401


# --------------------------------------------------
# 4. AUTORIZACIÓN POR ROLES
# --------------------------------------------------

def test_consulta_puede_listar_productos(seguridad):

    client = seguridad["client"]

    usuario_id = crear_usuario(
        seguridad,
        RolUsuario.CONSULTA
    )

    token = crear_token(
        usuario_id,
        RolUsuario.CONSULTA
    )

    response = client.get(
        "/productos/",
        headers=headers_token(token)
    )

    assert response.status_code == 200


def test_consulta_no_puede_modificar_productos(seguridad):

    client = seguridad["client"]

    usuario_id = crear_usuario(
        seguridad,
        RolUsuario.CONSULTA
    )

    token = crear_token(
        usuario_id,
        RolUsuario.CONSULTA
    )

    headers = headers_token(token)

    respuesta_crear = client.post(
        "/productos/",
        headers=headers,
        json={
            "nombre": "Producto",
            "precio": 100,
            "stock": 10
        }
    )

    respuesta_actualizar = client.put(
        "/productos/1",
        headers=headers,
        json={
            "nombre": "Producto actualizado",
            "precio": 150,
            "stock": 20
        }
    )

    respuesta_eliminar = client.delete(
        "/productos/1",
        headers=headers
    )

    assert respuesta_crear.status_code == 403
    assert respuesta_actualizar.status_code == 403
    assert respuesta_eliminar.status_code == 403


def test_admin_puede_realizar_crud(seguridad):

    client = seguridad["client"]

    usuario_id = crear_usuario(
        seguridad,
        RolUsuario.ADMIN
    )

    token = crear_token(
        usuario_id,
        RolUsuario.ADMIN
    )

    headers = headers_token(token)

    # Crear
    respuesta_crear = client.post(
        "/productos/",
        headers=headers,
        json={
            "nombre": "Producto administrador",
            "precio": 100,
            "stock": 10
        }
    )

    assert respuesta_crear.status_code == 201

    producto_id = respuesta_crear.json()["id"]

    # Consultar
    respuesta_consultar = client.get(
        f"/productos/{producto_id}",
        headers=headers
    )

    assert respuesta_consultar.status_code == 200

    # Actualizar
    respuesta_actualizar = client.put(
        f"/productos/{producto_id}",
        headers=headers,
        json={
            "nombre": "Producto actualizado",
            "precio": 200,
            "stock": 20
        }
    )

    assert respuesta_actualizar.status_code == 200

    # Eliminar
    respuesta_eliminar = client.delete(
        f"/productos/{producto_id}",
        headers=headers
    )

    assert respuesta_eliminar.status_code == 204


# --------------------------------------------------
# 5. CAMBIO DE ROL DESPUÉS DE EMITIR EL TOKEN
# --------------------------------------------------

def test_cambio_de_rol_en_bd_revoca_permisos_admin(seguridad):

    client = seguridad["client"]

    session_factory = seguridad["session_factory"]

    usuario_id = crear_usuario(
        seguridad,
        RolUsuario.ADMIN
    )

    # Emitir token cuando el usuario es ADMIN.
    token = crear_token(
        usuario_id,
        RolUsuario.ADMIN
    )

    # Cambiar el rol directamente en la base de datos.
    with session_factory() as db:

        usuario = (
            db.query(UsuarioORM)
            .filter(UsuarioORM.id == usuario_id)
            .first()
        )

        usuario.rol = RolUsuario.CONSULTA.value

        db.commit()

    # El token sigue siendo válido, pero el permiso debe cambiar.
    response = client.post(
        "/productos/",
        headers=headers_token(token),
        json={
            "nombre": "Producto",
            "precio": 100,
            "stock": 10
        }
    )

    assert response.status_code == 403

    # El usuario todavía puede consultar.
    response_consulta = client.get(
        "/productos/",
        headers=headers_token(token)
    )

    assert response_consulta.status_code == 200
