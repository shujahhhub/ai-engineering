
import os


class Settings:
    APP_NAME: str = "AI Prompt Management API"
    APP_VERSION: str = "3.0.0"
    DEBUG: bool = True

    API_KEY: str | None = os.getenv("AI_API_KEY")


settings = Settings()
