from sqlalchemy import or_, select, func as sa_func
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.proveedor import Proveedor
from app.domain.ports.proveedor_repository import ProveedorRepository
from app.domain.value_objects.proveedor_estado import CategoriaMaterial, ProveedorEstado
from app.infrastructure.repositories.proveedor_model import ProveedorModel


class ProveedorRepositoryImpl(ProveedorRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_entity(self, model: ProveedorModel) -> Proveedor:
        return Proveedor(
            id_proveedor=model.id_proveedor,
            nombre_empresa=model.nombre_empresa or "",
            nit=model.nit or "",
            contacto=model.contacto,
            telefono=model.telefono,
            email=model.email,
            direccion=model.direccion,
            ciudad=model.ciudad,
            categoria_material=CategoriaMaterial(model.categoria_material) if model.categoria_material else CategoriaMaterial.GENERAL,
            condiciones_pago=model.condiciones_pago,
            observaciones=model.observaciones,
            estado=ProveedorEstado(model.estado) if model.estado else ProveedorEstado.ACTIVO,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    async def get_by_id(self, id_proveedor: int) -> Proveedor | None:
        result = await self.session.execute(
            select(ProveedorModel).where(ProveedorModel.id_proveedor == id_proveedor, ProveedorModel.activo == True)
        )
        instance = result.scalar_one_or_none()
        return self._to_entity(instance) if instance else None

    async def get_by_nit(self, nit: str) -> Proveedor | None:
        result = await self.session.execute(
            select(ProveedorModel).where(ProveedorModel.nit == nit)
        )
        instance = result.scalar_one_or_none()
        return self._to_entity(instance) if instance else None

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        search: str | None = None,
        estado: ProveedorEstado | None = None,
        categoria: CategoriaMaterial | None = None,
    ) -> list[Proveedor]:
        query = select(ProveedorModel).where(ProveedorModel.activo == True)

        if search:
            pattern = f"%{search}%"
            query = query.where(
                or_(
                    ProveedorModel.nombre_empresa.ilike(pattern),
                    ProveedorModel.nit.ilike(pattern),
                    ProveedorModel.contacto.ilike(pattern),
                    ProveedorModel.email.ilike(pattern),
                    ProveedorModel.ciudad.ilike(pattern),
                )
            )
        if estado:
            query = query.where(ProveedorModel.estado == estado.value)
        if categoria:
            query = query.where(ProveedorModel.categoria_material == categoria.value)

        query = query.order_by(ProveedorModel.nombre_empresa)
        result = await self.session.execute(query.offset(skip).limit(limit))
        return [self._to_entity(p) for p in result.scalars().all()]

    async def count(
        self,
        search: str | None = None,
        estado: ProveedorEstado | None = None,
        categoria: CategoriaMaterial | None = None,
    ) -> int:
        query = select(sa_func.count(ProveedorModel.id_proveedor)).where(ProveedorModel.activo == True)

        if search:
            pattern = f"%{search}%"
            query = query.where(
                or_(
                    ProveedorModel.nombre_empresa.ilike(pattern),
                    ProveedorModel.nit.ilike(pattern),
                    ProveedorModel.contacto.ilike(pattern),
                    ProveedorModel.email.ilike(pattern),
                    ProveedorModel.ciudad.ilike(pattern),
                )
            )
        if estado:
            query = query.where(ProveedorModel.estado == estado.value)
        if categoria:
            query = query.where(ProveedorModel.categoria_material == categoria.value)

        result = await self.session.execute(query)
        return result.scalar()

    async def create(self, proveedor: Proveedor) -> Proveedor:
        model = ProveedorModel(
            nombre_empresa=proveedor.nombre_empresa,
            nit=proveedor.nit,
            contacto=proveedor.contacto,
            telefono=proveedor.telefono,
            email=proveedor.email,
            direccion=proveedor.direccion,
            ciudad=proveedor.ciudad,
            categoria_material=proveedor.categoria_material.value,
            condiciones_pago=proveedor.condiciones_pago,
            observaciones=proveedor.observaciones,
            estado=proveedor.estado.value,
        )
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return self._to_entity(model)

    async def update(self, proveedor: Proveedor) -> Proveedor:
        result = await self.session.execute(
            select(ProveedorModel).where(ProveedorModel.id_proveedor == proveedor.id_proveedor)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            raise ValueError("Proveedor not found")

        instance.nombre_empresa = proveedor.nombre_empresa
        instance.nit = proveedor.nit
        instance.contacto = proveedor.contacto
        instance.telefono = proveedor.telefono
        instance.email = proveedor.email
        instance.direccion = proveedor.direccion
        instance.ciudad = proveedor.ciudad
        instance.categoria_material = proveedor.categoria_material.value
        instance.condiciones_pago = proveedor.condiciones_pago
        instance.observaciones = proveedor.observaciones
        instance.estado = proveedor.estado.value
        await self.session.flush()
        await self.session.refresh(instance)
        return self._to_entity(instance)

    async def delete(self, id_proveedor: int) -> bool:
        result = await self.session.execute(
            select(ProveedorModel).where(ProveedorModel.id_proveedor == id_proveedor)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            return False
        instance.activo = False
        await self.session.flush()
        return True
