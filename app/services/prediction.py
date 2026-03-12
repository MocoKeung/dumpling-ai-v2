# Supply Chain Prediction Service - Continued
# Append helper methods

    async def _get_time_factor(self, day_name: str) -> float:
        """獲取時間因子"""
        if day_name in ["Saturday", "Sunday"]:
            return self.TIME_FACTORS["weekend"]
        elif day_name == "Friday":
            return self.TIME_FACTORS["friday"]
        else:
            return self.TIME_FACTORS["weekday"]
    
    def _get_hourly_distribution(self, day_name: str) -> Dict[int, float]:
        """獲取分時段訂單分佈"""
        weekend_dist = {
            11: 0.15, 12: 0.25, 13: 0.20,  # 午餐高峰
            17: 0.10, 18: 0.15, 19: 0.10, 20: 0.05  # 晚餐
        }
        weekday_dist = {
            11: 0.20, 12: 0.35, 13: 0.20,  # 午餐高峰更高
            17: 0.08, 18: 0.10, 19: 0.05, 20: 0.02
        }
        return weekend_dist if day_name in ["Saturday", "Sunday"] else weekday_dist
    
    async def _get_current_inventory(
        self,
        restaurant_id: UUID
    ) -> Dict[str, float]:
        """獲取當前庫存"""
        result = await self.db.execute(
            select(
                Ingredient.name,
                Ingredient.current_quantity
            ).where(
                Ingredient.restaurant_id == restaurant_id
            )
        )
        return {name: float(qty) for name, qty in result.all()}
    
    async def _calculate_waste_stats(
        self,
        restaurant_id: UUID,
        start_date: date,
        end_date: date
    ) -> Dict[str, Any]:
        """計算浪費率統計"""
        # 獲取浪費記錄
        result = await self.db.execute(
            select(
                func.sum(OrderItem.estimated_cost).label("estimated"),
                func.sum(OrderItem.actual_cost).label("actual"),
                func.sum(func.case([(OrderItem.waste_flag == True, OrderItem.quantity)], else_=0)).label("wasted_qty"),
                func.count(OrderItem.item_id).label("total_items")
            )
            .join(Order, OrderItem.order_id == Order.order_id)
            .where(
                and_(
                    Order.restaurant_id == restaurant_id,
                    func.date(Order.created_at) >= start_date,
                    func.date(Order.created_at) <= end_date
                )
            )
        )
        
        row = result.first()
        if not row or row.total_items == 0:
            return {"waste_rate": 0, "wasted_amount": 0, "estimated": 0, "actual": 0}
        
        estimated = float(row.estimated or 0)
        actual = float(row.actual or 0)
        wasted = float(row.wasted_qty or 0)
        
        waste_rate = ((estimated - actual) / estimated * 100) if estimated > 0 else 0
        
        return {
            "waste_rate": round(waste_rate, 1),
            "wasted_amount": wasted,
            "estimated_cost": estimated,
            "actual_cost": actual,
            "cost_saving_potential": round(estimated * 0.10, 2)  # 假設可節省10%
        }
