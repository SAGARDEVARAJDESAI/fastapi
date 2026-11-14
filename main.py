from fastapi import FastAPI, Body
from pydantic import BaseModel
from typing import Optional

#class to define the schema for the request body
#the data sent by the client will be validated against this model
class Item(BaseModel):
    name: str
    college: str
    publishe:bool=True
    rating: Optional[int] =None #this is the model which will be used to validate the data sent by the client and schema for the request body

app=FastAPI()

my_post=[
    {"Name":"sagar","id":2},
    {"Name":"sandesh","id":5}
    ]

@app.get("/posts")
def post_detail():
    return{"Detail":my_post}

@app.get("/")
def Print_name():
    return{"This is my second code"}

#post using dict
@app.post("/items_dict")
def create_item(item: dict = Body(...)):
    return {"name": item["name"], "college": item["college"],"publish":item["publishe"],"rating":item["rating"]}


#post using pydantic model.It
@app.post("/posts")
def create_item(item: Item):
    return {"name": item.name, "college": item.college,"publish":item.publishe,"rating":item.rating}