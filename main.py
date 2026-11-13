from fastapi import FastAPI, Body

app=FastAPI()
@app.get("/")
def Print_name():
    return{"This is my second code"}

@app.post("/post")
def post_detail(payload:dict = Body(...)):
    print(payload)
    return{f"name:{payload['name']} college:{payload['college']}"}
