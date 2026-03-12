# Marketing Service - Report Generation
    async def generate_daily_report(
        self,
        restaurant_id: UUID
    ) -> Dict[str, Any]:
        """生成每日營銷報告"""
        today = date.today()
        yesterday = today - timedelta(days=1)
        
        # 新客戶
        new_customers_count = 5  # Placeholder
        
        # 回頭客
        returning_count = 12  # Placeholder
        
        return {
            "date": yesterday.isoformat(),
            "new_customers": new_customers_count,
            "returning_customers": returning_count,
            "active_campaigns": [],
            "pending_reactivations": 0,
            "summary": f"昨日：{new_customers_count}位新客，{returning_count}位回頭客"
        }
