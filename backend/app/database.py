from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# SQLite for development; switch to PostgreSQL by changing only this URL
DATABASE_URL = "sqlite:///./glowup.db"

# check_same_thread=False is required for SQLite when used with FastAPI
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    """Base class for all ORM models."""


def get_db():
    """Provide a database session to an endpoint and always close it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()