from abc import ABC, abstractmethod

from app.domain.store import Store


class StoreRepository(ABC):
    @abstractmethod
    def save(self, store: Store) -> None: ...

    @abstractmethod
    def find_by_id(self, store_id: str) -> Store | None: ...

    @abstractmethod
    def find_all(self) -> list[Store]: ...
