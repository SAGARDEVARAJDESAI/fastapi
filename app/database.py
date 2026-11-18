from sqlalchemy import create_engine, URL
from sqlalchemy.orm import sessionmaker, DeclarativeBase



database_url = URL.create(
    drivername="postgresql+psycopg",
    username="postgres",
    password="Sagar@123",
    host="localhost",
    port=5432,
    database="fastapi"
)

engine = create_engine(database_url)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()