import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Drinks API")
DB_PATH = "drinks.db"


class Drink(BaseModel):
    name: str


def get_db():
    conn = sqlite3.connect(DB_PATH)
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS drinks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    """)
    # Seed initial drinks only if the table is empty
    cursor.execute("SELECT COUNT(*) FROM drinks")
    if cursor.fetchone()[0] == 0:
        default_drinks = [("coffee",), ("tea",), ("lemonade",), ("pepsi",)]
        cursor.executemany("INSERT INTO drinks (name) VALUES (?)", default_drinks)
    conn.commit()
    conn.close()


init_db()


@app.get("/drinks")
def get_drinks():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM drinks")
    drinks = [row[0] for row in cursor.fetchall()]
    conn.close()
    return {"drinks": drinks}


@app.post("/drinks", status_code=201)
def add_drink(drink: Drink):
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO drinks (name) VALUES (?)", (drink.name.strip(),))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=400, detail="Drink already exists")
    conn.close()
    return {"message": f"Added {drink.name}"}


@app.delete("/drinks/{drink_name}")
def delete_drink(drink_name: str):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM drinks WHERE name = ?", (drink_name,))
    conn.commit()
    deleted = cursor.rowcount
    conn.close()
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Drink not found")
    return {"message": f"Deleted {drink_name}"}
