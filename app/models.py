# Purpose: Defines the tables and columns in your database using SQLAlchemy ORM.

from sqlalchemy import Integer, String, Boolean, DateTime, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from .database import Base


class Post(Base):
    __tablename__ = "posts"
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
    owner_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    owner: Mapped["User"] = relationship("User", back_populates="posts")    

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

    phone_number: Mapped[str] = mapped_column(
        String,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    posts: Mapped[list["Post"]] = relationship(back_populates="owner")



class Votes(Base):
    __tablename__="votes"
    post_id:Mapped[int]=mapped_column(Integer,ForeignKey("public.posts.ID",ondelete="CASCADE"),primary_key=True)
    user_id:Mapped[int]=mapped_column(Integer,ForeignKey("users.id",ondelete="CASCADE"),primary_key=True)
