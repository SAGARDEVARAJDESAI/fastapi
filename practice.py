from fastapi import FastAPI,Body
from pydantic import BaseModel
from typing import Optional

app=FastAPI()

class Validation(BaseModel):
    name:str
    college:str
    goodstu:bool=True
    rating:Optional[int]=None




@app.get("/get_data")
def print_name():
    return{"Name is sagar"}


@app.post("/instposts")
def upload_post(detail:dict=Body(...)):
    print(detail["name"])
    return{"name":detail["name"]}

@app.post("/posts")
def new(item:Validation):
    print(item.college)
    return {"name": item.name, "college": item.college,"publish":item.goodstu,"rating":item.rating}