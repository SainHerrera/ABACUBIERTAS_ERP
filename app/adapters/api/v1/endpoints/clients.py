from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.adapters.dependencies import get_db, require_admin, require_any_authenticated
from app.adapters.schemas.cliente import (
    ClienteCreate,
    ClienteListResponse,
    ClienteResponse,
    ClienteUpdate,
    cliente_to_response,
)
from app.application.services.cliente_service import ClienteService
from app.application.services.venta_service import VentaService
from app.core.exceptions import ConflictError, NotFoundError
from app.domain.value_objects.cliente_estado import ClienteEstado, TipoCliente
from app.infrastructure.repositories.cotizacion_repository import CotizacionRepositoryImpl
from app.infrastructure.repositories.movement_repository import MovementRepositoryImpl
from app.infrastructure.repositories.venta_repository import VentaRepositoryImpl
from app.infrastructure.repositories.cliente_repository import ClienteRepositoryImpl

router = APIRouter()


def get_cliente_service(db=Depends(get_db)) -> ClienteService:
    cliente_repo = ClienteRepositoryImpl(db)
    return ClienteService(cliente_repo)


@router.post(
    "/clients",
    response_model=ClienteResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_any_authenticated)],
    summary="Create a new client",
)
async def create_client(
    body: ClienteCreate,
    service: ClienteService = Depends(get_cliente_service),
):
    try:
        cliente = await service.create_cliente(
            tipo_cliente=body.tipo_cliente,
            nombre_razon_social=body.nombre_razon_social,
            nit_cc=body.nit_cc,
            nombre_contacto=body.nombre_contacto,
            telefono=body.telefono,
            email=body.email,
            direccion=body.direccion,
            ciudad=body.ciudad,
            observaciones=body.observaciones,
        )
        return cliente_to_response(cliente)
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))


@router.get(
    "/clients",
    response_model=ClienteListResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="List clients with search and filters",
)
async def list_clients(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    search: str | None = Query(None),
    estado: ClienteEstado | None = Query(None),
    tipo: TipoCliente | None = Query(None),
    service: ClienteService = Depends(get_cliente_service),
):
    result = await service.get_clientes(skip=skip, limit=limit, search=search, estado=estado, tipo=tipo)
    return ClienteListResponse(
        items=[cliente_to_response(c) for c in result["items"]],
        total=result["total"],
        skip=result["skip"],
        limit=result["limit"],
    )


@router.get(
    "/clients/{client_id}",
    response_model=ClienteResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Get client by ID",
)
async def get_client(
    client_id: int,
    service: ClienteService = Depends(get_cliente_service),
):
    try:
        cliente = await service.get_cliente(client_id)
        return cliente_to_response(cliente)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put(
    "/clients/{client_id}",
    response_model=ClienteResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Update client",
)
async def update_client(
    client_id: int,
    body: ClienteUpdate,
    service: ClienteService = Depends(get_cliente_service),
):
    try:
        update_data = body.model_dump(exclude_unset=True)
        cliente = await service.update_cliente(client_id, **update_data)
        return cliente_to_response(cliente)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))


@router.delete(
    "/clients/{client_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
    summary="Delete client (soft delete)",
)
async def delete_client(
    client_id: int,
    service: ClienteService = Depends(get_cliente_service),
):
    try:
        await service.delete_cliente(client_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get(
    "/clients/{client_id}/history",
    response_model=dict,
    dependencies=[Depends(require_any_authenticated)],
    summary="Historial de transacciones del cliente",
)
async def get_client_history(
    client_id: int,
    service: ClienteService = Depends(get_cliente_service),
    current_user=Depends(require_any_authenticated),
):
    try:
        # Consultar cotizaciones del cliente
        cotizaciones_result = await service.get_cotizaciones(
            skip=0, limit=50, id_cliente=client_id
        )
        cotizaciones = cotizaciones_result["items"]
        
        # Consultar ventas del cliente
        venta_repo = VentaRepositoryImpl(service.db)
        cotizacion_repo = CotizacionRepositoryImpl(service.db)
        movement_repo = MovementRepositoryImpl(service.db)
        venta_service = VentaService(
            venta_repo=venta_repo,
            product_repo=None,
            movement_repo=movement_repo,
            cotizacion_repo=cotizacion_repo,
        )
        ventas_result = await venta_service.get_ventas(
            skip=0, limit=50, id_cliente=client_id
        )
        ventas = ventas_result["items"]
        
        # Calcular totales
        total_comprado = sum(float(v.total) for v in ventas)
        
        return {
            "client_id": client_id,
            "cotizaciones": [
                {
                    "id_cotizacion": c.id_cotizacion,
                    "numero_consecutivo": c.numero_consecutivo,
                    "estado": c.estado,
                    "fecha_emision": c.fecha_emision,
                    "total": float(c.total) if c.total else 0
                }
                for c in cotizaciones
            ],
            "ventas": [
                {
                    "id_orden_venta": v.id_orden_venta,
                    "numero_orden": v.numero_orden,
                    "estado": v.estado,
                    "fecha_venta": v.fecha_venta,
                    "total": float(v.total) if v.total else 0
                }
                for v in ventas
            ],
            "total_transacciones": len(cotizaciones) + len(ventas),
            "total_comprado": round(total_comprado, 2)
        }
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
