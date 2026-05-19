from sqlalchemy import select, func as sa_func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.admin import Empresa, ConfiguracionSistema
from app.domain.ports.admin_repository import AdminRepository
from app.infrastructure.repositories.admin_model import EmpresaModel, ConfiguracionModel


class AdminRepositoryImpl(AdminRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _empresa_to_entity(self, model: EmpresaModel) -> Empresa:
        return Empresa(
            id_empresa=model.id_empresa,
            nombre=model.nombre,
            nit=model.nit,
            direccion=model.direccion,
            telefono=model.telefono,
            email=model.email,
            logo_url=model.logo_url,
            regimen=model.regimen,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    def _config_to_entity(self, model: ConfiguracionModel) -> ConfiguracionSistema:
        return ConfiguracionSistema(
            id_config=model.id_config,
            seccion=model.seccion,
            clave=model.clave,
            valor=model.valor,
            descripcion=model.descripcion,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    async def get_empresa(self) -> Empresa | None:
        result = await self.session.execute(select(EmpresaModel).limit(1))
        instance = result.scalar_one_or_none()
        return self._empresa_to_entity(instance) if instance else None

    async def upsert_empresa(self, empresa: Empresa) -> Empresa:
        result = await self.session.execute(select(EmpresaModel).limit(1))
        instance = result.scalar_one_or_none()
        if instance:
            instance.nombre = empresa.nombre
            instance.nit = empresa.nit
            instance.direccion = empresa.direccion
            instance.telefono = empresa.telefono
            instance.email = empresa.email
            instance.logo_url = empresa.logo_url
            instance.regimen = empresa.regimen
        else:
            instance = EmpresaModel(
                nombre=empresa.nombre,
                nit=empresa.nit,
                direccion=empresa.direccion,
                telefono=empresa.telefono,
                email=empresa.email,
                logo_url=empresa.logo_url,
                regimen=empresa.regimen,
            )
            self.session.add(instance)
        await self.session.flush()
        await self.session.refresh(instance)
        return self._empresa_to_entity(instance)

    async def get_configs(
        self, seccion: str | None = None, skip: int = 0, limit: int = 100
    ) -> list[ConfiguracionSistema]:
        query = select(ConfiguracionModel)
        if seccion:
            query = query.where(ConfiguracionModel.seccion == seccion)
        query = query.order_by(ConfiguracionModel.seccion, ConfiguracionModel.clave)
        result = await self.session.execute(query.offset(skip).limit(limit))
        return [self._config_to_entity(c) for c in result.scalars().all()]

    async def count_configs(self, seccion: str | None = None) -> int:
        query = select(sa_func.count(ConfiguracionModel.id_config))
        if seccion:
            query = query.where(ConfiguracionModel.seccion == seccion)
        result = await self.session.execute(query)
        return result.scalar()

    async def get_config_by_id(self, id_config: int) -> ConfiguracionSistema | None:
        result = await self.session.execute(
            select(ConfiguracionModel).where(ConfiguracionModel.id_config == id_config)
        )
        instance = result.scalar_one_or_none()
        return self._config_to_entity(instance) if instance else None

    async def get_config_by_key(self, seccion: str, clave: str) -> ConfiguracionSistema | None:
        result = await self.session.execute(
            select(ConfiguracionModel).where(
                ConfiguracionModel.seccion == seccion,
                ConfiguracionModel.clave == clave,
            )
        )
        instance = result.scalar_one_or_none()
        return self._config_to_entity(instance) if instance else None

    async def create_config(self, config: ConfiguracionSistema) -> ConfiguracionSistema:
        model = ConfiguracionModel(
            seccion=config.seccion,
            clave=config.clave,
            valor=config.valor,
            descripcion=config.descripcion,
        )
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return self._config_to_entity(model)

    async def update_config(self, config: ConfiguracionSistema) -> ConfiguracionSistema:
        result = await self.session.execute(
            select(ConfiguracionModel).where(ConfiguracionModel.id_config == config.id_config)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            raise ValueError("Config not found")
        instance.seccion = config.seccion
        instance.clave = config.clave
        instance.valor = config.valor
        instance.descripcion = config.descripcion
        await self.session.flush()
        await self.session.refresh(instance)
        return self._config_to_entity(instance)

    async def delete_config(self, id_config: int) -> bool:
        result = await self.session.execute(
            select(ConfiguracionModel).where(ConfiguracionModel.id_config == id_config)
        )
        instance = result.scalar_one_or_none()
        if instance is None:
            return False
        await self.session.delete(instance)
        await self.session.flush()
        return True
