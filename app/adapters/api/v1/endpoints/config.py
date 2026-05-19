from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.adapters.dependencies import get_db, require_admin, require_any_authenticated
from app.adapters.schemas.admin import (
    ConfigCreate,
    ConfigListResponse,
    ConfigResponse,
    ConfigUpdate,
    EmpresaCreate,
    EmpresaResponse,
)
from app.application.services.admin_service import AdminService
from app.core.exceptions import ConflictError, NotFoundError
from app.infrastructure.repositories.admin_repository import AdminRepositoryImpl

router = APIRouter()


def get_admin_service(db=Depends(get_db)) -> AdminService:
    repo = AdminRepositoryImpl(db)
    return AdminService(repo)


@router.get(
    "/config/company",
    response_model=EmpresaResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Get company info",
)
async def get_company(
    service: AdminService = Depends(get_admin_service),
):
    empresa = await service.get_empresa()
    if not empresa:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not configured")
    return EmpresaResponse(
        id_empresa=empresa.id_empresa or 0,
        nombre=empresa.nombre,
        nit=empresa.nit,
        direccion=empresa.direccion,
        telefono=empresa.telefono,
        email=empresa.email,
        logo_url=empresa.logo_url,
        regimen=empresa.regimen,
    )


@router.put(
    "/config/company",
    response_model=EmpresaResponse,
    dependencies=[Depends(require_admin)],
    summary="Create or update company info",
)
async def upsert_company(
    body: EmpresaCreate,
    service: AdminService = Depends(get_admin_service),
):
    empresa = await service.upsert_empresa(
        nombre=body.nombre,
        nit=body.nit,
        direccion=body.direccion,
        telefono=body.telefono,
        email=body.email,
        logo_url=body.logo_url,
        regimen=body.regimen,
    )
    return EmpresaResponse(
        id_empresa=empresa.id_empresa or 0,
        nombre=empresa.nombre,
        nit=empresa.nit,
        direccion=empresa.direccion,
        telefono=empresa.telefono,
        email=empresa.email,
        logo_url=empresa.logo_url,
        regimen=empresa.regimen,
    )


SECCIONES_VALIDAS = {"general", "categoria", "impuesto", "unidad_medida"}


@router.get(
    "/config/settings",
    response_model=ConfigListResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="List system settings",
)
async def list_settings(
    seccion: str | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    service: AdminService = Depends(get_admin_service),
):
    if seccion and seccion not in SECCIONES_VALIDAS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid section. Valid: {', '.join(sorted(SECCIONES_VALIDAS))}",
        )
    result = await service.get_configs(seccion=seccion, skip=skip, limit=limit)
    return ConfigListResponse(
        items=[ConfigResponse.model_validate(c) for c in result["items"]],
        total=result["total"],
        skip=result["skip"],
        limit=result["limit"],
    )


@router.get(
    "/config/settings/{setting_id}",
    response_model=ConfigResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Get setting by ID",
)
async def get_setting(
    setting_id: int,
    service: AdminService = Depends(get_admin_service),
):
    try:
        config = await service.get_config(setting_id)
        return ConfigResponse.model_validate(config)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post(
    "/config/settings",
    response_model=ConfigResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
    summary="Create a system setting",
)
async def create_setting(
    body: ConfigCreate,
    service: AdminService = Depends(get_admin_service),
):
    if body.seccion not in SECCIONES_VALIDAS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid section. Valid: {', '.join(sorted(SECCIONES_VALIDAS))}",
        )
    try:
        config = await service.create_config(
            seccion=body.seccion,
            clave=body.clave,
            valor=body.valor,
            descripcion=body.descripcion,
        )
        return ConfigResponse.model_validate(config)
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.put(
    "/config/settings/{setting_id}",
    response_model=ConfigResponse,
    dependencies=[Depends(require_admin)],
    summary="Update a system setting",
)
async def update_setting(
    setting_id: int,
    body: ConfigUpdate,
    service: AdminService = Depends(get_admin_service),
):
    try:
        update_data = body.model_dump(exclude_unset=True)
        config = await service.update_config(setting_id, **update_data)
        return ConfigResponse.model_validate(config)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.delete(
    "/config/settings/{setting_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
    summary="Delete a system setting",
)
async def delete_setting(
    setting_id: int,
    service: AdminService = Depends(get_admin_service),
):
    try:
        await service.delete_config(setting_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
