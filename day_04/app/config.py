from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    GEMINI_API_KEY: str
    GEMINI_MODEL: str = "gemini-2.5-flash"
    CRM_API_URL: str = "http://127.0.0.1:8001"
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "assistant_db"
    DB_USER: str = "assistant_readonly"
    DB_PASSWORD: str = "readonly_pass"

    class Config:
        env_file = ".env"

settings = Settings()
