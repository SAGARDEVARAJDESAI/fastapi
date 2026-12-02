# Purpose: Defines what data your API accepts and what data it returns.

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, Literal


class PostCreate(BaseModel):
    title: str
    content: str
    published: bool = True

class UserOut(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
class PostOut(BaseModel):
    id: int
    title: str
    content: str
    published: bool
    created_at: datetime
    owner_id: int
    owner: UserOut

    model_config = ConfigDict(from_attributes=True)#this model_config is used to tell pydantic that the data is coming from the database and not from the request body. It is used in the routers to return the data from the database.


class PostWithVotes(PostOut):
    votes: int = 0





class UserCreate(BaseModel):
    email: EmailStr
    password: str



class UserLogin(BaseModel):
    email: EmailStr
    password: str



class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    id: Optional[int] = None


class Vote(BaseModel):
    post_id:int
    dir: Literal[0, 1]#Literal is used to specify that the value of dir can only be 0 or 1. It is used to specify whether the user wants to like or dislike the post.
