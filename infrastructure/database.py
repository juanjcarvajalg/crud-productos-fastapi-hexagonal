
import os

from pathlib import Path
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Numeric,
    Boolean,
    URL
)
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv


# Cargar variables de entorno desde el archivo .env
BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


# Obtener configuración de PostgreSQL
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME")


# Validar configuración obligatoria
variables_obligatorias = {
    "DB_USER": DB_USER,
    "DB_PASSWORD": DB_PASSWORD,
    "DB_NAME": DB_NAME
}

faltantes = [
    nombre
    for nombre, valor in variables_obligatorias.items()
    if not valor
]

if faltantes:
    raise RuntimeError(
        "Faltan variables de configuración: "
        + ", ".join(faltantes)
    )


# Construir URL de conexión de forma segura
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME
)


# Crear motor de SQLAlchemy
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)


# Crear sesiones
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# Base declarativa
Base = declarative_base()


# ==========================================
# MODELO ORM DE PRODUCTOS
# ==========================================

class ProductoORM(Base):
    """Modelo exclusivo de persistencia."""

    __tablename__ = "productos"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    nombre = Column(
        String(150),
        nullable=False
    )

    precio = Column(
        Numeric(10, 2),
        nullable=False
    )

    stock = Column(
        Integer,
        nullable=False
    )


# ==========================================
# MODELO ORM DE USUARIOS
# ==========================================

class UsuarioORM(Base):
    """Modelo exclusivo de persistencia de usuarios."""

    __tablename__ = "usuarios"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    nombre = Column(
        String(150),
        nullable=False
    )

    email = Column(
        String(255),
        nullable=False,
        unique=True,
        index=True
    )

    password_hash = Column(
        String(255),
        nullable=False
    )

    rol = Column(
        String(20),
        nullable=False
    )

    activo = Column(
        Boolean,
        nullable=False,
        default=True
    )