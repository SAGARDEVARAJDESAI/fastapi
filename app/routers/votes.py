from fastapi import APIRouter, Depends, status,HTTPException
from sqlalchemy.orm import Session

from .. import models, database, schemas,oauth2

router = APIRouter(
    prefix="/Vote",
    tags=['Vote']
)

@router.post("/", status_code=status.HTTP_201_CREATED)
def votes(vote: schemas.Vote, db: Session = Depends(database.get_db),current_user:Session=Depends(oauth2.get_current_user)):
    vote_query=db.query(models.Votes).filter(models.Votes.post_id==vote.post_id,models.Votes.user_id==current_user.id)
    found_vote=vote_query.first()
    if(vote.dir==1):
        if found_vote:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail=f"user{current_user.id} already like the post")
        new_vote=models.Votes(post_id=vote.post_id,user_id=current_user.id)
        db.add(new_vote)
        db.commit()
        return {"succesfully added the vote"}
    else:
        if not found_vote:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail=f"user{current_user.id} already like the post")
        vote_query.delete(synchronize_session=False)
        return{ "succesfully deleted the vote"}

    
        
    

