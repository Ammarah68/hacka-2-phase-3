from sqlmodel import SQLModel, create_engine, Session
from src.config import settings

# For SQLite fallback if Postgres not available, though spec says Neon PostgreSQL
# We'll use the configured DATABASE_URL
engine = create_engine(settings.DATABASE_URL, echo=False)

def get_session():
    with Session(engine) as session:
        yield session

def init_db():
    SQLModel.metadata.create_all(engine)
