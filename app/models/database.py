"""
餃子店 AI v2.0 - SQLAlchemy Models
"""

import uuid
from decimal import Decimal

from sqlalchemy import (
    Column, String, Text, DateTime, Date, Boolean, Integer, BigInteger,
    Numeric, ForeignKey, ARRAY, Index
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    pass


class Restaurant(Base):
    __tablename__ = "restaurants"
    restaurant_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200), nullable=False)
    timezone = Column(String(50), default="Australia/Sydney")
    address = Column(Text)
    phone = Column(String(50))
    email = Column(String(200))
    opening_hours = Column(JSONB, default=dict)
    privacy_settings = Column(JSONB, default=dict)
    gdpr_enabled = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class Customer(Base):
    __tablename__ = "customers"
    customer_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurants.restaurant_id"), nullable=False)
    phone = Column(String(50), nullable=False)
    phone_hash = Column(String(64), nullable=False)
    name = Column(String(200))
    email = Column(String(200))
    address = Column(Text)
    post_code = Column(String(20))
    tier = Column(String(20), default="bronze")
    loyalty_points = Column(Integer, default=0)
    first_order_at = Column(DateTime(timezone=True))
    last_order_at = Column(DateTime(timezone=True))
    total_orders = Column(Integer, default=0)
    total_spent = Column(Numeric(12, 2), default=Decimal("0"))
    avg_order_value = Column(Numeric(10, 2))
    birthday = Column(Date)
    notes = Column(Text)
    tags = Column(ARRAY(String), default=list)
    consent_recorded = Column(Boolean, default=False)
    consent_at = Column(DateTime(timezone=True))
    is_anonymized = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class CustomerPreference(Base):
    __tablename__ = "customer_preferences"
    preference_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.customer_id"), nullable=False)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurants.restaurant_id"), nullable=False)
    flavor_profile = Column(JSONB, default=dict)
    favorite_items = Column(JSONB, default=list)
    disliked_items = Column(ARRAY(String), default=list)
    dietary_restrictions = Column(ARRAY(String), default=list)
    churn_risk_score = Column(Numeric(4, 3), default=Decimal("0"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class CustomerTierHistory(Base):
    __tablename__ = "customer_tier_history"
    history_id = Column(BigInteger, primary_key=True, autoincrement=True)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.customer_id"), nullable=False)
    old_tier = Column(String(20), nullable=False)
    new_tier = Column(String(20), nullable=False)
    reason = Column(Text)
    changed_at = Column(DateTime(timezone=True), server_default=func.now())


class Order(Base):
    __tablename__ = "orders"
    order_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurants.restaurant_id"), nullable=False)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.customer_id"))
    order_number = Column(String(50), unique=True, nullable=False)
    status = Column(String(20), default="pending")
    payment_status = Column(String(20), default="pending")
    item_count = Column(Integer, default=0)
    subtotal = Column(Numeric(10, 2), default=Decimal("0"))
    discount_amount = Column(Numeric(10, 2), default=Decimal("0"))
    total_amount = Column(Numeric(10, 2), default=Decimal("0"))
    currency = Column(String(3), default="AUD")
    order_type = Column(String(20), default="pickup")
    delivery_address = Column(Text)
    order_placed_at = Column(DateTime(timezone=True), server_default=func.now())
    source_channel = Column(String(20), default="phone")
    handled_by = Column(UUID(as_uuid=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class OrderItem(Base):
    __tablename__ = "order_items"
    item_id = Column(BigInteger, primary_key=True, autoincrement=True)
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.order_id"), nullable=False)
    item_name = Column(String(200), nullable=False)
    original_price = Column(Numeric(10, 2), nullable=False)
    quantity = Column(Integer, default=1)
    special_requests = Column(ARRAY(String), default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Supplier(Base):
    __tablename__ = "suppliers"
    supplier_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurants.restaurant_id"), nullable=False)
    name = Column(String(200), nullable=False)
    contact_person = Column(String(200))
    phone = Column(String(50))
    email = Column(String(200))
    address = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Ingredient(Base):
    __tablename__ = "ingredients"
    ingredient_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurants.restaurant_id"), nullable=False)
    ingredient_name = Column(String(200), nullable=False)
    category = Column(String(50), nullable=False)
    unit = Column(String(20), nullable=False)
    current_stock = Column(Numeric(10, 3), default=Decimal("0"))
    min_stock_level = Column(Numeric(10, 3), nullable=False)
    target_stock_level = Column(Numeric(10, 3), nullable=False)
    unit_cost = Column(Numeric(10, 4))
    shelf_life_days = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class InventoryTransaction(Base):
    __tablename__ = "inventory_transactions"
    transaction_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ingredient_id = Column(UUID(as_uuid=True), ForeignKey("ingredients.ingredient_id"), nullable=False)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurants.restaurant_id"), nullable=False)
    transaction_type = Column(String(50), nullable=False)
    quantity = Column(Numeric(10, 3), nullable=False)
    unit_cost = Column(Numeric(10, 4))
    reference_type = Column(String(50))
    reference_id = Column(String(100))
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class CallRecording(Base):
    __tablename__ = "call_recordings"
    recording_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurants.restaurant_id"), nullable=False)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.customer_id"))
    phone_number = Column(String(50))
    call_direction = Column(String(20), default="inbound")
    call_started_at = Column(DateTime(timezone=True), server_default=func.now())
    call_ended_at = Column(DateTime(timezone=True))
    duration_seconds = Column(Integer)
    recording_url = Column(Text)


class ComplianceLog(Base):
    __tablename__ = "compliance_logs"
    log_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurants.restaurant_id"), nullable=False)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.customer_id"))
    log_type = Column(String(50), nullable=False)
    action = Column(String(100), nullable=False)
    recording_id = Column(UUID(as_uuid=True), ForeignKey("call_recordings.recording_id"))
    consent_given = Column(Boolean)
    details = Column(JSONB, default=dict)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    __table_args__ = (
        Index("idx_compliance_created_at", "created_at"),
        Index("idx_compliance_customer", "customer_id"),
    )


