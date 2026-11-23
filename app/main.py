from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from .database import engine, Base
from . import models, schemas
from .database import get_db
from . import utils
from .routers import users
from .routers import users, posts

app = FastAPI()

Base.metadata.create_all(bind=engine)

app.include_router(users.router, prefix="/users")
app.include_router(posts.router, prefix="/posts")


