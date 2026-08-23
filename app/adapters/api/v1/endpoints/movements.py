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
from app.application.services.product_service import ProductService
from app.infrastructure.repositories.movement_repository import MovementRepositoryImpl
from app.infrastructure.repositories.product_repository import ProductRepositoryImpl
from app.infrastructure.repositories.user_repository import UserRepositoryImpl

router = APIRouter()


def get_movement_service(db=Depends(get_db)) -> InventoryMovementService:
    product_repo = ProductRepositoryImpl(db)
    movement_repo = MovementRepositoryImpl(db)
    return InventoryMovementService(product_repo, movement_repo)


def get_product_service(db=Depends(get_db)) -> ProductService:
    product_repo = ProductRepositoryImpl(db)
    movement_repo = MovementRepositoryImpl(db)
    return ProductService(product_repo, movement_repo)


def get_user_repository(db=Depends(get_db)) -> UserRepositoryImpl:
    return UserRepositoryImpl(db)


def movement_to_response(
    movement,
    product_names: dict[int, str] | None = None,
    user_names: dict[int, str] | None = None,
) -> MovementResponse:
    return MovementResponse(
        id_movimiento=movement.id_movimiento,
        id_producto=movement.id_producto,
        nombre_producto=(
            product_names.get(movement.id_producto)
            if product_names and movement.id_producto is not None
            else None
        ),
        tipo=movement.tipo,
        cantidad=movement.cantidad,
        referencia=movement.referencia,
        id_usuario=movement.id_usuario,
        nombre_usuario=(
            user_names.get(movement.id_usuario)
            if user_names and movement.id_usuario is not None
            else None
        ),
        fecha=movement.fecha,
        nota=movement.nota,
    )


async def _product_names_map(service: ProductService) -> dict[int, str]:
    result = await service.get_products(limit=1000)
    return {p.id_producto: p.nombre for p in result["items"] if p.id_producto}


async def _user_names_map(user_repo: UserRepositoryImpl) -> dict[int, str]:
    users = await user_repo.get_all(limit=1000)
    return {u.id_usuario: u.nombre for u in users if u.id_usuario}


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
    product_service: ProductService = Depends(get_product_service),
    user_repo: UserRepositoryImpl = Depends(get_user_repository),
):
    try:
        movement = await service.register_entry(
            product_id=body.product_id,
            quantity=body.quantity,
            user_id=current_user.id_usuario,
            reference=body.reference,
            note=body.note,
        )
        product_names = await _product_names_map(product_service)
        user_names = await _user_names_map(user_repo)
        return movement_to_response(movement, product_names, user_names)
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
    product_service: ProductService = Depends(get_product_service),
    user_repo: UserRepositoryImpl = Depends(get_user_repository),
):
    try:
        movement = await service.register_output(
            product_id=body.product_id,
            quantity=body.quantity,
            user_id=current_user.id_usuario,
            reference=body.reference,
            note=body.note,
        )
        product_names = await _product_names_map(product_service)
        user_names = await _user_names_map(user_repo)
        return movement_to_response(movement, product_names, user_names)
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
    product_service: ProductService = Depends(get_product_service),
    user_repo: UserRepositoryImpl = Depends(get_user_repository),
):
    try:
        movement = await service.register_adjustment(
            product_id=body.product_id,
            quantity=body.quantity,
            user_id=current_user.id_usuario,
            reference=body.reference,
            note=body.note,
        )
        product_names = await _product_names_map(product_service)
        user_names = await _user_names_map(user_repo)
        return movement_to_response(movement, product_names, user_names)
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
    product_service: ProductService = Depends(get_product_service),
    user_repo: UserRepositoryImpl = Depends(get_user_repository),
):
    result = await service.get_movement_history(
        skip=skip,
        limit=limit,
        product_id=product_id,
        date_from=date_from,
        date_to=date_to,
    )
    product_names = await _product_names_map(product_service)
    user_names = await _user_names_map(user_repo)
    return MovementListResponse(
        items=[movement_to_response(m, product_names, user_names) for m in result["items"]],
        total=result["total"],
        skip=result["skip"],
        limit=result["limit"],
    )
