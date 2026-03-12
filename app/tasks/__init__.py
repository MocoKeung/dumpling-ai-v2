"""
Celery Tasks for Dumpling AI
Background jobs and scheduled tasks
"""
from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

# Initialize Celery
celery_app = Celery(
    "dumpling_ai",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Australia/Sydney",
    enable_utc=True,
)

# Scheduled tasks
celery_app.conf.beat_schedule = {
    "auto-delete-recordings": {
        "task": "app.tasks.compliance.auto_delete_old_recordings",
        "schedule": crontab(hour=2, minute=0),  # Daily at 2 AM
    },
    "daily-inventory-report": {
        "task": "app.tasks.inventory.generate_daily_report",
        "schedule": crontab(hour=7, minute=0),  # Daily at 7 AM
    },
    "check-dormant-customers": {
        "task": "app.tasks.marketing.check_and_reactivate",
        "schedule": crontab(hour=9, minute=0, day_of_week="mon"),  # Weekly Monday
    },
}


@celery_app.task
def test_task():
    return "Celery is working!"