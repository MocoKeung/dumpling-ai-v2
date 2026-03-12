# 時段推薦 (接續)
        if 11 <= hour <= 14:
            recommendations.append({
                "type": "lunch",
                "message": "午餐特惠套餐：餃子+汽水 $15！",
                "item": "lunch_combo"
            })
        elif 17 <= hour <= 20:
            recommendations.append({
                "type": "dinner",
                "message": "晚餐時間！推薦全家福套餐。",
                "item": "family_combo"
            })
        
        # 基於在線時長的推薦
        if preferences["flavor_preferences"]:
            flavor_pref = preferences["flavor_preferences"]
            if "spicy" in str(flavor_pref).lower():
                recommendations.append({
                    "type": "preference",
                    "message": "新品麻辣餃子，符合您偏好的口味！",
                    "item": "spicy_dumpling_new"
                })
        
        return {
            "customer_id": str(customer_id),
            "recommendations": recommendations,
            "personalization_score": min(0.9, 0.3 + len(preferences["favorite_items"]) * 0.1)
        }
    
    async def get_recent_orders(
        self,
        customer_id: UUID,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """獲取最近訂單"""
        result = await self.db.execute(
            select(Order).where(
                Order.customer_id == customer_id
            ).order_by(Order.created_at.desc()).limit(limit)
        )
        
        orders = []
        for order in result.scalars().all():
            orders.append({
                "order_id": str(order.order_id),
                "total": float(order.total_amount or 0),
                "status": order.status,
                "created_at": order.created_at.isoformat() if order.created_at else None
            })
        
        return orders
    
    async def detect_dormant_customers(
        self,
        restaurant_id: UUID,
        days: int = 30
    ) -> List[Customer]:
        """檢測休眠客戶（N天未下單）"""
        threshold = datetime.now() - timedelta(days=days)
        
        result = await self.db.execute(
            select(Customer).where(
                and_(
                    Customer.restaurant_id == restaurant_id,
                    Customer.last_order_at < threshold,
                    Customer.is_anonymized == False
                )
            )
        )
        
        return list(result.scalars().all())
    
    async def anonymize_customer(
        self,
        customer_id: UUID
    ) -> bool:
        """GDPR 客戶數據匿名化"""
        customer = await self.db.get(Customer, customer_id)
        if not customer:
            return False
        
        # 匿名化
        customer.name = "ANONYMIZED"
        customer.phone = f"ANON_{customer.customer_id.hex[:8]}"
        customer.email = f"anon_{customer.customer_id.hex[:8]}@deleted.com"
        customer.address = None
        customer.notes = None
        customer.tags = []
        customer.is_anonymized = True
        
        await self.db.commit()
        return True
