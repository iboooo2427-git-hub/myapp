from fastapi import FastAPI

app = FastAPI(title="Food API")

@app.get("/food")
def get_food():
    return {"food": ["pizza", "tacos", "ramen"]}
