from urllib.parse import quote
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import httpx

app = FastAPI(title="Cozy Cafe Menu UI")

# Kubernetes internal DNS resolves service names directly inside the cluster
DRINKS_URL = "http://drinks-service:8000/drinks"
FOOD_URL = "http://food-service:8000/food"


class MenuItem(BaseModel):
    name: str


def get_service_url(category: str) -> str:
    if category == "drinks":
        return DRINKS_URL
    if category == "food":
        return FOOD_URL
    raise HTTPException(status_code=400, detail="Invalid category")


@app.get("/api/menu")
async def get_menu():
    async with httpx.AsyncClient(timeout=5.0) as client:
        drinks_resp = await client.get(DRINKS_URL)
        food_resp = await client.get(FOOD_URL)
    return {
        "drinks": drinks_resp.json().get("drinks", []),
        "food": food_resp.json().get("food", []),
    }


@app.post("/api/{category}", status_code=201)
async def add_item(category: str, item: MenuItem):
    url = get_service_url(category)
    name = item.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Name cannot be empty")

    async with httpx.AsyncClient(timeout=5.0) as client:
        resp = await client.post(url, json={"name": name})

    if resp.status_code >= 400:
        detail = resp.json().get("detail", "Could not add item")
        raise HTTPException(status_code=resp.status_code, detail=detail)
    return resp.json()


@app.delete("/api/{category}/{item_name}")
async def delete_item(category: str, item_name: str):
    url = f"{get_service_url(category)}/{quote(item_name, safe='')}"
    async with httpx.AsyncClient(timeout=5.0) as client:
        resp = await client.delete(url)

    if resp.status_code >= 400:
        detail = resp.json().get("detail", "Could not delete item")
        raise HTTPException(status_code=resp.status_code, detail=detail)
    return resp.json()


HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Cozy Cafe — Menu</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg: #f8f4ef;
      --card: #ffffff;
      --text: #2c1e16;
      --muted: #7a685d;
      --accent: #b85c38;
      --accent-hover: #9c4a2a;
      --border: #ebe2d8;
      --danger: #c0392b;
      --danger-bg: #fdecea;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: 'Inter', system-ui, -apple-system, sans-serif;
      background: var(--bg);
      color: var(--text);
      min-height: 100vh;
      padding: 40px 20px 60px;
    }

    .container {
      max-width: 920px;
      margin: 0 auto;
    }

    header {
      text-align: center;
      margin-bottom: 40px;
    }

    header h1 {
      font-family: 'Playfair Display', Georgia, serif;
      font-size: 2.6rem;
      color: var(--text);
      margin-bottom: 8px;
    }

    header p {
      color: var(--muted);
      font-size: 1rem;
    }

    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
      gap: 24px;
    }

    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 24px;
      box-shadow: 0 8px 24px rgba(44, 30, 22, 0.06);
      display: flex;
      flex-direction: column;
    }

    .card-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 18px;
      padding-bottom: 12px;
      border-bottom: 1px solid var(--border);
    }

    .card-header h2 {
      font-family: 'Playfair Display', Georgia, serif;
      font-size: 1.5rem;
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .badge {
      background: #f3e8dd;
      color: var(--accent);
      font-size: 0.8rem;
      font-weight: 600;
      padding: 4px 10px;
      border-radius: 999px;
    }

    .add-form {
      display: flex;
      gap: 8px;
      margin-bottom: 18px;
    }

    .add-form input {
      flex: 1;
      padding: 10px 14px;
      border: 1px solid var(--border);
      border-radius: 10px;
      font-size: 0.95rem;
      outline: none;
      transition: border-color 0.2s;
    }

    .add-form input:focus {
      border-color: var(--accent);
    }

    .add-form button {
      background: var(--accent);
      color: #fff;
      border: none;
      border-radius: 10px;
      padding: 10px 16px;
      font-size: 0.95rem;
      font-weight: 600;
      cursor: pointer;
      transition: background 0.2s, transform 0.1s;
    }

    .add-form button:hover { background: var(--accent-hover); }
    .add-form button:active { transform: scale(0.97); }

    .menu-list {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }

    .menu-item {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 12px 14px;
      background: #fcfaf7;
      border: 1px solid var(--border);
      border-radius: 10px;
      transition: transform 0.15s, box-shadow 0.15s;
    }

    .menu-item:hover {
      transform: translateY(-1px);
      box-shadow: 0 4px 12px rgba(44, 30, 22, 0.05);
    }

    .item-name {
      font-weight: 500;
      text-transform: capitalize;
    }

    .delete-btn {
      background: transparent;
      color: var(--muted);
      border: none;
      width: 30px;
      height: 30px;
      border-radius: 8px;
      font-size: 1.1rem;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      transition: background 0.2s, color 0.2s;
    }

    .delete-btn:hover {
      background: var(--danger-bg);
      color: var(--danger);
    }

    .empty {
      text-align: center;
      color: var(--muted);
      padding: 20px 0;
      font-size: 0.95rem;
    }

    #toast {
      position: fixed;
      bottom: 24px;
      right: 24px;
      background: var(--text);
      color: #fff;
      padding: 12px 18px;
      border-radius: 10px;
      font-size: 0.9rem;
      font-weight: 500;
      box-shadow: 0 8px 20px rgba(0, 0, 0, 0.2);
      opacity: 0;
      transform: translateY(12px);
      pointer-events: none;
      transition: opacity 0.25s, transform 0.25s;
    }

    #toast.show {
      opacity: 1;
      transform: translateY(0);
    }

    #toast.error {
      background: var(--danger);
    }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <h1>Cozy Cafe</h1>
      <p>Freshly brewed drinks &amp; homemade food — manage your live menu</p>
    </header>

    <div class="grid">
      <section class="card">
        <div class="card-header">
          <h2>☕ Drinks</h2>
          <span class="badge" id="drinks-count">0</span>
        </div>
        <form class="add-form" onsubmit="handleAdd(event, 'drinks')">
          <input type="text" id="drinks-input" placeholder="Add a drink (e.g. Matcha)..." required />
          <button type="submit">Add</button>
        </form>
        <ul class="menu-list" id="drinks-list"></ul>
      </section>

      <section class="card">
        <div class="card-header">
          <h2>🍽️ Food</h2>
          <span class="badge" id="food-count">0</span>
        </div>
        <form class="add-form" onsubmit="handleAdd(event, 'food')">
          <input type="text" id="food-input" placeholder="Add a dish (e.g. Samsa)..." required />
          <button type="submit">Add</button>
        </form>
        <ul class="menu-list" id="food-list"></ul>
      </section>
    </div>
  </div>

  <div id="toast"></div>

  <script>
    let toastTimer;
    function showToast(message, isError = false) {
      const toast = document.getElementById('toast');
      toast.textContent = message;
      toast.className = isError ? 'show error' : 'show';
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => { toast.className = ''; }, 2800);
    }

    function renderList(category, items) {
      const list = document.getElementById(`${category}-list`);
      const count = document.getElementById(`${category}-count`);
      count.textContent = items.length;

      if (!items.length) {
        list.innerHTML = `<li class="empty">No ${category} on the menu yet.</li>`;
        return;
      }

      list.innerHTML = '';
      items.forEach(item => {
        const li = document.createElement('li');
        li.className = 'menu-item';

        const span = document.createElement('span');
        span.className = 'item-name';
        span.textContent = item;

        const btn = document.createElement('button');
        btn.className = 'delete-btn';
        btn.title = `Delete ${item}`;
        btn.innerHTML = '&times;';
        btn.onclick = () => handleDelete(category, item);

        li.appendChild(span);
        li.appendChild(btn);
        list.appendChild(li);
      });
    }

    async function loadMenu() {
      try {
        const res = await fetch('/api/menu');
        const data = await res.json();
        renderList('drinks', data.drinks || []);
        renderList('food', data.food || []);
      } catch {
        showToast('Failed to load menu', true);
      }
    }

    async function handleAdd(event, category) {
      event.preventDefault();
      const input = document.getElementById(`${category}-input`);
      const name = input.value.trim();
      if (!name) return;

      try {
        const res = await fetch(`/api/${category}`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ name })
        });
        const data = await res.json();
        if (!res.ok) {
          showToast(data.detail || 'Could not add item', true);
          return;
        }
        input.value = '';
        showToast(`Added "${name}"`);
        await loadMenu();
      } catch {
        showToast('Network error while adding item', true);
      }
    }

    async function handleDelete(category, name) {
      try {
        const res = await fetch(`/api/${category}/${encodeURIComponent(name)}`, {
          method: 'DELETE'
        });
        const data = await res.json();
        if (!res.ok) {
          showToast(data.detail || 'Could not delete item', true);
          return;
        }
        showToast(`Deleted "${name}"`);
        await loadMenu();
      } catch {
        showToast('Network error while deleting item', true);
      }
    }

    loadMenu();
  </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
async def show_menu():
    return HTML_PAGE
