from pymongo.database import Database

from app.domain.interfaces.merchandiser_repo import MerchandiserRepository
from app.domain.merchandiser import Merchandiser


class MongoMerchandiserRepository(MerchandiserRepository):
    def __init__(self, db: Database) -> None:
        self._col = db["merchandisers"]

    def save(self, merchandiser: Merchandiser) -> None:
        doc = {
            "_id": merchandiser.id,
            "telegram_id": merchandiser.telegram_id,
            "username": merchandiser.username,
            "full_name": merchandiser.full_name,
            "created_at": merchandiser.created_at,
        }
        self._col.replace_one({"_id": merchandiser.id}, doc, upsert=True)

    def find_by_telegram_id(self, telegram_id: int) -> Merchandiser | None:
        doc = self._col.find_one({"telegram_id": telegram_id})
        return self._from_doc(doc) if doc else None

    def find_by_id(self, merchandiser_id: str) -> Merchandiser | None:
        doc = self._col.find_one({"_id": merchandiser_id})
        return self._from_doc(doc) if doc else None

    def _from_doc(self, doc: dict) -> Merchandiser:
        return Merchandiser(
            id=doc["_id"],
            telegram_id=doc["telegram_id"],
            username=doc.get("username"),
            full_name=doc.get("full_name"),
            created_at=doc["created_at"],
        )
