from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.routers import auth
from .database import engine, Base
from . import models, schemas
from .database import get_db
from . import utils
from .routers import users
from .routers import users, posts
from .routers import auth

app = FastAPI()

Base.metadata.create_all(bind=engine)

app.include_router(users.router, prefix="/users")
app.include_router(posts.router, prefix="/posts")
app.include_router(auth.router, prefix="/auth")


