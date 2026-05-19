from fastapi import APIRouter, Depends, HTTPException, Query, Request, status

from app.adapters.dependencies import get_db, require_admin
from app.adapters.schemas.auditoria import AuditLogListResponse, AuditLogResponse
from app.application.services.auditoria_service import AuditoriaService
from app.core.exceptions import NotFoundError
from app.infrastructure.repositories.auditoria_repository import AuditoriaRepositoryImpl

router = APIRouter()


def get_auditoria_service(db=Depends(get_db)) -> AuditoriaService:
    repo = AuditoriaRepositoryImpl(db)
    return AuditoriaService(repo)


ENTIDADES_VALIDAS = {
    "producto", "cliente", "proveedor", "cotizacion",
    "venta", "compra", "config", "usuario", "empresa",
}

ACCIONES_VALIDAS = {
    "create", "update", "delete", "login", "approve",
    "reject", "cancel", "receive", "convert",
}


@router.get(
    "/audit/logs",
    response_model=AuditLogListResponse,
    dependencies=[Depends(require_admin)],
    summary="List audit logs with filters",
)
async def list_audit_logs(
    entidad: str | None = Query(None),
    accion: str | None = Query(None),
    id_usuario: int | None = Query(None),
    id_entidad: int | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    service: AuditoriaService = Depends(get_auditoria_service),
):
    if entidad and entidad not in ENTIDADES_VALIDAS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid entity. Valid: {', '.join(sorted(ENTIDADES_VALIDAS))}",
        )
    if accion and accion not in ACCIONES_VALIDAS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid action. Valid: {', '.join(sorted(ACCIONES_VALIDAS))}",
        )
    result = await service.get_logs(
        entidad=entidad,
        accion=accion,
        id_usuario=id_usuario,
        id_entidad=id_entidad,
        skip=skip,
        limit=limit,
    )
    return AuditLogListResponse(
        items=[AuditLogResponse.model_validate(log) for log in result["items"]],
        total=result["total"],
        skip=result["skip"],
        limit=result["limit"],
    )


@router.get(
    "/audit/logs/{log_id}",
    response_model=AuditLogResponse,
    dependencies=[Depends(require_admin)],
    summary="Get audit log by ID",
)
async def get_audit_log(
    log_id: int,
    service: AuditoriaService = Depends(get_auditoria_service),
):
    try:
        log = await service.get_log_by_id(log_id)
        return AuditLogResponse.model_validate(log)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get(
    "/audit/logs/entity/{entidad}/{id_entidad}",
    response_model=list[AuditLogResponse],
    dependencies=[Depends(require_admin)],
    summary="Get audit logs for a specific entity",
)
async def get_entity_audit_logs(
    entidad: str,
    id_entidad: int,
    service: AuditoriaService = Depends(get_auditoria_service),
):
    if entidad not in ENTIDADES_VALIDAS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid entity. Valid: {', '.join(sorted(ENTIDADES_VALIDAS))}",
        )
    logs = await service.get_logs_by_entity(entidad, id_entidad)
    return [AuditLogResponse.model_validate(log) for log in logs]
