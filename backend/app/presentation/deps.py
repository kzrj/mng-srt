from app.application.check_service import CheckService
from app.application.store_service import StoreService
from app.infrastructure.mongo.check_repo import MongoCheckRepository
from app.infrastructure.mongo.client import get_db
from app.infrastructure.mongo.merchandiser_repo import MongoMerchandiserRepository
from app.infrastructure.mongo.store_repo import MongoStoreRepository


def get_check_service() -> CheckService:
    db = get_db()
    return CheckService(
        check_repo=MongoCheckRepository(db),
        merchandiser_repo=MongoMerchandiserRepository(db),
    )


def get_store_service() -> StoreService:
    db = get_db()
    return StoreService(store_repo=MongoStoreRepository(db))
