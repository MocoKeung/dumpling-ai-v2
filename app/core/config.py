"""
餃子店 AI v2.0 - 配置管理
Configuration management using Pydantic Settings
"""

from functools import lru_cache
from typing import Optional, List

from pydantic import Field, PostgresDsn, RedisDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )
    
    # Application
    app_name: str = "餃子店 AI v2.0"
    app_version: str = "2.0.0"
    debug: bool = Field(default=False, alias="DEBUG")
    environment: str = Field(default="development", alias="ENVIRONMENT")
    
    # Database - PostgreSQL
    database_url: PostgresDsn = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/dumpling_db",
        alias="DATABASE_URL"
    )
    database_pool_size: int = Field(default=10, alias="DB_POOL_SIZE")
    database_max_overflow: int = Field(default=20, alias="DB_MAX_OVERFLOW")
    
    # Redis
    redis_url: RedisDsn = Field(
        default="redis://localhost:6379/0",
        alias="REDIS_URL"
    )
    redis_pool_size: int = Field(default=50, alias="REDIS_POOL_SIZE")
    
    # MinIO / S3 Object Storage
    minio_endpoint: str = Field(default="localhost:9000", alias="MINIO_ENDPOINT")
    minio_access_key: str = Field(default="minioadmin", alias="MINIO_ACCESS_KEY")
    minio_secret_key: str = Field(default="minioadmin", alias="MINIO_SECRET_KEY")
    minio_bucket_recordings: str = Field(default="recordings", alias="MINIO_BUCKET_RECORDINGS")
    minio_bucket_exports: str = Field(default="exports", alias="MINIO_BUCKET_EXPORTS")
    minio_secure: bool = Field(default=False, alias="MINIO_SECURE")
    
    # OpenAI
    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4o", alias="OPENAI_MODEL")
    openai_temperature: float = Field(default=0.7, alias="OPENAI_TEMPERATURE")
    
    # Twilio (VoIP)
    twilio_account_sid: Optional[str] = Field(default=None, alias="TWILIO_ACCOUNT_SID")
    twilio_auth_token: Optional[str] = Field(default=None, alias="TWILIO_AUTH_TOKEN")
    twilio_phone_number: Optional[str] = Field(default=None, alias="TWILIO_PHONE_NUMBER")
    
    # Security
    secret_key: str = Field(default="change-this-secret-key-in-production", alias="SECRET_KEY")
    access_token_expire_minutes: int = Field(default=30, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    allowed_hosts: List[str] = Field(default=["*"], alias="ALLOWED_HOSTS")
    
    # Compliance
    recording_retention_hours: int = Field(default=48, alias="RECORDING_RETENTION_HOURS")
    data_export_retention_days: int = Field(default=7, alias="DATA_EXPORT_RETENTION_DAYS")
    privacy_policy_version: str = Field(default="1.0.0", alias="PRIVACY_POLICY_VERSION")
    
    # Marketing Automation
    marketing_enabled: bool = Field(default=True, alias="MARKETING_ENABLED")
    dormant_customer_days: int = Field(default=30, alias="DORMANT_CUSTOMER_DAYS")
    welcome_discount_percent: int = Field(default=10, alias="WELCOME_DISCOUNT_PERCENT")
    
    # Prediction / Forecasting
    forecast_model: str = Field(default="prophet", alias="FORECAST_MODEL")
    forecast_horizon_days: int = Field(default=14, alias="FORECAST_HORIZON_DAYS")
    
    # API Keys for external services
    weather_api_key: Optional[str] = Field(default=None, alias="WEATHER_API_KEY")
    sendgrid_api_key: Optional[str] = Field(default=None, alias="SENDGRID_API_KEY")
    
    @field_validator("allowed_hosts", mode="before")
    @classmethod
    def parse_allowed_hosts(cls, v: str) -> List[str]:
        """Parse comma-separated hosts string into list."""
        if isinstance(v, str):
            return [host.strip() for host in v.split(",")]
        return v
    
    @property
    def async_database_url(self) -> str:
        """Return async-compatible database URL."""
        return str(self.database_url).replace("postgresql://", "postgresql+asyncpg://")


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
