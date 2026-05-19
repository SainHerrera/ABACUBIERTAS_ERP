from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.adapters.dependencies import get_db, require_any_authenticated
from app.adapters.schemas.reports import (
    DashboardMetrics,
    InventoryItem,
    LowStockItem,
    MonthlyAggregation,
)
from app.application.services.reports_service import ReportsService

router = APIRouter()


def get_reports_service(db=Depends(get_db)) -> ReportsService:
    return ReportsService(db)


@router.get(
    "/reports/inventory",
    response_model=list[InventoryItem],
    dependencies=[Depends(require_any_authenticated)],
    summary="Full inventory report",
)
async def inventory_report(
    service: ReportsService = Depends(get_reports_service),
):
    return await service.get_inventory_report()


@router.get(
    "/reports/low-stock",
    response_model=list[LowStockItem],
    dependencies=[Depends(require_any_authenticated)],
    summary="Low stock products report",
)
async def low_stock_report(
    service: ReportsService = Depends(get_reports_service),
):
    return await service.get_low_stock_report()


@router.get(
    "/reports/sales",
    response_model=list[MonthlyAggregation],
    dependencies=[Depends(require_any_authenticated)],
    summary="Monthly sales report",
)
async def sales_report(
    year: int = Query(default=None, ge=2000, le=2100),
    service: ReportsService = Depends(get_reports_service),
):
    from datetime import datetime
    year = year or datetime.utcnow().year
    return await service.get_monthly_sales(year)


@router.get(
    "/reports/purchases",
    response_model=list[MonthlyAggregation],
    dependencies=[Depends(require_any_authenticated)],
    summary="Monthly purchases report",
)
async def purchases_report(
    year: int = Query(default=None, ge=2000, le=2100),
    service: ReportsService = Depends(get_reports_service),
):
    from datetime import datetime
    year = year or datetime.utcnow().year
    return await service.get_monthly_purchases(year)


@router.get(
    "/dashboard",
    response_model=DashboardMetrics,
    dependencies=[Depends(require_any_authenticated)],
    summary="Dashboard metrics",
)
async def dashboard(
    service: ReportsService = Depends(get_reports_service),
):
    return await service.get_dashboard()
