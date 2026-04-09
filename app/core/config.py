# app/core/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # 项目配置
    PROJECT_NAME: str = "Medical AI Agent"
    VERSION: str = "1.0.0"
    
    # 数据库配置（SQLite 文件路径）
    DATABASE_URL: str = "sqlite:///./medical_ai.db"
    
    # JWT 配置（用户登录令牌）
    SECRET_KEY: str = "your-secret-key-change-in-production"  # 🔥 生产环境务必修改！
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 令牌有效期 24 小时
    
    # Ollama 配置
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2:0.5b"
    
    class Config:
        env_file = ".env"  # 支持从 .env 文件读取配置

# 单例实例
settings = Settings()