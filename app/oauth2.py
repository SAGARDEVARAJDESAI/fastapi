# oauth2.py — JWT authentication and token verification

# Purpose: Handles JWT token creation, verification and identifying the logged-in user.

# It contains:
# - SECRET_KEY — key used to sign and verify tokens.
# - ALGORITHM — signing algorithm, such as HS256.
# - ACCESS_TOKEN_EXPIRE_MINUTES — token expiry time.
# - create_access_token() — creates a JWT.
# - verify_access_token() — checks whether a JWT is valid.
# - get_current_user() — finds the user associated with the token.
# - oauth2_scheme — extracts the Bearer token from the request.
# Think of oauth2.py as the security guard of your application.

from jose import JWTError, jwt
from datetime import datetime, timedelta
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from . import models, schemas
from .database import get_db
from .config import settings
#secretkey
#algorithm
#expireesiontime

SECRET_KEY  =settings.secret_key
ALGORITHM = settings.algorithm
access_token_expire_minutes= settings.access_token_expire_minutes
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

def create_access_token(data:dict):
    to_encode=data.copy()

    expire=datetime.utcnow() + timedelta(minutes=access_token_expire_minutes)#timedelta is used to add time to the current time
    to_encode.update({"exp":expire})

    encoded_jwt=jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)
    return encoded_jwt

def verify_access_token(token:str, Credential_exception):


    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        id=payload.get("user_id")
        if id is None:
            raise Credential_exception
        id = int(id)
        return schemas.TokenData(id=id)
    except JWTError:
        raise Credential_exception 

def get_current_user(token:str=Depends(oauth2_scheme),db:Session=Depends(get_db)):
    Credential_exception=HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate":"Bearer"}
    )
    token=verify_access_token(token,Credential_exception)
    user=db.query(models.User).filter(models.User.id==token.id).first()
    return user
