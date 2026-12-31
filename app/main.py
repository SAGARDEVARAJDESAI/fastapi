from fastapi import FastAPI
from contextlib import asynccontextmanager

from .database import engine, Base
from . import models
from .routers import auth, users, posts,votes
from fastapi.middleware.cors import CORSMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure a fresh deployment database has the tables needed by the API.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(lifespan=lifespan)
# origins = [
#     "https://myfrontend.com",
#     "http://localhost:3000"
# ]
origins = ["*"]  # Allow all origins for development purposes. Change this in production.
#

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)#used to allow cross-origin requests from the specified origins. This is important for frontend-backend communication in web applications.


app.include_router(users.router, prefix="/users")
app.include_router(posts.router, prefix="/posts")
app.include_router(auth.router)
app.include_router(votes.router)
