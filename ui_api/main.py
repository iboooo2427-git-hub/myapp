from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import httpx

app = FastAPI(title="Menu UI")

# Kubernetes internal DNS resolves service names directly inside the cluster
DRINKS_URL = "http://drinks-service:8000/drinks"
FOOD_URL = "http://food-service:8000/food"

@app.get("/", response_class=HTMLResponse)
async def show_menu():
    async with httpx.AsyncClient() as client:
        drinks_resp = await client.get(DRINKS_URL)
        food_resp = await client.get(FOOD_URL)

    drinks = drinks_resp.json().get("drinks", [])
    food = food_resp.json().get("food", [])

    drinks_items = "".join(f"<li>{item.title()}</li>" for item in drinks)
    food_items = "".join(f"<li>{item.title()}</li>" for item in food)

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Drinks & Food Menu</title>
        <style>
            body {{ font-family: sans-serif; max-width: 600px; margin: 40px auto; padding: 0 20px; }}
            .card {{ border: 1px solid #ddd; border-radius: 8px; padding: 16px; margin-bottom: 20px; }}
            h2 {{ margin-top: 0; }}
        </style>
    </head>
    <body>
        <h1>Menu</h1>
        <div class="card">
            <h2>Drinks</h2>
            <ul>{drinks_items}</ul>
        </div>
        <div class="card">
            <h2>Food</h2>
            <ul>{food_items}</ul>
        </div>
    </body>
    </html>
    """
