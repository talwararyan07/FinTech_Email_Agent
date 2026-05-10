import os

class Settings:
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    DRY_RUN: bool = os.getenv("DRY_RUN", "True").lower() in ("true", "1", "t")
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    RESEND_API_KEY: str = os.getenv("RESEND_API_KEY", "")

settings = Settings()
