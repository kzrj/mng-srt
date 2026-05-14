from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.application.check_service import CheckService
from app.infrastructure.mongo.client import get_db
from app.infrastructure.mongo.merchandiser_repo import MongoMerchandiserRepository
from app.infrastructure.mongo.store_repo import MongoStoreRepository
from app.presentation.deps import get_check_service
from app.presentation.schemas import CheckListItem, CheckOut, MerchandiserOut, ProductResultOut, StoreOut
from app.tasks import process_check

router = APIRouter(prefix="/checks", tags=["checks"])

# Реальные Telegram user id положительные; этот id зарезервирован под загрузки с веб-интерфейса.
WEB_UPLOAD_TELEGRAM_ID = -1_000_000_001


def _store_out(store_id: str | None, db) -> StoreOut | None:
    if not store_id:
        return None
    doc = MongoStoreRepository(db).find_by_id(store_id)
    if not doc:
        return None
    return StoreOut(id=doc.id, name=doc.name, address=doc.address, created_at=doc.created_at)


def _merch_out(merch_id: str | None, db) -> MerchandiserOut | None:
    if not merch_id:
        return None
    doc = MongoMerchandiserRepository(db).find_by_id(merch_id)
    if not doc:
        return None
    return MerchandiserOut(
        id=doc.id,
        telegram_id=doc.telegram_id,
        username=doc.username,
        full_name=doc.full_name,
        display_name=doc.display_name,
    )


@router.post("/upload", status_code=202)
async def upload_photo(
    photo: UploadFile = File(...),
    telegram_id: int | None = Form(None),
    username: str | None = Form(None),
    full_name: str | None = Form(None),
    store_id: str | None = Form(None),
    svc: CheckService = Depends(get_check_service),
):
    content = await photo.read()
    ext = (photo.filename or "photo.jpg").rsplit(".", 1)[-1].lower()

    tg_id = telegram_id if telegram_id is not None else WEB_UPLOAD_TELEGRAM_ID
    if telegram_id is None and not (username or "").strip() and not (full_name or "").strip():
        username = "web"
        full_name = "Приёмка с сайта"

    check = svc.create_check(
        photo_bytes=content,
        file_ext=ext,
        telegram_id=tg_id,
        username=username,
        full_name=full_name,
        store_id=store_id,
    )

    process_check.delay(check.id)

    return {"check_id": check.id, "status": "pending"}


@router.get("/", response_model=list[CheckListItem])
def list_checks(
    skip: int = 0,
    limit: int = 50,
    store_id: str | None = None,
    svc: CheckService = Depends(get_check_service),
):
    db = get_db()
    checks = svc._checks.find_all(store_id=store_id, skip=skip, limit=limit)
    result = []
    for c in checks:
        result.append(
            CheckListItem(
                id=c.id,
                store_id=c.store_id,
                merchandiser_id=c.merchandiser_id,
                photo_path=c.photo_path,
                photo_quality=c.photo_quality.value if c.photo_quality else None,
                status=c.status.value,
                created_at=c.created_at,
                processed_at=c.processed_at,
                product_count=len(c.products),
                store=_store_out(c.store_id, db),
                merchandiser=_merch_out(c.merchandiser_id, db),
            )
        )
    return result


@router.get("/{check_id}", response_model=CheckOut)
def get_check(check_id: str, svc: CheckService = Depends(get_check_service)):
    db = get_db()
    c = svc._checks.find_by_id(check_id)
    if not c:
        raise HTTPException(404, "Check not found")

    return CheckOut(
        id=c.id,
        store_id=c.store_id,
        merchandiser_id=c.merchandiser_id,
        photo_path=c.photo_path,
        photo_quality=c.photo_quality.value if c.photo_quality else None,
        photo_issues=c.photo_issues,
        status=c.status.value,
        error_message=c.error_message,
        created_at=c.created_at,
        processed_at=c.processed_at,
        products=[
            ProductResultOut(
                brand=p.brand,
                product_name=p.product_name,
                category=p.category,
                total_facings=p.total_facings,
                shelf_level=p.shelf_level.value if p.shelf_level else None,
                confidence=p.confidence.value if p.confidence else None,
            )
            for p in c.products
        ],
        store=_store_out(c.store_id, db),
        merchandiser=_merch_out(c.merchandiser_id, db),
    )
