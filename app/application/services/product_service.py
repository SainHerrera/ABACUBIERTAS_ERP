from decimal import Decimal

from app.core.exceptions import ConflictError, NotFoundError
from app.domain.entities.product import Product
from app.domain.ports.movement_repository import MovementRepository
from app.domain.ports.product_repository import ProductRepository


class ProductService:
    def __init__(self, product_repo: ProductRepository, movement_repo: MovementRepository):
        self.product_repo = product_repo
        self.movement_repo = movement_repo

    async def create_product(
        self,
        nombre: str,
        descripcion: str | None = None,
        unidad_medida: str = "unidad",
        precio_unitario: float = 0.0,
        stock_inicial: int = 0,
        stock_minimo: int = 0,
        id_proveedor: int | None = None,
    ) -> Product:
        existing = await self.product_repo.get_by_name(nombre)
        if existing:
            raise ConflictError("Product already exists", detail=f"Product '{nombre}' already exists")

        product = Product(
            nombre=nombre,
            descripcion=descripcion,
            unidad_medida=unidad_medida,
            precio_unitario=Decimal(str(precio_unitario)),
            stock_actual=stock_inicial,
            stock_minimo=stock_minimo,
            id_proveedor=id_proveedor,
        )
        return await self.product_repo.create(product)

    async def get_products(self, skip: int = 0, limit: int = 100, search: str | None = None):
        products = await self.product_repo.get_all(skip=skip, limit=limit, search=search)
        total = await self.product_repo.count(search=search)
        return {
            "items": products,
            "total": total,
            "skip": skip,
            "limit": limit,
        }

    async def get_product(self, id_producto: int) -> Product:
        product = await self.product_repo.get_by_id(id_producto)
        if not product or not product.activo:
            raise NotFoundError("Product not found")
        return product

    async def update_product(self, id_producto: int, **kwargs) -> Product:
        product = await self.product_repo.get_by_id(id_producto)
        if not product or not product.activo:
            raise NotFoundError("Product not found")

        if "nombre" in kwargs:
            existing = await self.product_repo.get_by_name(kwargs["nombre"])
            if existing and existing.id_producto != id_producto:
                raise ConflictError("Product name already exists")

        for key, value in kwargs.items():
            if key == "precio_unitario":
                setattr(product, key, Decimal(str(value)))
            elif hasattr(product, key):
                setattr(product, key, value)

        return await self.product_repo.update(product)

    async def delete_product(self, id_producto: int) -> bool:
        product = await self.product_repo.get_by_id(id_producto)
        if not product or not product.activo:
            raise NotFoundError("Product not found")

        has_movements = await self.movement_repo.exists_for_product(id_producto)
        if has_movements:
            return await self.product_repo.soft_delete(id_producto)
        return await self.product_repo.hard_delete(id_producto)

    async def get_low_stock_alerts(self) -> list[Product]:
        return await self.product_repo.get_low_stock()
