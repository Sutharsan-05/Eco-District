import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from backend.config import settings

logger = logging.getLogger("ecodistrict.database")
logging.basicConfig(level=logging.INFO)

Base = declarative_base()

def init_engine():
    db_url = settings.DATABASE_URL
    try:
        if db_url.startswith("postgresql"):
            logger.info(f"Connecting to PostgreSQL database at {db_url}...")
            engine = create_engine(db_url, pool_pre_ping=True, pool_size=10, max_overflow=20)
            # Test connection
            with engine.connect() as conn:
                logger.info("Successfully connected to PostgreSQL.")
            return engine
        else:
            engine = create_engine(db_url, connect_args={"check_same_thread": False} if "sqlite" in db_url else {})
            return engine
    except Exception as e:
        logger.warning(f"PostgreSQL connection failed ({e}). Falling back to SQLite for local prototype stability: {settings.SQLITE_FALLBACK_URL}")
        engine = create_engine(
            settings.SQLITE_FALLBACK_URL,
            connect_args={"check_same_thread": False}
        )
        return engine

engine = init_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
