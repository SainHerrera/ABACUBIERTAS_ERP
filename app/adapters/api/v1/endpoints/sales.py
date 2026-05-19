from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.adapters.dependencies import get_db, require_any_authenticated
from app.adapters.schemas.venta import (
    VentaConvertQuote,
    VentaCreate,
    VentaListResponse,
    VentaResponse,
    VentaUpdate,
    venta_to_response,
)
from app.application.services.venta_service import InsufficientStockError, VentaService
from app.core.exceptions import ConflictError, NotFoundError
from app.domain.value_objects.estado_venta import EstadoVenta
from app.infrastructure.repositories.venta_repository import VentaRepositoryImpl
from app.infrastructure.repositories.product_repository import ProductRepositoryImpl
from app.infrastructure.repositories.movement_repository import MovementRepositoryImpl
from app.infrastructure.repositories.cotizacion_repository import CotizacionRepositoryImpl

router = APIRouter()


def get_venta_service(db=Depends(get_db)) -> VentaService:
    venta_repo = VentaRepositoryImpl(db)
    product_repo = ProductRepositoryImpl(db)
    movement_repo = MovementRepositoryImpl(db)
    cotizacion_repo = CotizacionRepositoryImpl(db)
    return VentaService(
        venta_repo=venta_repo,
        product_repo=product_repo,
        movement_repo=movement_repo,
        cotizacion_repo=cotizacion_repo,
    )


@router.post(
    "/sales",
    response_model=VentaResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_any_authenticated)],
    summary="Create a new sale",
)
async def create_sale(
    body: VentaCreate,
    service: VentaService = Depends(get_venta_service),
    current_user=Depends(require_any_authenticated),
):
    try:
        venta = await service.create_venta(
            id_cliente=body.id_cliente,
            id_usuario=current_user.id_usuario,
            detalles_data=[d.model_dump() for d in body.detalles],
            observaciones=body.observaciones,
        )
        return venta_to_response(venta)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except InsufficientStockError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))


@router.post(
    "/sales/convert-quote/{quote_id}",
    response_model=VentaResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_any_authenticated)],
    summary="Convert approved quote to sale",
)
async def convert_quote_to_sale(
    quote_id: int,
    body: VentaConvertQuote = Depends(lambda: VentaConvertQuote()),
    service: VentaService = Depends(get_venta_service),
    current_user=Depends(require_any_authenticated),
):
    try:
        venta = await service.convertir_desde_cotizacion(
            id_cotizacion=quote_id,
            id_usuario=current_user.id_usuario,
            observaciones=body.observaciones,
        )
        return venta_to_response(venta)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except InsufficientStockError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))


@router.get(
    "/sales",
    response_model=VentaListResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="List sales with filters",
)
async def list_sales(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    id_cliente: int | None = Query(None),
    estado: EstadoVenta | None = Query(None),
    service: VentaService = Depends(get_venta_service),
):
    result = await service.get_ventas(
        skip=skip, limit=limit, id_cliente=id_cliente, estado=estado
    )
    return VentaListResponse(
        items=[venta_to_response(c) for c in result["items"]],
        total=result["total"],
        skip=result["skip"],
        limit=result["limit"],
    )


@router.get(
    "/sales/{sale_id}",
    response_model=VentaResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Get sale by ID",
)
async def get_sale(
    sale_id: int,
    service: VentaService = Depends(get_venta_service),
):
    try:
        venta = await service.get_venta(sale_id)
        return venta_to_response(venta)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put(
    "/sales/{sale_id}",
    response_model=VentaResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Update sale",
)
async def update_sale(
    sale_id: int,
    body: VentaUpdate,
    service: VentaService = Depends(get_venta_service),
):
    try:
        update_data = body.model_dump(exclude_unset=True)
        venta = await service.update_venta(sale_id, **update_data)
        return venta_to_response(venta)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.delete(
    "/sales/{sale_id}",
    response_model=VentaResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Cancel sale (restores stock)",
)
async def cancel_sale(
    sale_id: int,
    service: VentaService = Depends(get_venta_service),
    current_user=Depends(require_any_authenticated),
):
    try:
        venta = await service.cancelar_venta(sale_id, current_user.id_usuario)
        return venta_to_response(venta)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
