from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from sqlalchemy import func, select

from typing import Optional

from .. import models, schemas
from ..database import get_db
from ..oauth2 import get_current_user

router = APIRouter(tags=['Post'])


# GET ALL POSTS
@router.get("/", response_model=list[schemas.PostWithVotes])
def get_posts(db: Session = Depends(get_db),current_user: models.User = Depends(get_current_user),limit:int =10,skip:int=0,search:Optional[str]=""):

    statement = (
        select(models.Post)
        .where(models.Post.owner_id == current_user.id)
        .limit(limit)
        .offset(skip)
        .filter(models.Post.title.contains(search))
    )
    
    posts = db.scalars(statement).all()#using scalars to get a list of Post objects from the result of the select statement
    # statement = (
    #     select(
    #         models.Post,
    #         func.count(models.Votes.post_id).label("votes"),
    #     )
    #     .outerjoin(models.Votes, models.Votes.post_id == models.Post.id)
    #     .where(
    #         models.Post.owner_id == current_user.id,
    #         models.Post.title.contains(search),
    #     )
    #     .group_by(models.Post.id)
    #     .limit(limit)
    #     .offset(skip)
    # )
    # results = db.execute(statement).all()

    # return [
    #     {
    #         **schemas.PostOut.model_validate(post).model_dump(),
    #         "votes": votes,
    #     }
    #     for post, votes in results
    # ]

    return posts


# CREATE POST
@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    response_model=schemas.PostOut
)
def create_post(
    post: schemas.PostCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    new_post = models.Post(owner_id=current_user.id, **post.model_dump())

    db.add(new_post)
    db.commit()
    db.refresh(new_post)

    return new_post


# GET POST BY ID
@router.get("/{id}", response_model=schemas.PostOut)
def get_post(id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    post = db.get(models.Post, id)

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    return post


# DELETE POST
@router.delete("/{id}", status_code=status.HTTP_200_OK)
def delete_post(
    id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    post = db.get(models.Post, id)

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )
    if post.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to perform requested action"
        )
    db.delete(post)
    db.commit()

    return {"detail": "Post deleted successfully"}


# UPDATE POST
@router.put("/{id}", response_model=schemas.PostOut)
def update_post(
    id: int,
    updated: schemas.PostCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    post = db.get(models.Post, id)

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    if post.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to perform requested action"
        )

    post.title = updated.title
    post.content = updated.content
    post.published = updated.published

    db.commit()
    db.refresh(post)

    return post
