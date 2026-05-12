from abc import ABC, abstractmethod

from app.domain.merchandiser import Merchandiser


class MerchandiserRepository(ABC):
    @abstractmethod
    def save(self, merchandiser: Merchandiser) -> None: ...

    @abstractmethod
    def find_by_telegram_id(self, telegram_id: int) -> Merchandiser | None: ...

    @abstractmethod
    def find_by_id(self, merchandiser_id: str) -> Merchandiser | None: ...
