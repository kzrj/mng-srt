from pymongo.database import Database

from app.domain.interfaces.store_repo import StoreRepository
from app.domain.store import Store


class MongoStoreRepository(StoreRepository):
    def __init__(self, db: Database) -> None:
        self._col = db["stores"]

    def save(self, store: Store) -> None:
        doc = {"_id": store.id, "name": store.name, "address": store.address, "created_at": store.created_at}
        self._col.replace_one({"_id": store.id}, doc, upsert=True)

    def find_by_id(self, store_id: str) -> Store | None:
        doc = self._col.find_one({"_id": store_id})
        return self._from_doc(doc) if doc else None

    def find_all(self) -> list[Store]:
        return [self._from_doc(d) for d in self._col.find().sort("name", 1)]

    def _from_doc(self, doc: dict) -> Store:
        return Store(id=doc["_id"], name=doc["name"], address=doc.get("address"), created_at=doc["created_at"])
