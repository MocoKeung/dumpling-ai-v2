"""
Inventory & Prediction API Router
"""
from uuid import UUID
from datetime import date
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.services.prediction import PredictionService

router = APIRouter(prefix="/api/v1/inventory", tags=["Inventory"])


def get_db():
    pass


@router.get("/prediction/daily")
async def get_daily_prediction(
    restaurant_id: UUID,
    target_date: date = None,
    db: Session = Depends(get_db)
):
    """獲取每日需求預測"""
    service = PredictionService(db)
    prediction = await service.predict_daily_demand(restaurant_id, target_date)
    return prediction


@router.get("/prediction/ingredients")
async def get_ingredient_needs(
    restaurant_id: UUID,
    days: int = 7,
    db: Session = Depends(get_db)
):
    """獲取食材需求預測"""
    service = PredictionService(db)
    needs = await service.predict_ingredient_needs(restaurant_id, days)
    return needs


@router.get("/report")
async def get_inventory_report(
    restaurant_id: UUID,
    db: Session = Depends(get_db)
):
    """獲取庫存報告"""
    service = PredictionService(db)
    report = await service.generate_inventory_report(restaurant_id)
    return report
