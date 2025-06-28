from dotenv import load_dotenv
import os

# ✅ Force .env to load at runtime
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DB_USER: str
    DB_PASS: str
    DB_NAME:str
    DB_PORT: int = 5432
    DB_HOST: str = "localhost"
    JWT_SECRET: str
    JWT_ALGORITHM: str
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )



    # class Config:
    #     env_file = ".env"
    #     env_file_encoding = "utf-8"



Config = Settings()
