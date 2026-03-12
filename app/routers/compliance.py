"""
Compliance API Router
"""
from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.services.compliance import ComplianceService

router = APIRouter(prefix="/api/v1/compliance", tags=["Compliance"])


def get_db():
    pass


@router.get("/privacy-policy")
async def get_privacy_policy():
    """獲取 Privacy Policy"""
    service = ComplianceService(None)
    return {"content": service.get_privacy_policy()}


@router.get("/terms-of-service")
async def get_terms_of_service():
    """獲取 Terms of Service"""
    service = ComplianceService(None)
    return {"content": service.get_terms_of_service()}


@router.post("/record-consent")
async def record_call_consent(
    phone: str,
    consent_given: bool,
    call_id: str,
    db: Session = Depends(get_db)
):
    """記錄錄音同意"""
    service = ComplianceService(db)
    log = await service.record_call_consent(phone, consent_given, call_id)
    return {"success": True, "log_id": log.compliance_id}


@router.get("/customer/{customer_id}/export")
async def export_customer_data(
    customer_id: UUID,
    db: Session = Depends(get_db)
):
    """GDPR 數據導出"""
    service = ComplianceService(db)
    data = await service.export_customer_data(customer_id)
    return data


@router.delete("/customer/{customer_id}")
async def delete_customer_data(
    customer_id: UUID,
    db: Session = Depends(get_db)
):
    """GDPR 數據刪除"""
    service = ComplianceService(db)
    success = await service.delete_customer_data(customer_id)
    return {"success": success, "message": "Customer data anonymized"}
