from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import models, schemas, utils
from ..database import get_db

router = APIRouter(tags=['User'])


# CREATE USER
@router.post("/", status_code=status.HTTP_201_CREATED,
                response_model=schemas.UserOut)
def create_user(user: schemas.UserCreate,
                db: Session = Depends(get_db)):

    # Give callers a useful response when the email is already registered.
    existing_user = db.query(models.User).filter(
        models.User.email == user.email
    ).first()
    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists",
        )

    hashed_password = utils.hash(user.password)

    new_user = models.User(
        email=user.email,
        password=hashed_password
    )

    db.add(new_user)
    try:
        db.commit()
    except IntegrityError:
        # The pre-check can race with another registration, and the session
        # must be reset after any failed commit before it can be used again.
        db.rollback()
        if db.query(models.User).filter(
            models.User.email == user.email
        ).first() is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with this email already exists",
            )
        raise
    db.refresh(new_user)

    return new_user


# GET USER BY ID
@router.get("/{id}", response_model=schemas.UserOut)
def get_user(id: int, db: Session = Depends(get_db)):

    user = db.get(models.User, id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {id} not found"
        )

    return user