class AuditLog(Base):
    __tablename__ = "audit_logs"
    audit_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurants.restaurant_id"), nullable=False)
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(String(100))
    action = Column(String(50), nullable=False)
    changed_data = Column(JSONB)
    performed_by = Column(UUID(as_uuid=True))
    ip_address = Column(String(45))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    __table_args__ = (
        Index("idx_audit_created_at", "created_at"),
        Index("idx_audit_restaurant", "restaurant_id"),
    )


class MarketingCampaign(Base):
    __tablename__ = "marketing_campaigns"
    campaign_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurants.restaurant_id"), nullable=False)
    campaign_name = Column(String(200), nullable=False)
    campaign_type = Column(String(50), nullable=False)
    message_template = Column(Text, nullable=False)
    target_criteria = Column(JSONB, default=dict)
    schedule_type = Column(String(20), default="immediate")
    scheduled_at = Column(DateTime(timezone=True))
    status = Column(String(20), default="draft")
    recipients_count = Column(Integer)
    sent_count = Column(Integer, default=0)
    open_count = Column(Integer, default=0)
    response_count = Column(Integer, default=0)
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    __table_args__ = (
        Index("idx_campaigns_status", "status"),
        Index("idx_campaigns_restaurant", "restaurant_id"),
    )


class MarketingCampaignRecipient(Base):
    __tablename__ = "marketing_campaign_recipients"
    recipient_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id = Column(UUID(as_uuid=True), ForeignKey("marketing_campaigns.campaign_id"), nullable=False)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.customer_id"), nullable=False)
    status = Column(String(20), default="pending")
    sent_at = Column(DateTime(timezone=True))
    opened_at = Column(DateTime(timezone=True))
    clicked_at = Column(DateTime(timezone=True))
    __table_args__ = (
        Index("idx_recipients_campaign", "campaign_id"),
    )


class DemandForecast(Base):
    __tablename__ = "demand_forecasts"
    forecast_id = Column(BigInteger, primary_key=True, autoincrement=True)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurants.restaurant_id"), nullable=False)
    target_type = Column(String(50), nullable=False)
    target_id = Column(UUID(as_uuid=True), nullable=False)
    forecast_date = Column(Date, nullable=False)
    total_forecast = Column(Numeric(10, 3), nullable=False)
    weather_impact = Column(Numeric(4, 2), default=Decimal("1.0"))
    event_impact = Column(Numeric(4, 2), default=Decimal("1.0"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    __table_args__ = (
        Index("idx_forecasts_date", "forecast_date"),
        Index("idx_forecasts_restaurant", "restaurant_id"),
    )


class WasteLog(Base):
    __tablename__ = "waste_logs"
    waste_id = Column(BigInteger, primary_key=True, autoincrement=True)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurants.restaurant_id"), nullable=False)
    ingredient_id = Column(UUID(as_uuid=True), ForeignKey("ingredients.ingredient_id"), nullable=False)
    waste_date = Column(Date, nullable=False)
    waste_quantity = Column(Numeric(10, 3), nullable=False)
    waste_cost = Column(Numeric(10, 2))
    waste_reason = Column(String(50), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class PurchaseRecommendation(Base):
    __tablename__ = "purchase_recommendations"
    recommendation_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurants.restaurant_id"), nullable=False)
    recommendation_date = Column(Date, default=func.current_date())
    items = Column(JSONB, default=list)
    estimated_cost = Column(Numeric(12, 2))
    status = Column(String(20), default="pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
