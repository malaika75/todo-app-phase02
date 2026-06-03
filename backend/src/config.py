# from pydantic_settings import BaseSettings
# from typing import Optional
# import os


# class Settings(BaseSettings):
#     database_url: str = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/todo_db")
#     secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-here")
#     better_auth_secret: str = os.getenv("BETTER_AUTH_SECRET", "supersecretkey")
#     algorithm: str = "HS256"
#     access_token_expire_minutes: int = 30
#     debug: bool = os.getenv("DEBUG", "False").lower() == "true"

#     class Config:
#         env_file = ".env"


# settings = Settings()

from pydantic_settings import BaseSettings
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent  # backend/

class Settings(BaseSettings):
    database_url: str
    secret_key: str
    better_auth_secret: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    debug: bool = False

    class Config:
        env_file = Path(__file__).parent.parent / ".env"  # root ke .env ko explicitly target kar liya
        env_file_encoding = "utf-8"


settings = Settings()
