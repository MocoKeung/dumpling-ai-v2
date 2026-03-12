"""
Customers API Router
"""
from uuid import UUID
from typing import List
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.models.database import Customer
from app.services.customer import CustomerService

router = APIRouter(prefix="/api/v1/customers", tags=["Customers"])


def get_db():
    # Database dependency
    pass


@router.get("/phone/{phone}")
async def identify_customer(
    phone: str,
    restaurant_id: UUID,
    db: Session = Depends(get_db)
):
    """通過電話識別客戶"""
    service = CustomerService(db)
    customer = await service.identify_customer_by_phone(
        restaurant_id, phone
    )
    if not customer:
        return {"status": "new_customer", "phone": phone}
    
    # Get full profile with recommendations
    profile = await service.get_customer_profile(customer.customer_id)
    return {
        "status": "known_customer",
        "profile": profile
    }


@router.get("/{customer_id}/recommendations")
async def get_recommendations(
    customer_id: UUID,
    db: Session = Depends(get_db)
):
    """獲取個性化推薦"""
    service = CustomerService(db)
    recommendations = await service.get_personalized_recommendation(customer_id)
    return recommendations


@router.get("/{customer_id}/history")
async def get_order_history(
    customer_id: UUID,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """獲取客戶訂單歷史"""
    service = CustomerService(db)
    orders = await service.get_recent_orders(customer_id, limit)
    return {"orders": orders}
