from abc import ABC, abstractmethod

from app.domain.check import Check


class CheckRepository(ABC):
    @abstractmethod
    def save(self, check: Check) -> None: ...

    @abstractmethod
    def find_by_id(self, check_id: str) -> Check | None: ...

    @abstractmethod
    def find_all(
        self,
        store_id: str | None = None,
        skip: int = 0,
        limit: int = 50,
    ) -> list[Check]: ...
