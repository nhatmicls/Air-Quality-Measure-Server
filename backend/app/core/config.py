"""
Application configuration management.
Loads environment variables and provides configuration settings.
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import PostgresDsn, field_validator


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API Configuration
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Air Quality Monitoring API"
    VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Database Configuration
    DATABASE_URL: str
    DATABASE_USER: str = "aqms_user"
    DATABASE_PASSWORD: str = "dev_password_123"
    DATABASE_HOST: str = "timescaledb"
    DATABASE_PORT: int = 5432
    DATABASE_NAME: str = "air_quality"

    # Auth Database Configuration (for MQTT user management)
    AUTH_DB_HOST: str = "postgres-auth"
    AUTH_DB_PORT: int = 5432
    AUTH_DB_USER: str = "emqx_auth"
    AUTH_DB_PASSWORD: str = "emqx_auth_pass_123"
    AUTH_DB_NAME: str = "emqx_auth"

    # MQTT Configuration
    MQTT_BROKER_HOST: str = "emqx"
    MQTT_BROKER_PORT: int = 1883
    MQTT_USERNAME: str = "admin"  # Admin user can subscribe to sensors/#
    MQTT_PASSWORD: str = "admin123"

    # EMQX API Configuration (for managing users/ACL via REST API)
    EMQX_API_BASE_URL: str = "http://emqx:18083/api/v5"
    EMQX_API_KEY: str = ""  # Create via dashboard: System → API Keys
    EMQX_API_SECRET: str = ""  # API secret from dashboard

    # Redis Configuration
    REDIS_URL: str = "redis://redis:6379/0"
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0

    # CORS Configuration
    CORS_ORIGINS: list[str] = ["*"]

    # JWT Configuration
    JWT_SECRET_KEY: str = "dev-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # WebSocket Configuration
    WS_HEARTBEAT_INTERVAL: int = 30
    WS_MAX_CONNECTIONS: int = 100

    # AQI Configuration
    DEFAULT_AQI_STANDARD: str = "EPA"  # EPA, CAQI, WHO

    # Data Retention
    DATA_RETENTION_DAYS: int = 365

    # Logging Configuration
    LOG_LEVEL: str = "DEBUG"
    LOG_DIR: str = "/app/logs"  # Inside container, mounted to ./database/logs
    LOG_FORMAT: str = "[%(asctime)s] %(levelname)s [%(name)s:%(lineno)d] %(message)s"
    LOG_MAX_BYTES: int = 50 * 1024 * 1024  # 50MB per log file
    LOG_BACKUP_COUNT: int = 7  # Keep 7 backup files (approximately 7 days)

    # Rate Limiting
    REGISTRATION_RATE_LIMIT: int = 2  # Max requests per minute (global)
    REGISTRATION_RATE_WINDOW: int = 60  # 1 minute in seconds

    class Config:
        env_file = ".env.dev"
        case_sensitive = True


# Global settings instance
settings = Settings()
