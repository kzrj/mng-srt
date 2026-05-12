from datetime import datetime

from pymongo.database import Database

from app.domain.check import Check, CheckStatus, Confidence, PhotoQuality, ProductResult, ShelfLevel
from app.domain.interfaces.check_repo import CheckRepository


class MongoCheckRepository(CheckRepository):
    def __init__(self, db: Database) -> None:
        self._col = db["checks"]

    def save(self, check: Check) -> None:
        doc = self._to_doc(check)
        self._col.replace_one({"_id": check.id}, doc, upsert=True)

    def find_by_id(self, check_id: str) -> Check | None:
        doc = self._col.find_one({"_id": check_id})
        return self._from_doc(doc) if doc else None

    def find_all(self, store_id: str | None = None, skip: int = 0, limit: int = 50) -> list[Check]:
        query: dict = {}
        if store_id:
            query["store_id"] = store_id
        docs = self._col.find(query).sort("created_at", -1).skip(skip).limit(limit)
        return [self._from_doc(d) for d in docs]

    # -- mapping --

    def _to_doc(self, check: Check) -> dict:
        return {
            "_id": check.id,
            "photo_path": check.photo_path,
            "status": check.status.value,
            "merchandiser_id": check.merchandiser_id,
            "store_id": check.store_id,
            "photo_quality": check.photo_quality.value if check.photo_quality else None,
            "photo_issues": check.photo_issues,
            "recognition_raw": check.recognition_raw,
            "products": [self._product_to_doc(p) for p in check.products],
            "error_message": check.error_message,
            "created_at": check.created_at,
            "processed_at": check.processed_at,
        }

    def _product_to_doc(self, p: ProductResult) -> dict:
        return {
            "brand": p.brand,
            "product_name": p.product_name,
            "category": p.category,
            "total_facings": p.total_facings,
            "shelf_level": p.shelf_level.value if p.shelf_level else None,
            "confidence": p.confidence.value if p.confidence else None,
        }

    def _from_doc(self, doc: dict) -> Check:
        return Check(
            id=doc["_id"],
            photo_path=doc["photo_path"],
            status=CheckStatus(doc["status"]),
            created_at=doc["created_at"],
            merchandiser_id=doc.get("merchandiser_id"),
            store_id=doc.get("store_id"),
            photo_quality=PhotoQuality(doc["photo_quality"]) if doc.get("photo_quality") else None,
            photo_issues=doc.get("photo_issues") or [],
            recognition_raw=doc.get("recognition_raw"),
            products=[self._product_from_doc(p) for p in doc.get("products") or []],
            error_message=doc.get("error_message"),
            processed_at=doc.get("processed_at"),
        )

    def _product_from_doc(self, p: dict) -> ProductResult:
        try:
            shelf = ShelfLevel(p.get("shelf_level", "middle"))
        except ValueError:
            shelf = ShelfLevel.MIDDLE
        try:
            conf = Confidence(p.get("confidence", "medium"))
        except ValueError:
            conf = Confidence.MEDIUM
        return ProductResult(
            brand=p.get("brand"),
            product_name=p.get("product_name"),
            category=p.get("category"),
            total_facings=p.get("total_facings"),
            shelf_level=shelf,
            confidence=conf,
        )
