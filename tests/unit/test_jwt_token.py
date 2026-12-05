
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from infrastructure.jwt_token import PyJWTAdapter


CLAVE_PRUEBAS = "clave-segura-exclusiva-para-pruebas-123456789"


def configurar_jwt(monkeypatch):
    """Configura las variables de entorno para las pruebas."""

    monkeypatch.setenv("SECRET_KEY", CLAVE_PRUEBAS)
    monkeypatch.setenv("JWT_ALGORITHM", "HS256")
    monkeypatch.setenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")


def crear_token_personalizado(**cambios):
    """Genera un token para probar diferentes claims."""

    ahora = datetime.now(timezone.utc)

    payload = {
        "sub": "1",
        "rol": "CONSULTA",
        "tipo": "access",
        "iat": ahora,
        "exp": ahora + timedelta(minutes=5)
    }

    payload.update(cambios)

    return jwt.encode(
        payload,
        CLAVE_PRUEBAS,
        algorithm="HS256"
    )


# --------------------------------------------------
# 1. VALIDACIÓN DE CONFIGURACIÓN
# --------------------------------------------------

def test_rechaza_secret_key_menor_a_32_bytes(monkeypatch):
    configurar_jwt(monkeypatch)

    monkeypatch.setenv("SECRET_KEY", "clave-corta")

    with pytest.raises(
        RuntimeError,
        match="32 bytes"
    ):
        PyJWTAdapter()


def test_rechaza_algoritmo_distinto_de_hs256(monkeypatch):
    configurar_jwt(monkeypatch)

    monkeypatch.setenv("JWT_ALGORITHM", "HS512")

    with pytest.raises(
        RuntimeError,
        match="HS256"
    ):
        PyJWTAdapter()


def test_rechaza_expiracion_no_numerica(monkeypatch):
    configurar_jwt(monkeypatch)

    monkeypatch.setenv(
        "ACCESS_TOKEN_EXPIRE_MINUTES",
        "treinta"
    )

    with pytest.raises(
        RuntimeError,
        match="entero"
    ):
        PyJWTAdapter()


def test_rechaza_expiracion_cero(monkeypatch):
    configurar_jwt(monkeypatch)

    monkeypatch.setenv(
        "ACCESS_TOKEN_EXPIRE_MINUTES",
        "0"
    )

    with pytest.raises(
        RuntimeError,
        match="mayor que cero"
    ):
        PyJWTAdapter()


def test_rechaza_expiracion_negativa(monkeypatch):
    configurar_jwt(monkeypatch)

    monkeypatch.setenv(
        "ACCESS_TOKEN_EXPIRE_MINUTES",
        "-10"
    )

    with pytest.raises(
        RuntimeError,
        match="mayor que cero"
    ):
        PyJWTAdapter()


# --------------------------------------------------
# 2. VALIDACIÓN DE CLAIMS DEL TOKEN
# --------------------------------------------------

def test_rechaza_token_con_tipo_incorrecto(monkeypatch):
    configurar_jwt(monkeypatch)

    adapter = PyJWTAdapter()

    token = crear_token_personalizado(
        tipo="refresh"
    )

    resultado = adapter.verificar_token(token)

    assert resultado is None


def test_rechaza_token_con_sub_no_numerico(monkeypatch):
    configurar_jwt(monkeypatch)

    adapter = PyJWTAdapter()

    token = crear_token_personalizado(
        sub="usuario_invalido"
    )

    resultado = adapter.verificar_token(token)

    assert resultado is None


def test_rechaza_token_con_sub_cero(monkeypatch):
    configurar_jwt(monkeypatch)

    adapter = PyJWTAdapter()

    token = crear_token_personalizado(
        sub="0"
    )

    resultado = adapter.verificar_token(token)

    assert resultado is None


def test_rechaza_token_con_rol_no_textual(monkeypatch):
    configurar_jwt(monkeypatch)

    adapter = PyJWTAdapter()

    token = crear_token_personalizado(
        rol=123
    )

    resultado = adapter.verificar_token(token)

    assert resultado is None


def test_rechaza_token_sin_claim_obligatorio(monkeypatch):
    configurar_jwt(monkeypatch)

    adapter = PyJWTAdapter()

    token = crear_token_personalizado()

    payload = jwt.decode(
        token,
        CLAVE_PRUEBAS,
        algorithms=["HS256"],
        options={"verify_signature": False}
    )

    del payload["rol"]

    token_incompleto = jwt.encode(
        payload,
        CLAVE_PRUEBAS,
        algorithm="HS256"
    )

    resultado = adapter.verificar_token(token_incompleto)

    assert resultado is None
