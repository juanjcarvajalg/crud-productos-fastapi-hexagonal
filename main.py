

import logging
from pathlib import Path
from typing import Generator

from fastapi import Request, FastAPI, Depends
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles

from sqlalchemy.orm import Session

from domain.exceptions import RepositoryError

from application.use_cases import ProductoUseCases
from application.usuario_use_cases import UsuarioUseCases

from infrastructure.database import (
    Base,
    engine,
    SessionLocal
)

from infrastructure.usuario_router import (
    usuario_router,
    get_usuario_use_cases
)

from infrastructure.postgres_repo import PostgresProductoRepository
from infrastructure.usuario_repo import PostgresUsuarioRepository
from infrastructure.password_hasher import Argon2PasswordHasher
from infrastructure.jwt_token import PyJWTAdapter
from infrastructure.auth_dependencies import get_db

from infrastructure.api_router import (
    router,
    get_use_cases
)


# Directorios de la aplicación
BASE_DIR = Path(__file__).resolve().parent
WEB_DIR = BASE_DIR / "web"


# Crear tablas si no existen
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="CRUD Productos - Hexagonal + PostgreSQL"
)


logger = logging.getLogger(__name__)


@app.exception_handler(RepositoryError)
async def repository_error_handler(
    request: Request,
    exc: RepositoryError
):
    logger.error(
        "Error del repositorio: %s",
        exc,
        exc_info=(type(exc), exc, exc.__traceback__)
    )

    return JSONResponse(
        status_code=500,
        content={
            "detail": "Error interno al acceder a la base de datos."
        }
    )


# --------------------------------------------------
# Dependencias de productos
# --------------------------------------------------

def get_postgres_use_cases(
    db: Session = Depends(get_db)
) -> ProductoUseCases:

    repo = PostgresProductoRepository(db=db)

    return ProductoUseCases(repo=repo)


# Mantener la inyección existente del router de productos
app.dependency_overrides[get_use_cases] = get_postgres_use_cases


# --------------------------------------------------
# Dependencias de usuarios
# --------------------------------------------------

def get_postgres_usuario_use_cases(
    db: Session = Depends(get_db)
) -> UsuarioUseCases:
    repo = PostgresUsuarioRepository(db=db)
    password_hasher = Argon2PasswordHasher()
    jwt_token = PyJWTAdapter()

    return UsuarioUseCases(
        repo=repo,
        password_hasher=password_hasher,
        jwt_token=jwt_token
    )
app.dependency_overrides[
    get_usuario_use_cases
] = get_postgres_usuario_use_cases

# --------------------------------------------------
# Registrar los endpoints REST existentes
# --------------------------------------------------

app.include_router(router)
app.include_router(usuario_router)


# Publicar los archivos estáticos de la página web
app.mount(
    "/web",
    StaticFiles(directory=str(WEB_DIR)),
    name="web"
)


# Página principal
@app.get("/", include_in_schema=False)
def pagina_principal():

    return FileResponse(WEB_DIR / "index.html")
