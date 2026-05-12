from datetime import datetime

from pydantic import BaseModel


class StoreOut(BaseModel):
    id: str
    name: str
    address: str | None
    created_at: datetime


class StoreCreate(BaseModel):
    name: str
    address: str | None = None


class MerchandiserOut(BaseModel):
    id: str
    telegram_id: int
    username: str | None
    full_name: str | None
    display_name: str


class ProductResultOut(BaseModel):
    brand: str | None
    product_name: str | None
    category: str | None
    total_facings: int | None
    shelf_level: str | None
    confidence: str | None


class CheckOut(BaseModel):
    id: str
    store_id: str | None
    merchandiser_id: str | None
    photo_path: str
    photo_quality: str | None
    photo_issues: list[str]
    status: str
    error_message: str | None
    created_at: datetime
    processed_at: datetime | None
    products: list[ProductResultOut] = []
    store: StoreOut | None = None
    merchandiser: MerchandiserOut | None = None


class CheckListItem(BaseModel):
    id: str
    store_id: str | None
    merchandiser_id: str | None
    photo_path: str
    photo_quality: str | None
    status: str
    created_at: datetime
    processed_at: datetime | None
    product_count: int = 0
    store: StoreOut | None = None
    merchandiser: MerchandiserOut | None = None
