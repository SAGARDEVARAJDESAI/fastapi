from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from .. import models, schemas
from ..database import get_db

router = APIRouter()


# GET ALL POSTS
@router.get("/", response_model=list[schemas.PostOut])
def get_posts(db: Session = Depends(get_db)):
    statement = select(models.Post)
    posts = db.scalars(statement).all()
    return posts


# CREATE POST
@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    response_model=schemas.PostOut
)
def create_post(post: schemas.PostCreate, db: Session = Depends(get_db)):
    new_post = models.Post(**post.model_dump())

    db.add(new_post)
    db.commit()
    db.refresh(new_post)

    return new_post


# GET POST BY ID
@router.get("/{id}", response_model=schemas.PostOut)
def get_post(id: int, db: Session = Depends(get_db)):
    post = db.get(models.Post, id)

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    return post


# DELETE POST
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, db: Session = Depends(get_db)):
    post = db.get(models.Post, id)

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    db.delete(post)
    db.commit()

    return None


# UPDATE POST
@router.put("/{id}", response_model=schemas.PostOut)
def update_post(
    id: int,
    updated: schemas.PostCreate,
    db: Session = Depends(get_db)
):
    post = db.get(models.Post, id)

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    post.title = updated.title
    post.content = updated.content
    post.published = updated.published

    db.commit()
    db.refresh(post)

    return post