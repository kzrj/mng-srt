import uuid
from datetime import datetime

from app.domain.interfaces.store_repo import StoreRepository
from app.domain.store import Store


class StoreService:
    def __init__(self, store_repo: StoreRepository) -> None:
        self._stores = store_repo

    def create_store(self, name: str, address: str | None = None) -> Store:
        store = Store(id=str(uuid.uuid4()), name=name, address=address, created_at=datetime.utcnow())
        self._stores.save(store)
        return store

    def list_stores(self) -> list[Store]:
        return self._stores.find_all()

    def get_store(self, store_id: str) -> Store | None:
        return self._stores.find_by_id(store_id)
