from dataclasses import dataclass
from datetime import datetime


@dataclass
class Store:
    id: str
    name: str
    created_at: datetime
    address: str | None = None
