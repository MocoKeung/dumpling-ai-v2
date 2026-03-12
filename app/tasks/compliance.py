"""
Compliance Background Tasks
"""
from app.tasks import celery_app


@celery_app.task
def auto_delete_old_recordings():
    """自動刪除過期錄音"""
    # Implementation placeholder
    return {"deleted": 0, "message": "Old recordings cleaned up"}