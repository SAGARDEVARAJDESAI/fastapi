from sqlalchemy import Integer, String, Boolean, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from .database import Base


class Post(Base):
    __tablename__ = "Social Media"
    __table_args__ = {"schema": "public"}

    id: Mapped[int] = mapped_column(
        "ID", Integer, primary_key=True
    )

    title: Mapped[str] = mapped_column("Title", String)
    content: Mapped[str] = mapped_column("Content", String)
    published: Mapped[bool] = mapped_column("Published", Boolean)

    created_at: Mapped[datetime] = mapped_column(
        "Created_at",
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

#user model
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    email: Mapped[str] = mapped_column(
        String,
        unique=True,
        nullable=False
    )

    password: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
