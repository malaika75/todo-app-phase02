from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    database_url: str = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/todo_db")
    secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    better_auth_secret: str = os.getenv("BETTER_AUTH_SECRET")
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"

    class Config:
        env_file = ".env"


settings = Settings()