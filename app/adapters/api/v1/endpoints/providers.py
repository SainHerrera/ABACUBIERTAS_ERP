from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.adapters.dependencies import get_db, require_admin, require_any_authenticated
from app.adapters.schemas.proveedor import (
    ProveedorCreate,
    ProveedorListResponse,
    ProveedorResponse,
    ProveedorUpdate,
    proveedor_to_response,
)
from app.application.services.proveedor_service import ProveedorService
from app.core.exceptions import ConflictError, NotFoundError
from app.domain.value_objects.proveedor_estado import CategoriaMaterial, ProveedorEstado
from app.infrastructure.repositories.proveedor_repository import ProveedorRepositoryImpl

router = APIRouter()


def get_proveedor_service(db=Depends(get_db)) -> ProveedorService:
    proveedor_repo = ProveedorRepositoryImpl(db)
    return ProveedorService(proveedor_repo)


@router.post(
    "/providers",
    response_model=ProveedorResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_any_authenticated)],
    summary="Create a new provider",
)
async def create_provider(
    body: ProveedorCreate,
    service: ProveedorService = Depends(get_proveedor_service),
):
    try:
        proveedor = await service.create_proveedor(
            nombre_empresa=body.nombre_empresa,
            nit=body.nit,
            contacto=body.contacto,
            telefono=body.telefono,
            email=body.email,
            direccion=body.direccion,
            ciudad=body.ciudad,
            categoria_material=body.categoria_material,
            condiciones_pago=body.condiciones_pago,
            observaciones=body.observaciones,
        )
        return proveedor_to_response(proveedor)
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))


@router.get(
    "/providers",
    response_model=ProveedorListResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="List providers with search and filters",
)
async def list_providers(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    search: str | None = Query(None),
    estado: ProveedorEstado | None = Query(None),
    categoria: CategoriaMaterial | None = Query(None),
    service: ProveedorService = Depends(get_proveedor_service),
):
    result = await service.get_proveedores(skip=skip, limit=limit, search=search, estado=estado, categoria=categoria)
    return ProveedorListResponse(
        items=[proveedor_to_response(p) for p in result["items"]],
        total=result["total"],
        skip=result["skip"],
        limit=result["limit"],
    )


@router.get(
    "/providers/{provider_id}",
    response_model=ProveedorResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Get provider by ID",
)
async def get_provider(
    provider_id: int,
    service: ProveedorService = Depends(get_proveedor_service),
):
    try:
        proveedor = await service.get_proveedor(provider_id)
        return proveedor_to_response(proveedor)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put(
    "/providers/{provider_id}",
    response_model=ProveedorResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Update provider",
)
async def update_provider(
    provider_id: int,
    body: ProveedorUpdate,
    service: ProveedorService = Depends(get_proveedor_service),
):
    try:
        update_data = body.model_dump(exclude_unset=True)
        proveedor = await service.update_proveedor(provider_id, **update_data)
        return proveedor_to_response(proveedor)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))


@router.delete(
    "/providers/{provider_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
    summary="Delete provider (soft delete)",
)
async def delete_provider(
    provider_id: int,
    service: ProveedorService = Depends(get_proveedor_service),
):
    try:
        await service.delete_proveedor(provider_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
