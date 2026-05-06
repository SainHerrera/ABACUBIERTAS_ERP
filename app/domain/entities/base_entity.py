from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class BaseEntity:
    id: int | None = field(default=None)
    created_at: datetime | None = field(default=None)
    updated_at: datetime | None = field(default=None)
