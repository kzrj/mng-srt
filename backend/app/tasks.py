from celery import Celery

from app.config import settings

celery_app = Celery(
    "srt",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)
celery_app.conf.task_serializer = "json"
celery_app.conf.result_serializer = "json"
celery_app.conf.accept_content = ["json"]


@celery_app.task(bind=True, max_retries=2, default_retry_delay=30)
def process_check(self, check_id: str):
    from app.application.check_service import CheckService
    from app.infrastructure.mongo.check_repo import MongoCheckRepository
    from app.infrastructure.mongo.client import get_db
    from app.infrastructure.mongo.merchandiser_repo import MongoMerchandiserRepository

    db = get_db()
    svc = CheckService(
        check_repo=MongoCheckRepository(db),
        merchandiser_repo=MongoMerchandiserRepository(db),
    )
    try:
        svc.process_check(check_id)
    except Exception as exc:
        raise self.retry(exc=exc)
