from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def test_db_connection():
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            return True
    except Exception as e:
        raise Exception(f"Database connection failed: {str(e)}")

def drop_tables():
    try:
        from app.models import User, Organization
        with engine.connect() as connection:
            connection.execute(text("DROP TABLE IF EXISTS organizations CASCADE"))
            connection.execute(text("DROP TABLE IF EXISTS users CASCADE"))
            connection.commit()
        return True
    except Exception as e:
        raise Exception(f"Failed to drop tables: {str(e)}")

def create_tables():
    try:
        from app.models import User, Organization, Kingdom, Division, Class, Order, Family, Genus
        # Only create missing tables; do NOT drop existing ones to preserve data
        Base.metadata.create_all(bind=engine)
        return True
    except Exception as e:
        raise Exception(f"Failed to create tables: {str(e)}")

def sync_schema():
    """
    Safely synchronize the existing database schema with model changes without migrations.
    - Adds missing optional columns on existing tables
    - Adjusts defaults where applicable
    This uses IF NOT EXISTS to avoid errors and preserves all data.
    """
    try:
        with engine.connect() as connection:
            # Users table: ensure first_name, last_name columns exist
            connection.execute(text("ALTER TABLE IF EXISTS users ADD COLUMN IF NOT EXISTS first_name VARCHAR"))
            connection.execute(text("ALTER TABLE IF EXISTS users ADD COLUMN IF NOT EXISTS last_name VARCHAR"))

            # Ensure role has a default 'admin' at DB level (matches application default)
            # This assumes enum value 'admin' exists in the underlying type
            connection.execute(text("ALTER TABLE IF EXISTS users ALTER COLUMN role SET DEFAULT 'admin'"))

            connection.commit()
        return True
    except Exception as e:
        raise Exception(f"Failed to sync schema: {str(e)}")
