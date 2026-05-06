from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.adapters.dependencies import get_db, require_any_authenticated, require_warehouse
from app.adapters.schemas.inventory_movement import (
    MovementAdjustmentCreate,
    MovementEntryCreate,
    MovementListResponse,
    MovementOutputCreate,
    MovementResponse,
)
from app.application.services.inventory_movement_service import (
    InsufficientStockError,
    InventoryMovementService,
)
from app.infrastructure.repositories.movement_repository import MovementRepositoryImpl
from app.infrastructure.repositories.product_repository import ProductRepositoryImpl

router = APIRouter()


def get_movement_service(db=Depends(get_db)) -> InventoryMovementService:
    product_repo = ProductRepositoryImpl(db)
    movement_repo = MovementRepositoryImpl(db)
    return InventoryMovementService(product_repo, movement_repo)


def movement_to_response(movement) -> MovementResponse:
    return MovementResponse(
        id_movimiento=movement.id_movimiento,
        id_producto=movement.id_producto,
        tipo=movement.tipo,
        cantidad=movement.cantidad,
        referencia=movement.referencia,
        id_usuario=movement.id_usuario,
        fecha=movement.fecha,
        nota=movement.nota,
    )


@router.post(
    "/movements/entry",
    response_model=MovementResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_warehouse)],
    summary="Register inventory entry (IN)",
)
async def register_entry(
    body: MovementEntryCreate,
    current_user=Depends(require_warehouse),
    service: InventoryMovementService = Depends(get_movement_service),
):
    try:
        movement = await service.register_entry(
            product_id=body.product_id,
            quantity=body.quantity,
            user_id=current_user.id_usuario,
            reference=body.reference,
            note=body.note,
        )
        return movement_to_response(movement)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post(
    "/movements/output",
    response_model=MovementResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_warehouse)],
    summary="Register inventory output (OUT)",
)
async def register_output(
    body: MovementOutputCreate,
    current_user=Depends(require_warehouse),
    service: InventoryMovementService = Depends(get_movement_service),
):
    try:
        movement = await service.register_output(
            product_id=body.product_id,
            quantity=body.quantity,
            user_id=current_user.id_usuario,
            reference=body.reference,
            note=body.note,
        )
        return movement_to_response(movement)
    except InsufficientStockError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post(
    "/movements/adjustment",
    response_model=MovementResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_warehouse)],
    summary="Register stock adjustment",
)
async def register_adjustment(
    body: MovementAdjustmentCreate,
    current_user=Depends(require_warehouse),
    service: InventoryMovementService = Depends(get_movement_service),
):
    try:
        movement = await service.register_adjustment(
            product_id=body.product_id,
            quantity=body.quantity,
            user_id=current_user.id_usuario,
            reference=body.reference,
            note=body.note,
        )
        return movement_to_response(movement)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get(
    "/movements",
    response_model=MovementListResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Get movement history",
)
async def get_movement_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    product_id: int | None = Query(None),
    date_from: datetime | None = Query(None),
    date_to: datetime | None = Query(None),
    service: InventoryMovementService = Depends(get_movement_service),
):
    result = await service.get_movement_history(
        skip=skip,
        limit=limit,
        product_id=product_id,
        date_from=date_from,
        date_to=date_to,
    )
    return MovementListResponse(
        items=[movement_to_response(m) for m in result["items"]],
        total=result["total"],
        skip=result["skip"],
        limit=result["limit"],
    )
