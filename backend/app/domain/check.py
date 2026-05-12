from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class CheckStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    DONE = "done"
    ERROR = "error"


class PhotoQuality(str, Enum):
    GOOD = "good"
    ACCEPTABLE = "acceptable"
    POOR = "poor"


class ShelfLevel(str, Enum):
    TOP = "top"
    MIDDLE = "middle"
    BOTTOM = "bottom"


class Confidence(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class ProductResult:
    brand: str | None
    product_name: str | None
    category: str | None
    total_facings: int | None
    shelf_level: ShelfLevel | None
    confidence: Confidence | None


@dataclass
class Check:
    id: str
    photo_path: str
    status: CheckStatus
    created_at: datetime
    merchandiser_id: str | None = None
    store_id: str | None = None
    photo_quality: PhotoQuality | None = None
    photo_issues: list[str] = field(default_factory=list)
    recognition_raw: dict | None = None
    products: list[ProductResult] = field(default_factory=list)
    error_message: str | None = None
    processed_at: datetime | None = None

    def mark_processing(self) -> None:
        self.status = CheckStatus.PROCESSING

    def mark_done(self, recognition_result: dict, products: list[ProductResult]) -> None:
        self.status = CheckStatus.DONE
        self.recognition_raw = recognition_result
        raw_quality = recognition_result.get("photo_quality", "acceptable")
        try:
            self.photo_quality = PhotoQuality(raw_quality)
        except ValueError:
            self.photo_quality = PhotoQuality.ACCEPTABLE
        self.photo_issues = recognition_result.get("photo_issues", [])
        self.products = products
        self.processed_at = datetime.utcnow()

    def mark_error(self, message: str) -> None:
        self.status = CheckStatus.ERROR
        self.error_message = message
        self.processed_at = datetime.utcnow()
