from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.adapters.dependencies import get_db, require_any_authenticated, require_warehouse
from app.adapters.schemas.product import (
    ProductCreate,
    ProductListResponse,
    ProductResponse,
    ProductUpdate,
    product_to_response,
)
from app.application.services.product_service import ProductService
from app.application.services.proveedor_service import ProveedorService
from app.core.exceptions import ConflictError, NotFoundError
from app.infrastructure.repositories.movement_repository import MovementRepositoryImpl
from app.infrastructure.repositories.product_repository import ProductRepositoryImpl
from app.infrastructure.repositories.proveedor_repository import ProveedorRepositoryImpl

router = APIRouter()


def get_product_service(db=Depends(get_db)) -> ProductService:
    product_repo = ProductRepositoryImpl(db)
    movement_repo = MovementRepositoryImpl(db)
    return ProductService(product_repo, movement_repo)


def get_provider_service(db=Depends(get_db)) -> ProveedorService:
    proveedor_repo = ProveedorRepositoryImpl(db)
    return ProveedorService(proveedor_repo)


async def _provider_names_map(service: ProveedorService) -> dict[int, str]:
    result = await service.get_proveedores(limit=1000)
    return {p.id_proveedor: p.nombre_empresa for p in result["items"] if p.id_proveedor}


@router.post(
    "/products",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_warehouse)],
    summary="Create a new product",
)
async def create_product(
    body: ProductCreate,
    service: ProductService = Depends(get_product_service),
    provider_service: ProveedorService = Depends(get_provider_service),
):
    try:
        product = await service.create_product(
            nombre=body.nombre,
            descripcion=body.descripcion,
            unidad_medida=body.unidad_medida,
            precio_unitario=float(body.precio_unitario),
            stock_inicial=body.stock_inicial,
            stock_minimo=body.stock_minimo,
            id_proveedor=body.id_proveedor,
        )
        provider_names = await _provider_names_map(provider_service)
        return product_to_response(product, provider_names)
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"{type(e).__name__}: {str(e)}")


@router.get(
    "/products",
    response_model=ProductListResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="List products with search and pagination",
)
async def list_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    search: str | None = Query(None),
    service: ProductService = Depends(get_product_service),
    provider_service: ProveedorService = Depends(get_provider_service),
):
    result = await service.get_products(skip=skip, limit=limit, search=search)
    provider_names = await _provider_names_map(provider_service)
    return ProductListResponse(
        items=[product_to_response(p, provider_names) for p in result["items"]],
        total=result["total"],
        skip=result["skip"],
        limit=result["limit"],
    )


@router.get(
    "/products/{product_id}",
    response_model=ProductResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Get product by ID",
)
async def get_product(
    product_id: int,
    service: ProductService = Depends(get_product_service),
    provider_service: ProveedorService = Depends(get_provider_service),
):
    try:
        product = await service.get_product(product_id)
        provider_names = await _provider_names_map(provider_service)
        return product_to_response(product, provider_names)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put(
    "/products/{product_id}",
    response_model=ProductResponse,
    dependencies=[Depends(require_warehouse)],
    summary="Update product",
)
async def update_product(
    product_id: int,
    body: ProductUpdate,
    service: ProductService = Depends(get_product_service),
    provider_service: ProveedorService = Depends(get_provider_service),
):
    try:
        update_data = body.model_dump(exclude_unset=True)
        product = await service.update_product(product_id, **update_data)
        provider_names = await _provider_names_map(provider_service)
        return product_to_response(product, provider_names)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.delete(
    "/products/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_warehouse)],
    summary="Delete product (soft delete if movements exist)",
)
async def delete_product(
    product_id: int,
    service: ProductService = Depends(get_product_service),
):
    try:
        await service.delete_product(product_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
