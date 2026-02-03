import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # Use sqlite implementation for testing/dev if postgres not set
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///todo.db")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "sk-mock-key-for-test")
    API_PREFIX = "/api"

settings = Settings()
