import re

from app.core.exceptions import ConflictError, NotFoundError
from app.domain.entities.proveedor import Proveedor
from app.domain.ports.proveedor_repository import ProveedorRepository
from app.domain.value_objects.proveedor_estado import CategoriaMaterial, ProveedorEstado


class ProveedorService:
    def __init__(self, proveedor_repo: ProveedorRepository):
        self.proveedor_repo = proveedor_repo

    async def create_proveedor(
        self,
        nombre_empresa: str,
        nit: str,
        contacto: str | None = None,
        telefono: str | None = None,
        email: str | None = None,
        direccion: str | None = None,
        ciudad: str | None = None,
        categoria_material: CategoriaMaterial = CategoriaMaterial.GENERAL,
        condiciones_pago: str | None = None,
        observaciones: str | None = None,
    ) -> Proveedor:
        existing = await self.proveedor_repo.get_by_nit(nit)
        if existing:
            raise ConflictError("Proveedor already exists", detail=f"NIT '{nit}' already registered")

        if email and not self._valid_email(email):
            raise ValueError("Invalid email format")

        proveedor = Proveedor(
            nombre_empresa=nombre_empresa,
            nit=nit,
            contacto=contacto,
            telefono=telefono,
            email=email,
            direccion=direccion,
            ciudad=ciudad,
            categoria_material=categoria_material,
            condiciones_pago=condiciones_pago,
            observaciones=observaciones,
        )
        return await self.proveedor_repo.create(proveedor)

    async def get_proveedores(
        self,
        skip: int = 0,
        limit: int = 100,
        search: str | None = None,
        estado: ProveedorEstado | None = None,
        categoria: CategoriaMaterial | None = None,
    ):
        items = await self.proveedor_repo.get_all(
            skip=skip, limit=limit, search=search, estado=estado, categoria=categoria
        )
        total = await self.proveedor_repo.count(search=search, estado=estado, categoria=categoria)
        return {"items": items, "total": total, "skip": skip, "limit": limit}

    async def get_proveedor(self, id_proveedor: int) -> Proveedor:
        proveedor = await self.proveedor_repo.get_by_id(id_proveedor)
        if not proveedor:
            raise NotFoundError("Proveedor not found")
        return proveedor

    async def update_proveedor(
        self,
        id_proveedor: int,
        nombre_empresa: str | None = None,
        nit: str | None = None,
        contacto: str | None = None,
        telefono: str | None = None,
        email: str | None = None,
        direccion: str | None = None,
        ciudad: str | None = None,
        categoria_material: CategoriaMaterial | None = None,
        condiciones_pago: str | None = None,
        observaciones: str | None = None,
        estado: ProveedorEstado | None = None,
    ) -> Proveedor:
        proveedor = await self.proveedor_repo.get_by_id(id_proveedor)
        if not proveedor:
            raise NotFoundError("Proveedor not found")

        if nit is not None and nit != proveedor.nit:
            existing = await self.proveedor_repo.get_by_nit(nit)
            if existing:
                raise ConflictError("NIT already in use")
            proveedor.nit = nit

        if email is not None and email != proveedor.email:
            if email and not self._valid_email(email):
                raise ValueError("Invalid email format")
            proveedor.email = email

        if nombre_empresa is not None:
            proveedor.nombre_empresa = nombre_empresa
        if contacto is not None:
            proveedor.contacto = contacto
        if telefono is not None:
            proveedor.telefono = telefono
        if direccion is not None:
            proveedor.direccion = direccion
        if ciudad is not None:
            proveedor.ciudad = ciudad
        if categoria_material is not None:
            proveedor.categoria_material = categoria_material
        if condiciones_pago is not None:
            proveedor.condiciones_pago = condiciones_pago
        if observaciones is not None:
            proveedor.observaciones = observaciones
        if estado is not None:
            proveedor.estado = estado

        return await self.proveedor_repo.update(proveedor)

    async def delete_proveedor(self, id_proveedor: int) -> bool:
        proveedor = await self.proveedor_repo.get_by_id(id_proveedor)
        if not proveedor:
            raise NotFoundError("Proveedor not found")
        return await self.proveedor_repo.delete(id_proveedor)

    def _valid_email(self, email: str) -> bool:
        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        return bool(re.match(pattern, email))
