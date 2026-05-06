from decimal import Decimal

from sqlalchemy import func as sa_func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.product import Product
from app.domain.ports.product_repository import ProductRepository
from app.infrastructure.repositories.product_model import ProductModel


class ProductRepositoryImpl(ProductRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_entity(self, model: ProductModel) -> Product:
        return Product(
            id_producto=model.id_producto,
            nombre=model.nombre,
            descripcion=model.descripcion,
            unidad_medida=model.unidad_medida,
            precio_unitario=Decimal(str(model.precio_unitario)),
            stock_actual=model.stock_actual,
            stock_minimo=model.stock_minimo,
            id_proveedor=model.id_proveedor,
            activo=model.activo,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    async def get_by_id(self, id_producto: int) -> Product | None:
        result = await self.session.execute(
            select(ProductModel).where(ProductModel.id_producto == id_producto)
        )
        instance = result.scalar_one_or_none()
        return self._to_entity(instance) if instance else None

    async def get_by_name(self, nombre: str) -> Product | None:
        result = await self.session.execute(
            select(ProductModel).where(
                ProductModel.nombre == nombre,
                ProductModel.activo == True,
            )
        )
        instance = result.scalar_one_or_none()
        return self._to_entity(instance) if instance else None

    async def get_all(self, skip: int = 0, limit: int = 100, search: str | None = None) -> list[Product]:
        query = select(ProductModel).where(ProductModel.activo == True)
        if search:
            query = query.where(ProductModel.nombre.like(f"%{search}%"))
        result = await self.session.execute(query.offset(skip).limit(limit))
        return [self._to_entity(p) for p in result.scalars().all()]

    async def count(self, search: str | None = None) -> int:
        query = select(sa_func.count(ProductModel.id_producto)).where(ProductModel.activo == True)
        if search:
            query = query.where(ProductModel.nombre.like(f"%{search}%"))
        result = await self.session.execute(query)
        return result.scalar()

    async def create(self, product: Product) -> Product:
        model = ProductModel(
            nombre=product.nombre,
            descripcion=product.descripcion,
            unidad_medida=product.unidad_medida,
            precio_unitario=product.precio_unitario,
            stock_actual=product.stock_actual,
            stock_minimo=product.stock_minimo,
            id_proveedor=product.id_proveedor,
            activo=product.activo,
        )
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return self._to_entity(model)

    async def update(self, product: Product) -> Product:
        result = await self.session.execute(
            select(ProductModel).where(ProductModel.id_producto == product.id_producto)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            raise ValueError("Product not found")
        instance.nombre = product.nombre
        instance.descripcion = product.descripcion
        instance.unidad_medida = product.unidad_medida
        instance.precio_unitario = product.precio_unitario
        instance.stock_minimo = product.stock_minimo
        instance.id_proveedor = product.id_proveedor
        await self.session.flush()
        await self.session.refresh(instance)
        return self._to_entity(instance)

    async def soft_delete(self, id_producto: int) -> bool:
        result = await self.session.execute(
            select(ProductModel).where(ProductModel.id_producto == id_producto)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            return False
        instance.activo = False
        await self.session.flush()
        return True

    async def hard_delete(self, id_producto: int) -> bool:
        result = await self.session.execute(
            select(ProductModel).where(ProductModel.id_producto == id_producto)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            return False
        await self.session.delete(instance)
        await self.session.flush()
        return True

    async def get_low_stock(self) -> list[Product]:
        result = await self.session.execute(
            select(ProductModel).where(
                ProductModel.activo == True,
                ProductModel.stock_actual <= ProductModel.stock_minimo,
            )
        )
        return [self._to_entity(p) for p in result.scalars().all()]

    async def update_stock(self, id_producto: int, new_stock: int) -> bool:
        result = await self.session.execute(
            select(ProductModel)
            .where(ProductModel.id_producto == id_producto)
            .with_for_update()
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            return False
        instance.stock_actual = new_stock
        await self.session.flush()
        return True
