from celery import Celery

from nexus.platform.config import get_settings

settings = get_settings()
celery_app = Celery("nrag1", broker=settings.celery_broker_url)
celery_app.conf.update(
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    task_default_retry_delay=2,
    task_track_started=True,
    result_backend=settings.redis_url,
    broker_connection_retry_on_startup=True,
)
