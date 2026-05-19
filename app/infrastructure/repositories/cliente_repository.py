from sqlalchemy import or_, select, func as sa_func
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.cliente import Cliente
from app.domain.ports.cliente_repository import ClienteRepository
from app.domain.value_objects.cliente_estado import ClienteEstado, TipoCliente
from app.infrastructure.repositories.cliente_model import ClienteModel


class ClienteRepositoryImpl(ClienteRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_entity(self, model: ClienteModel) -> Cliente:
        return Cliente(
            id_cliente=model.id_cliente,
            tipo_cliente=TipoCliente(model.tipo_cliente) if model.tipo_cliente else TipoCliente.PERSONA_NATURAL,
            nombre_razon_social=model.nombre_razon_social,
            nit_cc=model.nit_cc,
            nombre_contacto=model.nombre_contacto,
            telefono=model.telefono,
            email=model.email,
            direccion=model.direccion,
            ciudad=model.ciudad,
            observaciones=model.observaciones,
            estado=ClienteEstado(model.estado) if model.estado else ClienteEstado.ACTIVO,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    async def get_by_id(self, id_cliente: int) -> Cliente | None:
        result = await self.session.execute(
            select(ClienteModel).where(ClienteModel.id_cliente == id_cliente, ClienteModel.activo == True)
        )
        instance = result.scalar_one_or_none()
        return self._to_entity(instance) if instance else None

    async def get_by_nit(self, nit_cc: str) -> Cliente | None:
        result = await self.session.execute(
            select(ClienteModel).where(ClienteModel.nit_cc == nit_cc)
        )
        instance = result.scalar_one_or_none()
        return self._to_entity(instance) if instance else None

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        search: str | None = None,
        estado: ClienteEstado | None = None,
        tipo: TipoCliente | None = None,
    ) -> list[Cliente]:
        query = select(ClienteModel).where(ClienteModel.activo == True)

        if search:
            pattern = f"%{search}%"
            query = query.where(
                or_(
                    ClienteModel.nombre_razon_social.ilike(pattern),
                    ClienteModel.nit_cc.ilike(pattern),
                    ClienteModel.nombre_contacto.ilike(pattern),
                    ClienteModel.email.ilike(pattern),
                    ClienteModel.ciudad.ilike(pattern),
                )
            )
        if estado:
            query = query.where(ClienteModel.estado == estado.value)
        if tipo:
            query = query.where(ClienteModel.tipo_cliente == tipo.value)

        query = query.order_by(ClienteModel.nombre_razon_social)
        result = await self.session.execute(query.offset(skip).limit(limit))
        return [self._to_entity(c) for c in result.scalars().all()]

    async def count(
        self,
        search: str | None = None,
        estado: ClienteEstado | None = None,
        tipo: TipoCliente | None = None,
    ) -> int:
        query = select(sa_func.count(ClienteModel.id_cliente)).where(ClienteModel.activo == True)

        if search:
            pattern = f"%{search}%"
            query = query.where(
                or_(
                    ClienteModel.nombre_razon_social.ilike(pattern),
                    ClienteModel.nit_cc.ilike(pattern),
                    ClienteModel.nombre_contacto.ilike(pattern),
                    ClienteModel.email.ilike(pattern),
                    ClienteModel.ciudad.ilike(pattern),
                )
            )
        if estado:
            query = query.where(ClienteModel.estado == estado.value)
        if tipo:
            query = query.where(ClienteModel.tipo_cliente == tipo.value)

        result = await self.session.execute(query)
        return result.scalar()

    async def create(self, cliente: Cliente) -> Cliente:
        model = ClienteModel(
            tipo_cliente=cliente.tipo_cliente.value,
            nombre_razon_social=cliente.nombre_razon_social,
            nit_cc=cliente.nit_cc,
            nombre_contacto=cliente.nombre_contacto,
            telefono=cliente.telefono,
            email=cliente.email,
            direccion=cliente.direccion,
            ciudad=cliente.ciudad,
            observaciones=cliente.observaciones,
            estado=cliente.estado.value,
        )
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return self._to_entity(model)

    async def update(self, cliente: Cliente) -> Cliente:
        result = await self.session.execute(
            select(ClienteModel).where(ClienteModel.id_cliente == cliente.id_cliente)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            raise ValueError("Cliente not found")

        instance.tipo_cliente = cliente.tipo_cliente.value
        instance.nombre_razon_social = cliente.nombre_razon_social
        instance.nit_cc = cliente.nit_cc
        instance.nombre_contacto = cliente.nombre_contacto
        instance.telefono = cliente.telefono
        instance.email = cliente.email
        instance.direccion = cliente.direccion
        instance.ciudad = cliente.ciudad
        instance.observaciones = cliente.observaciones
        instance.estado = cliente.estado.value
        await self.session.flush()
        await self.session.refresh(instance)
        return self._to_entity(instance)

    async def delete(self, id_cliente: int) -> bool:
        result = await self.session.execute(
            select(ClienteModel).where(ClienteModel.id_cliente == id_cliente)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            return False
        instance.activo = False
        await self.session.flush()
        return True
