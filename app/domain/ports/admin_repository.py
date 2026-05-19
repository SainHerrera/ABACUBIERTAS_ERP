from abc import ABC, abstractmethod

from app.domain.entities.admin import Empresa, ConfiguracionSistema


class AdminRepository(ABC):
    @abstractmethod
    async def get_empresa(self) -> Empresa | None:
        pass

    @abstractmethod
    async def upsert_empresa(self, empresa: Empresa) -> Empresa:
        pass

    @abstractmethod
    async def get_configs(
        self, seccion: str | None = None, skip: int = 0, limit: int = 100
    ) -> list[ConfiguracionSistema]:
        pass

    @abstractmethod
    async def count_configs(self, seccion: str | None = None) -> int:
        pass

    @abstractmethod
    async def get_config_by_id(self, id_config: int) -> ConfiguracionSistema | None:
        pass

    @abstractmethod
    async def get_config_by_key(self, seccion: str, clave: str) -> ConfiguracionSistema | None:
        pass

    @abstractmethod
    async def create_config(self, config: ConfiguracionSistema) -> ConfiguracionSistema:
        pass

    @abstractmethod
    async def update_config(self, config: ConfiguracionSistema) -> ConfiguracionSistema:
        pass

    @abstractmethod
    async def delete_config(self, id_config: int) -> bool:
        pass
