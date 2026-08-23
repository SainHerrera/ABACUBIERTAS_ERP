from fastapi import APIRouter, Depends, HTTPException, Query, status
from io import BytesIO
from fastapi.responses import StreamingResponse

from app.adapters.dependencies import get_db, require_any_authenticated
from app.adapters.schemas.cotizacion import (
    CotizacionCreate,
    CotizacionEstadoUpdate,
    CotizacionListResponse,
    CotizacionResponse,
    CotizacionUpdate,
    cotizacion_to_response,
)
from app.application.services.cotizacion_service import CotizacionService
from app.core.exceptions import ConflictError, NotFoundError
from app.domain.value_objects.estado_cotizacion import EstadoCotizacion
from app.infrastructure.repositories.cotizacion_repository import CotizacionRepositoryImpl
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

router = APIRouter()


def get_cotizacion_service(db=Depends(get_db)) -> CotizacionService:
    repo = CotizacionRepositoryImpl(db)
    return CotizacionService(repo)


@router.post(
    "/quotes",
    response_model=CotizacionResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_any_authenticated)],
    summary="Create a new quotation",
)
async def create_quote(
    body: CotizacionCreate,
    service: CotizacionService = Depends(get_cotizacion_service),
    current_user=Depends(require_any_authenticated),
):
    try:
        cotizacion = await service.create_cotizacion(
            id_cliente=body.id_cliente,
            id_usuario=current_user.id_usuario,
            detalles_data=[d.model_dump() for d in body.detalles],
            fecha_vencimiento=body.fecha_vencimiento,
            descuento=body.descuento,
            observaciones=body.observaciones,
        )
        return cotizacion_to_response(cotizacion)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))


@router.get(
    "/quotes",
    response_model=CotizacionListResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="List quotations with filters",
)
async def list_quotes(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    id_cliente: int | None = Query(None),
    estado: EstadoCotizacion | None = Query(None),
    service: CotizacionService = Depends(get_cotizacion_service),
):
    result = await service.get_cotizaciones(
        skip=skip, limit=limit, id_cliente=id_cliente, estado=estado
    )
    return CotizacionListResponse(
        items=[cotizacion_to_response(c) for c in result["items"]],
        total=result["total"],
        skip=result["skip"],
        limit=result["limit"],
    )


@router.get(
    "/quotes/{quote_id}",
    response_model=CotizacionResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Get quotation by ID",
)
async def get_quote(
    quote_id: int,
    service: CotizacionService = Depends(get_cotizacion_service),
):
    try:
        cotizacion = await service.get_cotizacion(quote_id)
        return cotizacion_to_response(cotizacion)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put(
    "/quotes/{quote_id}",
    response_model=CotizacionResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Update quotation",
)
async def update_quote(
    quote_id: int,
    body: CotizacionUpdate,
    service: CotizacionService = Depends(get_cotizacion_service),
):
    try:
        update_data = body.model_dump(exclude_unset=True)
        detalles = update_data.pop("detalles", None)
        cotizacion = await service.update_cotizacion(
            quote_id, detalles_data=detalles, **update_data
        )
        return cotizacion_to_response(cotizacion)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))


@router.patch(
    "/quotes/{quote_id}/status",
    response_model=CotizacionResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Change quotation status",
)
async def update_quote_status(
    quote_id: int,
    body: CotizacionEstadoUpdate,
    service: CotizacionService = Depends(get_cotizacion_service),
):
    try:
        cotizacion = await service.cambiar_estado(quote_id, body.estado)
        return cotizacion_to_response(cotizacion)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))


@router.get(
    "/clients/{client_id}/quotes",
    response_model=CotizacionListResponse,
    dependencies=[Depends(require_any_authenticated)],
    summary="Get quotations by client",
)
async def get_quotes_by_client(
    client_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    service: CotizacionService = Depends(get_cotizacion_service),
):
    result = await service.get_cotizaciones(
        skip=skip, limit=limit, id_cliente=client_id
    )
    return CotizacionListResponse(
        items=[cotizacion_to_response(c) for c in result["items"]],
        total=result["total"],
        skip=result["skip"],
        limit=result["limit"],
    )


@router.delete(
    "/quotes/{quote_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_any_authenticated)],
    summary="Delete quotation",
)
async def delete_quote(
    quote_id: int,
    service: CotizacionService = Depends(get_cotizacion_service),
):
    try:
        await service.delete_cotizacion(quote_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.get(
    "/quotes/{quote_id}/pdf",
    dependencies=[Depends(require_any_authenticated)],
    summary="Descargar cotización en PDF",
)
async def download_quote_pdf(
    quote_id: int,
    service: CotizacionService = Depends(get_cotizacion_service),
    current_user=Depends(require_any_authenticated),
):
    try:
        cotizacion = await service.get_cotizacion(quote_id)
        # Generar PDF con ReportLab
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        elements = []
        styles = getSampleStyleSheet()
        
        # Título
        elements.append(Paragraph("Cotización #" + str(cotizacion.numero_consecutivo), styles['Heading1']))
        elements.append(Paragraph(""))  # Espacio vacío
        
        # Información del cliente
        elements.append(Paragraph("Fecha de emisión: " + str(cotizacion.fecha_emision), styles['Normal']))
        elements.append(Paragraph("Fecha de vencimiento: " + str(cotizacion.fecha_vencimiento or "N/A"), styles['Normal']))
        elements.append(Paragraph("Cliente ID: " + str(cotizacion.id_cliente), styles['Normal']))
        elements.append(Paragraph(""))  # Espacio vacío
        
        # Tabla de detalles
        data = [["Producto", "Cantidad", "Precio Unit.", "Subtotal"]]
        for detalle in cotizacion.detalles:
            data.append([
                detalle.descripcion,
                str(detalle.cantidad),
                str(detalle.precio_unitario),
                str(detalle.subtotal)
            ])
        
        t = Table(data, colWidths=[200, 80, 100, 100])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        elements.append(t)
        
        # Totales
        elements.append(Paragraph(""))
        elements.append(Paragraph("Subtotal: " + str(cotizacion.subtotal), styles['Normal']))
        elements.append(Paragraph("Descuento: " + str(cotizacion.descuento), styles['Normal']))
        elements.append(Paragraph("Impuestos: " + str(cotizacion.impuestos), styles['Normal']))
        elements.append(Paragraph("Total: " + str(cotizacion.total), styles['Heading2']))
        
        doc.build(elements)
        buffer.seek(0)
        
        return StreamingResponse(
            iter([buffer.getvalue()]),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=cotizacion_{quote_id}.pdf"}
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
