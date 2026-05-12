import os
import uuid
from datetime import datetime

from app.config import settings
from app.domain.check import Check, CheckStatus
from app.domain.interfaces.check_repo import CheckRepository
from app.domain.interfaces.merchandiser_repo import MerchandiserRepository
from app.domain.merchandiser import Merchandiser


class CheckService:
    def __init__(
        self,
        check_repo: CheckRepository,
        merchandiser_repo: MerchandiserRepository,
    ) -> None:
        self._checks = check_repo
        self._merchandisers = merchandiser_repo

    def create_check(
        self,
        photo_bytes: bytes,
        file_ext: str,
        telegram_id: int,
        username: str | None,
        full_name: str | None,
        store_id: str | None,
    ) -> Check:
        # upsert merchandiser
        merch = self._merchandisers.find_by_telegram_id(telegram_id)
        if not merch:
            merch = Merchandiser(
                id=str(uuid.uuid4()),
                telegram_id=telegram_id,
                username=username,
                full_name=full_name,
                created_at=datetime.utcnow(),
            )
            self._merchandisers.save(merch)

        # save photo
        os.makedirs(settings.upload_dir, exist_ok=True)
        filename = f"{uuid.uuid4()}.{file_ext}"
        photo_path = os.path.join(settings.upload_dir, filename)
        with open(photo_path, "wb") as f:
            f.write(photo_bytes)

        check = Check(
            id=str(uuid.uuid4()),
            photo_path=photo_path,
            status=CheckStatus.PENDING,
            created_at=datetime.utcnow(),
            merchandiser_id=merch.id,
            store_id=store_id,
        )
        self._checks.save(check)
        return check

    def process_check(self, check_id: str) -> None:
        from app.infrastructure.vision.claude_service import recognize_shelf

        check = self._checks.find_by_id(check_id)
        if not check:
            raise ValueError(f"Check {check_id} not found")

        check.mark_processing()
        self._checks.save(check)

        try:
            raw, products = recognize_shelf(check.photo_path)
            check.mark_done(raw, products)
        except Exception as exc:
            check.mark_error(str(exc))
        finally:
            self._checks.save(check)
