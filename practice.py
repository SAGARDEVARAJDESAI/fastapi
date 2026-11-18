from operator import index

from fastapi import FastAPI, Body,status,HTTPException
from pydantic import BaseModel
from typing import Optional
import psycopg #pycopg is a python library used to connect to the postgresql database and execute the sql queries using python code and fetch the data from the database and return it to the client in json format
from psycopg.rows import dict_row



app=FastAPI()

#class to define the schema for the request body
#the data sent by the client will be validated against this model
class Item(BaseModel):#why BaseModel used inside the class because it is used to define the schema for the request body and validate the data sent by the client
    Title: str
    Content: str
    Published:bool=True
    # rating: Optional[int] =None #this is the model which will be used to validate the data sent by the client and schema for the request body


try:
    conn = psycopg.connect(
        host="localhost",
        dbname="fastapi",
        user="postgres",
        password="Sagar@123",
        port=5432,
        row_factory=dict_row
    )
    print("Database connection successfully")

except psycopg.Error as e:
    raise RuntimeError("Could not connect to the database") from e

cursor = conn.cursor()#cursor is used to execute the sql queries and fetch the data from the database


my_post=[
    {"Name":"sagar","id":2},
    {"Name":"sandesh","id":5}
    ]

def my_post_id(id):
    for i,n in  enumerate(my_post):
        if n['id']==id:
            return i


def find_id(id):
    for p in my_post:
        if p['id']==id:
            return p['Name']

@app.get("/posts")
def post_detail():
    cursor.execute("""
        SELECT * FROM public."Social Media"
        ORDER BY "ID" ASC
    """)#social media is the table name in the database and ID is the column name in the table
    posts = cursor.fetchall()#this will fetch all the data from the table and return it as a list of dictionaries
    return {"Detail": posts}


@app.get("/getid/{id}")
def Print_name(id:int):
    cursor.execute(""" SELECT * FROM public."Social Media" WHERE "ID" = %s """, (id,))
    post = cursor.fetchone()#this will fetch the first row from the table and return it as a dictionary
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    return{"Get of id {id}": post}

#post using dict
@app.post("/items_dict")
def create_item(item: dict = Body(...)):
    return {"name": item["name"], "college": item["college"],"publish":item["publishe"],"rating":item["rating"]}#in this case we are using dict to validate the data sent by the client and schema for the request body


#post using pydantic model.It
@app.post("/posts",status_code=status.HTTP_201_CREATED)
def create_item(item: Item):
    return {"name": item.name, "college": item.college,"publish":item.publishe,"rating":item.rating}


@app.post("/postsnew")
def get_id(post: Item):

    cursor.execute("""
        INSERT INTO public."Social Media" ("Title", "Content")
        VALUES (%s, %s)
        RETURNING *
    """, (post.Title, post.Content))

    new_post = cursor.fetchone()

    conn.commit()

    return {"new_post": new_post}


@app.get("/getposts/{id}")
def get(id:int):
    get=find_id(id)
    if not get:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return{"post":get}


@app.delete("/postdelete/{id}")
def delete_post(id:int):#must be int because we are using int in the path parameter
    index=my_post_id(id)
    if index is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )
    my_post.pop(index)#pop is used to remove the item from the list at the specified index
    return{"deleted the post having index":index}



@app.delete("/deletedb/{id}")
def delete(id:int):
    cursor.execute(""" DELETE FROM public."Social Media" WHERE "ID" = %s  returning *""", (id,))#returning * is used to return the deleted row from the table and %s is used to pass the id as a parameter to the query.if u not use returning * then it will not return the deleted row from the table and %s is used to pass the id as a parameter to the query.if u not use returning * then it will not return the deleted row from the table
    post=cursor.fetchone()
    conn.commit()
    return{"deleted post":post}






@app.put("/postupdate/{id}")
def update(id:int,item:Item):

    index=my_post_id(id)
    if index==None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="No id")
    post=item.model_dump()#model_dump() is used to convert the pydantic model to a dictionary
    post['id']=id
    my_post[index] = post
    return {"data":post}



@app.put("/update/{id}")
def update(id: int, item: Item):
    cursor.execute("""
        UPDATE public."Social Media"
        SET "Title" = %s,
            "Content" = %s,
            "Published" = %s
        WHERE "ID" = %s
        RETURNING *
    """, (item.Title, item.Content, item.Published, id))

    updated_post = cursor.fetchone()

    if updated_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )

    conn.commit()

    return {"updated": updated_post}

