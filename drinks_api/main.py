from fastapi import FastAPI

app = FastAPI(title="Drinks API")

@app.get("/drinks")
def get_drinks():
    return {"drinks": ["coffee", "tea", "lemonade", "pepsi"]}
