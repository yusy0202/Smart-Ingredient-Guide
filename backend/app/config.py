"""
应用配置管理模块
使用 pydantic-settings 从 .env 文件加载配置
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """全局配置类，从 .env 文件自动加载环境变量"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # ===== 数据库配置 =====
    DATABASE_URL: str = "mysql+pymysql://root:root@localhost:3306/food_guide"

    # ===== Redis 配置 =====
    REDIS_URL: str = "redis://localhost:6379/0"

    # ===== ChromaDB 向量库配置 =====
    CHROMA_HOST: str = "localhost"
    CHROMA_PORT: int = 8001

    # ===== MinIO 对象存储配置 =====
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"

    # ===== 大模型（LLM）配置 =====
    LLM_API_KEY: str = ""
    LLM_API_BASE: str = "https://api.deepseek.com/v1"
    LLM_MODEL: str = "deepseek-chat"

    # ===== Embedding 模型配置 =====
    EMBEDDING_API_BASE: str = "http://localhost:8002/v1"
    EMBEDDING_MODEL: str = "bge-m3"

    # ===== JWT 认证配置 =====
    JWT_SECRET_KEY: str = "change-this-secret-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ===== USDA 食品数据 API =====
    USDA_API_KEY: str = ""


# 全局单例配置对象
settings = Settings()
