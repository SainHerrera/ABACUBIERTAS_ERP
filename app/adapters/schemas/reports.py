from pydantic import BaseModel


class InventoryItem(BaseModel):
    id_producto: int
    nombre: str
    descripcion: str | None = None
    unidad_medida: str
    precio_unitario: float
    stock_actual: int
    stock_minimo: int
    status: str
    id_proveedor: int | None = None


class LowStockItem(BaseModel):
    id_producto: int
    nombre: str
    stock_actual: int
    stock_minimo: int
    diferencia: int


class MonthlyAggregation(BaseModel):
    mes: int
    total: float
    cantidad: int


class DashboardMetrics(BaseModel):
    total_ventas_mes: float
    cantidad_ventas_mes: int
    total_compras_mes: float
    cantidad_compras_mes: int
    productos_stock_critico: int
    cotizaciones_pendientes: int
    ordenes_pendientes: int
