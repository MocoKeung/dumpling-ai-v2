"""
Marketing API Router
"""
from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.services.marketing import MarketingService

router = APIRouter(prefix="/api/v1/marketing", tags=["Marketing"])


def get_db():
    pass


@router.post("/campaigns/welcome/{customer_id}")
async def trigger_welcome(
    customer_id: UUID,
    db: Session = Depends(get_db)
):
    """觸發新客歡迎活動"""
    service = MarketingService(db)
    campaign = await service.trigger_welcome_campaign(customer_id)
    return {"success": True}


@router.post("/campaigns/reactivate")
async def trigger_reactivation(
    restaurant_id: UUID,
    days: int = 30,
    db: Session = Depends(get_db)
):
    """觸發休眠客戶激活"""
    service = MarketingService(db)
    dormant = await service.detect_dormant_customers(restaurant_id, days)
    
    if dormant:
        campaign = await service.trigger_reactivation_campaign(
            [c.customer_id for c in dormant[:50]]  # 最多50人
        )
        return {
            "targeted": len(dormant),
            "campaign_created": campaign is not None
        }
    
    return {"targeted": 0, "message": "No dormant customers found"}


@router.get("/daily-report")
async def get_daily_marketing_report(
    restaurant_id: UUID,
    db: Session = Depends(get_db)
):
    """獲取每日營銷報告"""
    service = MarketingService(db)
    report = await service.generate_daily_report(restaurant_id)
    return report
