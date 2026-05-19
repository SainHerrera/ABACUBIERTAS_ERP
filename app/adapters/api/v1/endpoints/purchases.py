from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.adapters.dependencies import get_db, require_any_authenticated
from app.adapters.schemas.compra import (
    CompraCreate,
    CompraListResponse,
    CompraReceive,
    CompraResponse,
    CompraUpdate,
    compra_to_response,
)
from app.application.services.compra_service import CompraService
from app.core.exceptions import ConflictError, NotFoundError
from app.domain.value_objects.estado_compra import EstadoCompra
from app.infrastructure.repositories.compra_repository import CompraRepositoryImpl
from app.infrastructure.repositories.product_repository import ProductRepositoryImpl
from app.infrastructure.repositories.movement_repository import MovementRepositoryImpl

router = APIRouter()


def get_compra_service(db=Depends(get_db)) -> CompraService:
    compra_repo = CompraRepositoryImpl(db)
    product_repo = ProductRepositoryImpl(db)
    movement_repo = MovementRepositoryImpl(db)
    return CompraService(
        compra_repo=compra_repo,
        product_repo=product_repo,
        movement_repo=movement_repo,
    )


@router.post(
    "/purchases",
    response_model=CompraResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_any_authenticated)],
    summary="Create a purchase order",
)
async def create_purchase(
    body: CompraCreate,
    service: CompraService = Depends(get_compra_service),
    current_user=Depends(require_any_authenticated),
):
    try:
        orden = await service.create_orden(
            id_proveedor=body.id_proveedor,
            id_usuario=current_user.id_usuario,
            detalles_data=[d.model_dump() for d in body.detalles],
            observaciones=body.observaciones,
        )
        return compra_to_response(orden)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))


@router.get(
    "/purchases",
    response_model=CompraListResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="List purchase orders with filters",
)
async def list_purchases(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    id_proveedor: int | None = Query(None),
    estado: EstadoCompra | None = Query(None),
    service: CompraService = Depends(get_compra_service),
):
    result = await service.get_ordenes(
        skip=skip, limit=limit, id_proveedor=id_proveedor, estado=estado
    )
    return CompraListResponse(
        items=[compra_to_response(c) for c in result["items"]],
        total=result["total"],
        skip=result["skip"],
        limit=result["limit"],
    )


@router.get(
    "/purchases/{purchase_id}",
    response_model=CompraResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Get purchase order by ID",
)
async def get_purchase(
    purchase_id: int,
    service: CompraService = Depends(get_compra_service),
):
    try:
        orden = await service.get_orden(purchase_id)
        return compra_to_response(orden)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put(
    "/purchases/{purchase_id}",
    response_model=CompraResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Update purchase order",
)
async def update_purchase(
    purchase_id: int,
    body: CompraUpdate,
    service: CompraService = Depends(get_compra_service),
):
    try:
        update_data = body.model_dump(exclude_unset=True)
        detalles = update_data.pop("detalles", None)
        orden = await service.update_orden(
            purchase_id, detalles_data=detalles, **update_data
        )
        return compra_to_response(orden)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))


@router.delete(
    "/purchases/{purchase_id}",
    response_model=CompraResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Cancel purchase order",
)
async def cancel_purchase(
    purchase_id: int,
    service: CompraService = Depends(get_compra_service),
):
    try:
        orden = await service.cancelar_orden(purchase_id)
        return compra_to_response(orden)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.post(
    "/purchases/{purchase_id}/receive",
    response_model=CompraResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Receive purchase order (auto stock entry)",
)
async def receive_purchase(
    purchase_id: int,
    body: CompraReceive = Depends(lambda: CompraReceive()),
    service: CompraService = Depends(get_compra_service),
    current_user=Depends(require_any_authenticated),
):
    try:
        orden = await service.recibir_orden(
            purchase_id, current_user.id_usuario, parcial=body.parcial
        )
        return compra_to_response(orden)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
