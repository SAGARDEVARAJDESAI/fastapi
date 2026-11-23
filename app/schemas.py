from pydantic import BaseModel, ConfigDict
from datetime import datetime
from pydantic import BaseModel, EmailStr
from datetime import datetime


class PostCreate(BaseModel):
    title: str
    content: str
    published: bool = True


class PostOut(BaseModel):
    id: int
    title: str
    content: str
    published: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)





class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class UserLogin(BaseModel):
    email: EmailStr
    password: str