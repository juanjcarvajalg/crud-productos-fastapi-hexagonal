
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from application.use_cases import ProductoUseCases

from domain.entities import Usuario
from infrastructure.auth_dependencies import (
    get_current_user,
    require_admin
)

# DTOs exclusivos de la capa HTTP
class ProductoInputDTO(BaseModel):
    nombre: str
    precio: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    stock: int = Field(ge=0)


class ProductoOutputDTO(BaseModel):
    id: int
    nombre: str
    precio: Decimal
    stock: int


router = APIRouter(prefix="/productos", tags=["Productos"])


# Placeholder que se inyectará desde main.py
def get_use_cases() -> ProductoUseCases:
    raise NotImplementedError


@router.post(
    "/",
    response_model=ProductoOutputDTO,
    status_code=status.HTTP_201_CREATED
)
def crear_producto(
    datos: ProductoInputDTO,
    uc: ProductoUseCases = Depends(get_use_cases),
    usuario: Usuario = Depends(require_admin)
):
    try:
        return uc.crear(datos.nombre, datos.precio, datos.stock)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=list[ProductoOutputDTO])
def listar_productos(
    uc: ProductoUseCases = Depends(get_use_cases),
    usuario: Usuario = Depends(get_current_user)
):
    return uc.listar_todos()


@router.get("/{producto_id}", response_model=ProductoOutputDTO)
def obtener_producto(
    producto_id: int,
    uc: ProductoUseCases = Depends(get_use_cases),
    usuario: Usuario = Depends(get_current_user)
):
    try:
        return uc.obtener(producto_id)
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.put("/{producto_id}", response_model=ProductoOutputDTO)
def actualizar_producto(
    producto_id: int,
    datos: ProductoInputDTO,
    uc: ProductoUseCases = Depends(get_use_cases),
    usuario: Usuario = Depends(require_admin)
):
    try:
        return uc.actualizar(
            producto_id,
            datos.nombre,
            datos.precio,
            datos.stock
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete(
    "/{producto_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def eliminar_producto(
    producto_id: int,
    uc: ProductoUseCases = Depends(get_use_cases),
    usuario: Usuario = Depends(require_admin)
):
    try:
        uc.eliminar(producto_id)
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))

