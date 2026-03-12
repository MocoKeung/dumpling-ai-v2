"""
餃子店 AI v2.0 - Legal Compliance Service
功能: GDPR/Privacy Act 合規、錄音管理、數據刪除
"""
from uuid import UUID
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from hashlib import sha256

from sqlalchemy import select, delete, and_
from sqlalchemy.orm import Session

from app.models.database import (
    Customer, ComplianceLog, AuditLog
)


class ComplianceService:
    """法務合規核心服務"""
    
    PRIVACY_POLICY_TEMPLATE = """
# Privacy Policy - 餃子店 (Dumpling House)

## 1. 信息收集
我們收集以下信息：
- 電話號碼（用於訂單聯繫）
- 訂單歷史（用於服務改進）
- 電話錄音（用於質量保證，經您同意）

## 2. 錄音政策
- 所有電話可能會被錄音
- 錄音僅用於訂單處理和質量監控
- 錄音保存48小時後自動刪除
- 您可以要求不提供錄音服務

## 3. 您的權利
- 查看您的個人數據
- 要求更正不準確信息
- 要求刪除您的數據（GDPR權利）
- 退出營銷通訊

## 4. 數據安全
我們使用行業標準加密保護您的數據。

## 聯繫我們
如有問題，請致電：(02) XXXX XXXX
"""
    
    TERMS_OF_SERVICE_TEMPLATE = """
# Terms of Service - 餃子店

## 1. 服務條款
使用本服務即表示您同意：
- 提供準確的聯繫信息
- 遵守預訂和取餐時間
- 及時支付訂單費用

## 2. 訂單政策
- 訂單確認後不可取消（15分鐘內）
- 遲到取餐可能導致訂單取消
- 特殊要求將盡力滿足

## 3. 責任限制
我們對以下情況不承擔責任：
- 因天氣導致的延遲
- 食材過敏反應（已標註）
- 不可抗力因素
"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def record_call_consent(
        self,
        phone: str,
        consent_given: bool,
        call_id: str
    ) -> ComplianceLog:
        """記錄錄音同意"""
        log = ComplianceLog(
            phone_hash=sha256(phone.encode()).hexdigest(),
            action="CALL_RECORDING_CONSENT",
            consent_given=consent_given,
            call_id=call_id,
            metadata={
                "timestamp": datetime.now().isoformat(),
                "method": "IVR_VERBAL"
            }
        )
        self.db.add(log)
        await self.db.commit()
        return log
    
    async def check_call_recording_permission(
        self,
        phone: str
    ) -> bool:
        """檢查該電話號碼是否允許錄音"""
        phone_hash = sha256(phone.encode()).hexdigest()
        
        # 查找最近一次同意記錄
        result = await self.db.execute(
            select(ComplianceLog)
            .where(
                and_(
                    ComplianceLog.phone_hash == phone_hash,
                    ComplianceLog.action == "CALL_RECORDING_CONSENT"
                )
            )
            .order_by(ComplianceLog.created_at.desc())
            .limit(1)
        )
        
        log = result.scalar_one_or_none()
        # 如果6個月內有同意，視為有效
        if log and log.consent_given:
            if log.created_at > datetime.now() - timedelta(days=180):
                return True
        return False
    
    async def auto_delete_old_recordings(
        self,
        days: int = 2
    ) -> int:
        """自動刪除過期錄音（GDPR/Privacy Act要求）"""
        cutoff = datetime.now() - timedelta(days=days)
        
        # 找到需要刪除的記錄
        result = await self.db.execute(
            select(ComplianceLog)
            .where(
                and_(
                    ComplianceLog.action == "CALL_RECORDING_SAVED",
                    ComplianceLog.created_at < cutoff
                )
            )
        )
        
        logs = result.scalars().all()
        deleted_count = 0
        
        for log in logs:
            # 標記為已刪除（軟刪除）
            log.metadata = {**log.metadata, "deleted": True, "deleted_at": datetime.now().isoformat()}
            deleted_count += 1
        
        await self.db.commit()
        
        # 記錄審計
        await self._audit_log(
            action="AUTO_DELETE_RECORDINGS",
            details={"count": deleted_count, "retention_days": days}
        )
        
        return deleted_count
    
    async def export_customer_data(
        self,
        customer_id: UUID
    ) -> Dict[str, Any]:
        """GDPR 數據導出（Right to Data Portability）"""
        customer = await self.db.get(Customer, customer_id)
        if not customer:
            return {"error": "Customer not found"}
        
        # 獲取關聯數據
        orders = await self._get_customer_orders_for_export(customer_id)
        
        export = {
            "export_date": datetime.now().isoformat(),
            "customer": {
                "customer_id": str(customer.customer_id),
                "phone": customer.phone,
                "name": customer.name,
                "email": customer.email,
                "tier": customer.tier,
                "total_orders": customer.total_orders,
                "total_spent": float(customer.total_spent),
                "created_at": customer.created_at.isoformat() if customer.created_at else None
            },
            "orders": orders,
            "metadata": {
                "format": "GDPR_EXPORT_V1",
                "generated_by": "ComplianceService"
            }
        }
        
        # 記錄審計
        await self._audit_log(
            action="DATA_EXPORT",
            customer_id=customer_id,
            details={"format": "GDPR"}
        )
        
        return export
    
    async def delete_customer_data(
        self,
        customer_id: UUID
    ) -> bool:
        """GDPR 客戶數據刪除（Right to be Forgotten）"""
        customer = await self.db.get(Customer, customer_id)
        if not customer:
            return False
        
        # 1. 匿名化客戶主表
        old_data = {
            "name": customer.name,
            "phone": customer.phone,
            "email": customer.email
        }
        
        customer.name = "ANONYMIZED"
        customer.phone = f"ANON_{customer_id.hex[:8]}"
        customer.email = f"anon_{customer_id.hex[:8]}@deleted.local"
        customer.address = None
        customer.notes = "[GDPR_DELETED]"
        customer.is_anonymized = True
        
        # 2. 刪除敏感元數據
        customer.tags = []
        
        await self.db.commit()
        
        # 3. 記錄審計（GDPR要求）
        await self._audit_log(
            action="GDPR_DELETION",
            customer_id=customer_id,
            details={"anonymized": True, "old_phone_hash": sha256(old_data["phone"].encode()).hexdigest()}
        )
        
        return True
    
    def get_privacy_policy(self) -> str:
        """獲取 Privacy Policy 模板"""
        return self.PRIVACY_POLICY_TEMPLATE
    
    def get_terms_of_service(self) -> str:
        """獲取 Terms of Service 模板"""
        return self.TERMS_OF_SERVICE_TEMPLATE
    
    async def generate_compliance_report(
        self,
        restaurant_id: UUID,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, Any]:
        """生成合規報告"""
        # 數據導出統計
        exports = await self.db.execute(
            select(func.count(AuditLog.log_id))
            .where(
                and_(
                    AuditLog.action == "DATA_EXPORT",
                    AuditLog.created_at >= start_date,
                    AuditLog.created_at <= end_date
                )
            )
        )
        export_count = exports.scalar_one()
        
        # 刪除請求統計
        deletions = await self.db.execute(
            select(func.count(AuditLog.log_id))
            .where(
                and_(
                    AuditLog.action == "GDPR_DELETION",
                    AuditLog.created_at >= start_date,
                    AuditLog.created_at <= end_date
                )
            )
        )
        deletion_count = deletions.scalar_one()
        
        # 錄音同意率
        consents = await self.db.execute(
            select(
                func.count().label("total"),
                func.sum(func.case([(ComplianceLog.consent_given == True, 1)], else_=0)).label("given")
            )
            .where(
                and_(
                    ComplianceLog.created_at >=