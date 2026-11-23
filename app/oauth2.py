from jose import JWTError, jwt
from datetime import datetime, timedelta
#secretkey
#algorithm
#expireesiontime

SECRET_KEY  = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0c0e6f1d2e5e8f4b8e5c"
ALGORITHM = "HS256"
access_token_expire_minutes=30

def create_access_token(data:dict):
    to_encode=data.copy()

    expire=datetime.now() + timedelta(minutes=access_token_expire_minutes)#timedelta is used to add time to the current time
    to_encode.update({"exp":expire})

    encoded_jwt=jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)
    return encoded_jwt