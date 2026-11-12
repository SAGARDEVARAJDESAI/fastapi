from fastapi import FastAPI

app=FastAPI()

@app.get("/")#here / means root path and get means http method and @app.get("/") is a decorator.
async def first():
    return{"Hello World"}#this three line of code is path operation

@app.get("/post")
def post():
    return {"something"}#this is another path operation
