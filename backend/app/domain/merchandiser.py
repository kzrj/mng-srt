from dataclasses import dataclass
from datetime import datetime


@dataclass
class Merchandiser:
    id: str
    telegram_id: int
    created_at: datetime
    username: str | None = None
    full_name: str | None = None

    @property
    def display_name(self) -> str:
        return self.full_name or self.username or f"tg:{self.telegram_id}"
