# Purpose: Connects Python to PostgreSQL and manages database sessions.
from sqlalchemy import create_engine, URL
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from .config import settings



database_url = URL.create(
    drivername="postgresql+psycopg",
    username=settings.database_username,
    password=settings.database_password,
    host=settings.database_hostname,
    port=settings.database_port,
    database=settings.database_name
)

engine = create_engine(database_url)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine#the engine is used to connect to the database
)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()      #this get_db function is used to get the database session and close it after the request is completed. It is used in the routers to get the database session.

# - create_engine() — creates the database connection engine.
# - SessionLocal — creates database sessions.
# - Base — the parent class for SQLAlchemy models.
# - get_db() — provides a database session to API endpoints and closes it afterward.