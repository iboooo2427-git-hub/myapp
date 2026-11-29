import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Food API")
DB_PATH = "food.db"


class FoodItem(BaseModel):
    name: str


def get_db():
    conn = sqlite3.connect(DB_PATH)
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS food (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    """)
    # Seed initial food items only if the table is empty
    cursor.execute("SELECT COUNT(*) FROM food")
    if cursor.fetchone()[0] == 0:
        default_food = [("pizza",), ("spaghetti",), ("kebab",), ("plov",)]
        cursor.executemany("INSERT INTO food (name) VALUES (?)", default_food)
    conn.commit()
    conn.close()


init_db()


@app.get("/food")
def get_food():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM food")
    food = [row[0] for row in cursor.fetchall()]
    conn.close()
    return {"food": food}


@app.post("/food", status_code=201)
def add_food(item: FoodItem):
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO food (name) VALUES (?)", (item.name.strip(),))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=400, detail="Food item already exists")
    conn.close()
    return {"message": f"Added {item.name}"}


@app.delete("/food/{food_name}")
def delete_food(food_name: str):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM food WHERE name = ?", (food_name,))
    conn.commit()
    deleted = cursor.rowcount
    conn.close()
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Food item not found")
    return {"message": f"Deleted {food_name}"}
