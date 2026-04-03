from pydantic_settings import BaseSettings, SettingsConfigDict
import os

class Settings(BaseSettings):
    GROQ_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    X_API_KEY: str = "sk_track3_987654321"
    DATABASE_PATH: str = "./chroma_db"
    
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
