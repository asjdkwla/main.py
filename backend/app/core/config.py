from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Bailian
    BAILIAN_API_KEY: str
    BAILIAN_BASE_URL: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"

    # MySQL
    MYSQL_URL: str = "mysql+asyncmy://root:root123@localhost:3306/customer_service"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # ChromaDB
    CHROMA_HOST: str = "localhost"
    CHROMA_PORT: int = 8001

    # JWT
    JWT_SECRET_KEY: str = "change-me"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 480

    # Agent
    AGENT_MAX_ITERATIONS: int = 10
    CLASSIFIER_CONFIDENCE_THRESHOLD: float = 0.6
    RAG_SIMILARITY_THRESHOLD: float = 0.5

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
