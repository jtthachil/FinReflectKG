"""
Configuration management for FinReflectKG
"""

import os
from typing import Optional, List
from pydantic import BaseSettings, Field
from pathlib import Path


class Settings(BaseSettings):
    """Application settings"""
    
    # Application settings
    app_name: str = "FinReflectKG"
    version: str = "1.0.0"
    debug: bool = Field(default=False, env="DEBUG")
    host: str = Field(default="0.0.0.0", env="HOST")
    port: int = Field(default=8000, env="PORT")
    
    # Database settings
    database_url: str = Field(default="sqlite:///./finreflectkg.db", env="DATABASE_URL")
    neo4j_uri: str = Field(default="bolt://localhost:7687", env="NEO4J_URI")
    neo4j_user: str = Field(default="neo4j", env="NEO4J_USER")
    neo4j_password: str = Field(default="password", env="NEO4J_PASSWORD")
    
    # Redis settings
    redis_url: str = Field(default="redis://localhost:6379", env="REDIS_URL")
    
    # API Keys
    alpha_vantage_api_key: Optional[str] = Field(default=None, env="ALPHA_VANTAGE_API_KEY")
    quandl_api_key: Optional[str] = Field(default=None, env="QUANDL_API_KEY")
    
    # Data sources
    data_sources: List[str] = Field(default=["yfinance", "alpha_vantage"], env="DATA_SOURCES")
    
    # Graph settings
    max_graph_size: int = Field(default=10000, env="MAX_GRAPH_SIZE")
    cache_ttl: int = Field(default=3600, env="CACHE_TTL")
    
    # Security
    secret_key: str = Field(default="your-secret-key-here", env="SECRET_KEY")
    algorithm: str = Field(default="HS256", env="ALGORITHM")
    access_token_expire_minutes: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    
    # Logging
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_file: str = Field(default="logs/finreflectkg.log", env="LOG_FILE")
    
    # File paths
    data_dir: str = Field(default="data", env="DATA_DIR")
    cache_dir: str = Field(default="cache", env="CACHE_DIR")
    models_dir: str = Field(default="models", env="MODELS_DIR")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get application settings"""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def create_directories():
    """Create necessary directories"""
    settings = get_settings()
    
    directories = [
        settings.data_dir,
        settings.cache_dir,
        settings.models_dir,
        "logs",
        "config"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
