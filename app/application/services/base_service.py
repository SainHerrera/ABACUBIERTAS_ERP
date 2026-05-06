from abc import ABC
from app.domain.ports.repository import BaseRepository


class BaseService(ABC):
    def __init__(self, repository: BaseRepository):
        self.repository = repository
