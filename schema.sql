ier);

-- 订单详情表
CREATE TABLE order_items (
    item_id             BIGSERIAL PRIMARY KEY,
    order_id            UUID NOT NULL REFERENCES orders(order_id),
    
    menu_item_id        UUID REFERENCES menu_items(menu_item_id),
    item_name           VARCHAR(200) NOT NULL,      -- 快照保存
    original_price      DECIMAL(10,2) NOT NULL,
    discounted_price    DECIMAL(10,2),               -- 动态定价后
    quantity            INTEGER NOT NULL DEFAULT 1,
    special_requests    TEXT[],                      -- ['extra spicy', 'no cilantro']
    customization       JSONB,                       -- 定制选项快照
    
    -- 成本核算
    estimated_cost      DECIMAL(10,2),               -- 食材成本（预测）
    actual_cost         DECIMAL(10,2),               -- 实际成本（日结后更新）
    waste_flag          BOOLEAN DEFAULT FALSE,       -- 是否浪费
    
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_order_items_order ON order_items(order_id);

-- 会员等级历史
CREATE TABLE customer_tier_history (
    history_id          BIGSERIAL PRIMARY KEY,
    customer_id         UUID NOT NULL REFERENCES customers(customer_id),
    old_tier            VARCHAR(20) NOT NULL,
    new_tier            VARCHAR(20) NOT NULL,
    reason              TEXT,                        -- 升级原因
    calculation_data    JSONB,                       -- 计算依据
    
    changed_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    changed_by          UUID                         -- SYSTEM 或 staff_id
);

CREATE INDEX idx_tier_history_customer ON customer_tier_history(customer_id);
CREATE INDEX idx_tier_history_changed_at ON customer_tier_history(changed_at);

-- =====================================================
-- 4. SUPPLY CHAIN PREDICTION MODULE
-- =====================================================

-- 食材主表
CREATE TABLE ingredients (
    ingredient_id       UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    restaurant_id       UUID NOT NULL REFERENCES restaurants(restaurant_id),
    
    ingredient_name     VARCHAR(200) NOT NULL,
    category            VARCHAR(50) NOT NULL,        -- meat, vegetable, sauce, packaging
    unit                VARCHAR(20) NOT NULL,        -- kg, pcs, box, bag
    
    -- 库存管理
    current_stock       DECIMAL(10,3) DEFAULT 0,
    min_stock_level     DECIMAL(10,3) NOT NULL,      -- 最低库存
    target_stock_level  DECIMAL(10,3) NOT NULL,      -- 目标库存
    
    -- 成本信息
    unit_cost           DECIMAL(10,4),               -- 每单位成本
    supplier_id         UUID REFERENCES suppliers(supplier_id),
    lead_time_days      INTEGER DEFAULT 1,           -- 采购提前期
    
    -- AI预测配置
    forecast_enabled    BOOLEAN DEFAULT TRUE,
    seasonality_factor  DECIMAL(5,2)[] DEFAULT ARRAY[1.0, 1.0, 1.0, 1.0], -- 四季因子
    
    -- 保质期
    shelf_life_days     INTEGER,
    expiry_warnings     JSONB,                       -- 预警设置
    
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_ingredients_restaurant ON ingredients(restaurant_id);
CREATE INDEX idx_ingredients_category ON ingredients(category);
CREATE INDEX idx_ingredients_low_stock ON ingredients(current_stock, min_stock_level) 
    WHERE current_stock <= min_stock_level;

-- 销量预测表 (每日更新)
CREATE TABLE demand_forecasts (
    forecast_id         BIGSERIAL PRIMARY KEY,
    restaurant_id       UUID NOT NULL REFERENCES restaurants(restaurant_id),
    
    -- 预测对象
    target_type         VARCHAR(50) NOT NULL,        -- menu_item, ingredient, category
    target_id           UUID NOT NULL,
    forecast_date       DATE NOT NULL,               -- 预测日期
    
    -- 预测数据 (每天24小时)
    hourly_forecast     DECIMAL(10,3)[],            -- [00:00, 01:00, ..., 23:00]
    total_forecast      DECIMAL(10,3) NOT NULL,      -- 当日总量
    
    -- 预测置信区间
    lower_bound         DECIMAL(10,3),               -- 10% 分位
    upper_bound         DECIMAL(10,3),               -- 90% 分位
    
    -- 影响因素
    weather_impact      DECIMAL(4,2) DEFAULT 1.0,   -- 天气影响系数
    event_impact        DECIMAL(4,2) DEFAULT 1.0,   -- 节日/活动影响
    trend_factor        DECIMAL(4,2) DEFAULT 1.0,   -- 趋势因子
    
    -- 预测质量
    forecast_model      VARCHAR(50) DEFAULT 'prophet', -- prophet, arima, lstm
    actual_value        DECIMAL(10,3),                -- 实际销量（日结后更新）
    forecast_accuracy   DECIMAL(5,4),                   -- MAPE
    
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    UNIQUE(restaurant_id, target_type, target_id, forecast_date)
);

CREATE INDEX idx_forecasts_restaurant ON demand_forecasts(restaurant_id, forecast_date);
CREATE INDEX idx_forecasts_accuracy ON demand_forecasts(forecast_accuracy) WHERE actual_value IS NOT NULL;

-- 食材浪费记录
CREATE TABLE waste_logs (
    waste_id            BIGSERIAL PRIMARY KEY,
    restaurant_id       UUID NOT NULL REFERENCES restaurants(restaurant_id),
    ingredient_id       UUID NOT NULL REFERENCES ingredients(ingredient_id),
    
    waste_date          DATE NOT NULL,
    waste_quantity      DECIMAL(10,3) NOT NULL,
    waste_cost          DECIMAL(10,2),
    waste_reason        VARCHAR(50) NOT NULL,        -- expired, over_prep, returned, damaged
    
    -- 关联分析
    predicted_demand    DECIMAL(10,3),               -- 当天预测需求量
    actual_demand       DECIMAL(10,3),               -- 当天实际需求
    
    -- 处理
    disposal_method     VARCHAR(50),                 -- composted, donated, trashed
    evidence_photo      TEXT,                        -- 照片URL
    
    logged_by           UUID,
    logged_at           TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_waste_restaurant_date ON waste_logs(restaurant_id, waste_date);
CREATE INDEX idx_waste_ingredient ON waste_logs(ingredient_id);

-- 采购订单建议 (AI生成)
CREATE TABLE purchase_recommendations (
    recommendation_id   UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    restaurant_id       UUID NOT NULL REFERENCES restaurants(restaurant_id),
    
    recommendation_date DATE NOT NULL DEFAULT CURRENT_DATE,
    valid_until         DATE NOT NULL,               -- 建议有效期
    
    -- 推荐列表 (JSONB 存储)
    items               JSONB NOT NULL, {
        "ingredient_id": "uuid",
        "quantity": 10.5,
        "unit": "kg",
        "urgency": "high",           -- high, medium, low
        "reason": "stock_below_min", -- forecast_surge, approaching_expiry
        "predicted_exhaustion": "2026-03-12"
    }),
    
    -- 成本估算
    estimated_cost      DECIMAL(12,2),
    
    -- 执行状态
    status              VARCHAR(20) DEFAULT 'pending', -- pending, acknowledged, rejected, ordered
    acknowledged_by     UUID,
    acknowledged_at     TIMESTAMP WITH TIME ZONE,
    
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_purchase_rec_restaurant ON purchase_recommendations(restaurant_id, recommendation_date);

-- =====================================================
-- 5. GROWTH & MARKETING MODULE
-- =====================================================

-- 营销活动表
CREATE TABLE marketing_campaigns (
    campaign_id         UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    restaurant_id       UUID NOT NULL REFERENCES restaurants(restaurant_id),
    
    campaign_name       VARCHAR(200) NOT NULL,
    campaign_type       VARCHAR(50) NOT NULL,        -- new_customer, lapsed, promotional, loyalty
    
    -- 内容配置
    message_template    TEXT NOT NULL,               -- {{变量}} 占位
    call_to_action      VARCHAR(100),                -- "Reply ORDER to..."
    discount_code       VARCHAR(50),
    
    -- 目标设置
    target_criteria     JSONB NOT NULL, {
        "tier": ["bronze", "silver"],
        "last_order_days_ago": {"min": 30, "max": 60},
        "lifecycle_stage": ["dormant"]
    }),
    
    -- 排