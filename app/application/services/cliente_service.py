import re

from app.core.exceptions import ConflictError, NotFoundError
from app.domain.entities.cliente import Cliente
from app.domain.ports.cliente_repository import ClienteRepository
from app.domain.value_objects.cliente_estado import ClienteEstado, TipoCliente


class ClienteService:
    def __init__(self, cliente_repo: ClienteRepository):
        self.cliente_repo = cliente_repo

    async def create_cliente(
        self,
        tipo_cliente: TipoCliente,
        nombre_razon_social: str,
        nit_cc: str,
        nombre_contacto: str | None = None,
        telefono: str | None = None,
        email: str | None = None,
        direccion: str | None = None,
        ciudad: str | None = None,
        observaciones: str | None = None,
    ) -> Cliente:
        existing = await self.cliente_repo.get_by_nit(nit_cc)
        if existing:
            raise ConflictError("Cliente already exists", detail=f"NIT/CC '{nit_cc}' already registered")

        if email and not self._valid_email(email):
            raise ValueError("Invalid email format")

        cliente = Cliente(
            tipo_cliente=tipo_cliente,
            nombre_razon_social=nombre_razon_social,
            nit_cc=nit_cc,
            nombre_contacto=nombre_contacto,
            telefono=telefono,
            email=email,
            direccion=direccion,
            ciudad=ciudad,
            observaciones=observaciones,
        )
        return await self.cliente_repo.create(cliente)

    async def get_clientes(
        self,
        skip: int = 0,
        limit: int = 100,
        search: str | None = None,
        estado: ClienteEstado | None = None,
        tipo: TipoCliente | None = None,
    ):
        items = await self.cliente_repo.get_all(
            skip=skip, limit=limit, search=search, estado=estado, tipo=tipo
        )
        total = await self.cliente_repo.count(search=search, estado=estado, tipo=tipo)
        return {"items": items, "total": total, "skip": skip, "limit": limit}

    async def get_cliente(self, id_cliente: int) -> Cliente:
        cliente = await self.cliente_repo.get_by_id(id_cliente)
        if not cliente:
            raise NotFoundError("Cliente not found")
        return cliente

    async def update_cliente(
        self,
        id_cliente: int,
        tipo_cliente: TipoCliente | None = None,
        nombre_razon_social: str | None = None,
        nit_cc: str | None = None,
        nombre_contacto: str | None = None,
        telefono: str | None = None,
        email: str | None = None,
        direccion: str | None = None,
        ciudad: str | None = None,
        observaciones: str | None = None,
        estado: ClienteEstado | None = None,
    ) -> Cliente:
        cliente = await self.cliente_repo.get_by_id(id_cliente)
        if not cliente:
            raise NotFoundError("Cliente not found")

        if nit_cc is not None and nit_cc != cliente.nit_cc:
            existing = await self.cliente_repo.get_by_nit(nit_cc)
            if existing:
                raise ConflictError("NIT/CC already in use")
            cliente.nit_cc = nit_cc

        if email is not None and email != cliente.email:
            if email and not self._valid_email(email):
                raise ValueError("Invalid email format")
            cliente.email = email

        if tipo_cliente is not None:
            cliente.tipo_cliente = tipo_cliente
        if nombre_razon_social is not None:
            cliente.nombre_razon_social = nombre_razon_social
        if nombre_contacto is not None:
            cliente.nombre_contacto = nombre_contacto
        if telefono is not None:
            cliente.telefono = telefono
        if direccion is not None:
            cliente.direccion = direccion
        if ciudad is not None:
            cliente.ciudad = ciudad
        if observaciones is not None:
            cliente.observaciones = observaciones
        if estado is not None:
            cliente.estado = estado

        return await self.cliente_repo.update(cliente)

    async def delete_cliente(self, id_cliente: int) -> bool:
        cliente = await self.cliente_repo.get_by_id(id_cliente)
        if not cliente:
            raise NotFoundError("Cliente not found")
        return await self.cliente_repo.delete(id_cliente)

    def _valid_email(self, email: str) -> bool:
        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        return bool(re.match(pattern, email))
