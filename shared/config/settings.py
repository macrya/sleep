"""
Shared configuration settings for all microservices.
This module provides centralized configuration management using Pydantic Settings.
"""

from typing import Optional, List
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Base settings configuration for all services."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="allow"
    )

    # Application Settings
    app_name: str = Field(default="EAPH Cashflow System", description="Application name")
    app_env: str = Field(default="development", description="Environment: development, staging, production")
    debug: bool = Field(default=False, description="Debug mode")
    log_level: str = Field(default="INFO", description="Logging level")
    secret_key: str = Field(..., description="Application secret key")

    # Database Settings
    database_url: str = Field(..., description="PostgreSQL connection string")
    database_pool_size: int = Field(default=20, description="Database connection pool size")
    database_max_overflow: int = Field(default=10, description="Max database connections overflow")
    database_echo: bool = Field(default=False, description="Echo SQL queries")
    database_read_replica_url: Optional[str] = Field(default=None, description="Read replica URL")

    # Redis Settings
    redis_url: str = Field(..., description="Redis connection string")
    redis_max_connections: int = Field(default=50, description="Max Redis connections")
    redis_socket_timeout: int = Field(default=5, description="Redis socket timeout")

    # RabbitMQ Settings
    rabbitmq_url: str = Field(..., description="RabbitMQ connection string")

    # JWT Settings
    jwt_secret_key: str = Field(..., description="JWT secret key")
    jwt_algorithm: str = Field(default="HS256", description="JWT algorithm")
    access_token_expire_minutes: int = Field(default=30, description="Access token expiry")
    refresh_token_expire_days: int = Field(default=7, description="Refresh token expiry")

    # CORS Settings
    cors_origins: List[str] = Field(default=["http://localhost:3000"], description="Allowed CORS origins")
    cors_allow_credentials: bool = Field(default=True, description="Allow credentials in CORS")

    # Service URLs
    transactions_service_url: str = Field(default="http://localhost:8001", description="Transactions service URL")
    analytics_service_url: str = Field(default="http://localhost:8002", description="Analytics service URL")
    reports_service_url: str = Field(default="http://localhost:8003", description="Reports service URL")
    mpesa_service_url: str = Field(default="http://localhost:8004", description="M-Pesa service URL")
    notifications_service_url: str = Field(default="http://localhost:8005", description="Notifications service URL")
    budget_service_url: str = Field(default="http://localhost:8006", description="Budget service URL")

    # Cache Settings
    cache_default_ttl: int = Field(default=300, description="Default cache TTL in seconds")
    cache_dashboard_ttl: int = Field(default=300, description="Dashboard cache TTL")
    cache_reports_ttl: int = Field(default=3600, description="Reports cache TTL")

    # Business Settings
    default_currency: str = Field(default="KES", description="Default currency code")
    default_timezone: str = Field(default="Africa/Nairobi", description="Default timezone")
    default_language: str = Field(default="en", description="Default language")

    # Monitoring
    sentry_dsn: Optional[str] = Field(default=None, description="Sentry DSN for error tracking")
    sentry_environment: str = Field(default="development", description="Sentry environment")
    prometheus_metrics_enabled: bool = Field(default=True, description="Enable Prometheus metrics")

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse CORS origins from comma-separated string or list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    @field_validator("app_env")
    @classmethod
    def validate_environment(cls, v):
        """Validate environment value."""
        allowed_envs = ["development", "staging", "production"]
        if v not in allowed_envs:
            raise ValueError(f"app_env must be one of {allowed_envs}")
        return v

    @property
    def is_production(self) -> bool:
        """Check if running in production."""
        return self.app_env == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development."""
        return self.app_env == "development"


class MPesaSettings(BaseSettings):
    """M-Pesa specific configuration."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )

    # M-Pesa Credentials
    mpesa_environment: str = Field(default="sandbox", description="M-Pesa environment")
    mpesa_consumer_key: str = Field(..., description="M-Pesa consumer key")
    mpesa_consumer_secret: str = Field(..., description="M-Pesa consumer secret")
    mpesa_passkey: str = Field(..., description="M-Pesa passkey for STK Push")
    mpesa_shortcode: str = Field(..., description="M-Pesa business shortcode")
    mpesa_initiator_name: str = Field(..., description="M-Pesa initiator name")
    mpesa_security_credential: str = Field(..., description="M-Pesa security credential")
    mpesa_till_number: Optional[str] = Field(default=None, description="M-Pesa till number")

    # M-Pesa Callback URLs
    base_url: str = Field(..., description="Base URL for callbacks")
    mpesa_stk_callback_url: Optional[str] = None
    mpesa_c2b_validation_url: Optional[str] = None
    mpesa_c2b_confirmation_url: Optional[str] = None
    mpesa_b2c_result_url: Optional[str] = None
    mpesa_b2c_timeout_url: Optional[str] = None
    mpesa_b2b_result_url: Optional[str] = None

    # M-Pesa API Endpoints
    mpesa_token_ttl: int = Field(default=3000, description="M-Pesa token TTL in seconds")
    mpesa_allowed_ips: str = Field(
        default="196.201.214.200,196.201.214.206,196.201.213.114",
        description="Safaricom whitelisted IPs"
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Auto-generate callback URLs if not provided
        if not self.mpesa_stk_callback_url:
            self.mpesa_stk_callback_url = f"{self.base_url}/api/v1/mpesa/stk-push/callback"
        if not self.mpesa_c2b_validation_url:
            self.mpesa_c2b_validation_url = f"{self.base_url}/api/v1/mpesa/c2b/validation"
        if not self.mpesa_c2b_confirmation_url:
            self.mpesa_c2b_confirmation_url = f"{self.base_url}/api/v1/mpesa/c2b/confirmation"
        if not self.mpesa_b2c_result_url:
            self.mpesa_b2c_result_url = f"{self.base_url}/api/v1/mpesa/b2c/callback"
        if not self.mpesa_b2c_timeout_url:
            self.mpesa_b2c_timeout_url = f"{self.base_url}/api/v1/mpesa/b2c/timeout"
        if not self.mpesa_b2b_result_url:
            self.mpesa_b2b_result_url = f"{self.base_url}/api/v1/mpesa/b2b/callback"

    @property
    def is_production(self) -> bool:
        """Check if using production M-Pesa."""
        return self.mpesa_environment == "production"

    @property
    def api_base_url(self) -> str:
        """Get M-Pesa API base URL based on environment."""
        if self.is_production:
            return "https://api.safaricom.co.ke"
        return "https://sandbox.safaricom.co.ke"

    @property
    def auth_url(self) -> str:
        """Get OAuth token URL."""
        return f"{self.api_base_url}/oauth/v1/generate?grant_type=client_credentials"

    @property
    def stk_push_url(self) -> str:
        """Get STK Push URL."""
        return f"{self.api_base_url}/mpesa/stkpush/v1/processrequest"

    @property
    def stk_query_url(self) -> str:
        """Get STK Push query URL."""
        return f"{self.api_base_url}/mpesa/stkpushquery/v1/query"

    @property
    def c2b_register_url(self) -> str:
        """Get C2B register URL."""
        return f"{self.api_base_url}/mpesa/c2b/v1/registerurl"

    @property
    def b2c_url(self) -> str:
        """Get B2C payment URL."""
        return f"{self.api_base_url}/mpesa/b2c/v1/paymentrequest"

    @property
    def b2b_url(self) -> str:
        """Get B2B payment URL."""
        return f"{self.api_base_url}/mpesa/b2b/v1/paymentrequest"

    @property
    def balance_url(self) -> str:
        """Get account balance URL."""
        return f"{self.api_base_url}/mpesa/accountbalance/v1/query"

    @property
    def reversal_url(self) -> str:
        """Get transaction reversal URL."""
        return f"{self.api_base_url}/mpesa/reversal/v1/request"

    def get_allowed_ips(self) -> List[str]:
        """Get list of allowed IPs for M-Pesa callbacks."""
        return [ip.strip() for ip in self.mpesa_allowed_ips.split(",")]


class EmailSettings(BaseSettings):
    """Email configuration settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )

    smtp_host: str = Field(..., description="SMTP server host")
    smtp_port: int = Field(default=587, description="SMTP server port")
    smtp_username: str = Field(..., description="SMTP username")
    smtp_password: str = Field(..., description="SMTP password")
    smtp_from_email: str = Field(..., description="From email address")
    smtp_from_name: str = Field(default="EAPH Cashflow", description="From name")
    smtp_use_tls: bool = Field(default=True, description="Use TLS")
    smtp_use_ssl: bool = Field(default=False, description="Use SSL")


class SMSSettings(BaseSettings):
    """SMS configuration settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )

    sms_provider: str = Field(default="africas_talking", description="SMS provider")
    sms_api_key: str = Field(..., description="SMS API key")
    sms_api_username: str = Field(default="sandbox", description="SMS API username")
    sms_sender_id: str = Field(default="EAPH", description="SMS sender ID")
    sms_enabled: bool = Field(default=True, description="SMS enabled")


# Singleton instances
_settings: Optional[Settings] = None
_mpesa_settings: Optional[MPesaSettings] = None
_email_settings: Optional[EmailSettings] = None
_sms_settings: Optional[SMSSettings] = None


def get_settings() -> Settings:
    """Get application settings singleton."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def get_mpesa_settings() -> MPesaSettings:
    """Get M-Pesa settings singleton."""
    global _mpesa_settings
    if _mpesa_settings is None:
        _mpesa_settings = MPesaSettings()
    return _mpesa_settings


def get_email_settings() -> EmailSettings:
    """Get email settings singleton."""
    global _email_settings
    if _email_settings is None:
        _email_settings = EmailSettings()
    return _email_settings


def get_sms_settings() -> SMSSettings:
    """Get SMS settings singleton."""
    global _sms_settings
    if _sms_settings is None:
        _sms_settings = SMSSettings()
    return _sms_settings
