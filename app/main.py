from fastapi import FastAPI

from .database import engine, Base
from . import models
from .routers import auth, users, posts,votes

app = FastAPI()

Base.metadata.create_all(bind=engine)#used to create the tables in the database

app.include_router(users.router, prefix="/users")
app.include_router(posts.router, prefix="/posts")
app.include_router(auth.router)
app.include_router(votes.router)