from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import settings

Base = declarative_base()

engine = create_engine(
    settings.database_url,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


def create_tables():
    """Create all database tables"""
    from app.models import Base as ModelsBase
    Base.metadata.create_all(bind=engine)
    ModelsBase.metadata.create_all(bind=engine)