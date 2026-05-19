from app.core.exceptions import ConflictError, NotFoundError
from app.domain.entities.admin import Empresa, ConfiguracionSistema
from app.domain.ports.admin_repository import AdminRepository


class AdminService:
    def __init__(self, admin_repo: AdminRepository):
        self.admin_repo = admin_repo

    async def get_empresa(self) -> Empresa | None:
        return await self.admin_repo.get_empresa()

    async def upsert_empresa(
        self,
        nombre: str,
        nit: str,
        direccion: str | None = None,
        telefono: str | None = None,
        email: str | None = None,
        logo_url: str | None = None,
        regimen: str | None = None,
    ) -> Empresa:
        empresa = Empresa(
            nombre=nombre,
            nit=nit,
            direccion=direccion,
            telefono=telefono,
            email=email,
            logo_url=logo_url,
            regimen=regimen,
        )
        return await self.admin_repo.upsert_empresa(empresa)

    async def get_configs(
        self, seccion: str | None = None, skip: int = 0, limit: int = 100
    ):
        items = await self.admin_repo.get_configs(seccion=seccion, skip=skip, limit=limit)
        total = await self.admin_repo.count_configs(seccion=seccion)
        return {"items": items, "total": total, "skip": skip, "limit": limit}

    async def get_config(self, id_config: int) -> ConfiguracionSistema:
        config = await self.admin_repo.get_config_by_id(id_config)
        if not config:
            raise NotFoundError("Configuration not found")
        return config

    async def create_config(
        self,
        seccion: str,
        clave: str,
        valor: str,
        descripcion: str | None = None,
    ) -> ConfiguracionSistema:
        existing = await self.admin_repo.get_config_by_key(seccion, clave)
        if existing:
            raise ConflictError(f"Key '{clave}' already exists in section '{seccion}'")
        config = ConfiguracionSistema(
            seccion=seccion, clave=clave, valor=valor, descripcion=descripcion
        )
        return await self.admin_repo.create_config(config)

    async def update_config(
        self,
        id_config: int,
        seccion: str | None = None,
        clave: str | None = None,
        valor: str | None = None,
        descripcion: str | None = None,
    ) -> ConfiguracionSistema:
        config = await self.admin_repo.get_config_by_id(id_config)
        if not config:
            raise NotFoundError("Configuration not found")
        if seccion is not None:
            config.seccion = seccion
        if clave is not None:
            config.clave = clave
        if valor is not None:
            config.valor = valor
        if descripcion is not None:
            config.descripcion = descripcion
        return await self.admin_repo.update_config(config)

    async def delete_config(self, id_config: int) -> bool:
        config = await self.admin_repo.get_config_by_id(id_config)
        if not config:
            raise NotFoundError("Configuration not found")
        return await self.admin_repo.delete_config(id_config)
