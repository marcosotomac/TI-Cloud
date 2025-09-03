from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3
import os

DB_PATH = os.getenv("DB_PATH", "/data/app.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)


def conn():
    c = sqlite3.connect(DB_PATH)
    c.execute(
        "CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, qty INTEGER)")
    return c


class ItemIn(BaseModel):
    name: str
    qty: int


app = FastAPI(title="CRUD SQLite")


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/items")
def create_item(it: ItemIn):
    c = conn()
    cur = c.cursor()
    cur.execute("INSERT INTO items(name, qty) VALUES(?,?)", (it.name, it.qty))
    c.commit()
    return {"id": cur.lastrowid, "name": it.name, "qty": it.qty}


@app.get("/items")
def list_items():
    c = conn()
    cur = c.cursor()
    cur.execute("SELECT id, name, qty FROM items")
    rows = [{"id": r[0], "name": r[1], "qty": r[2]}] if (
        r := cur.fetchone()) else []
    if rows == []:
        c = conn()
        cur = c.cursor()
        cur.execute("SELECT id, name, qty FROM items")
        rows = [{"id": r[0], "name": r[1], "qty": r[2]}
                for r in cur.fetchall()]
    return rows


@app.get("/items/{item_id}")
def get_item(item_id: int):
    c = conn()
    cur = c.cursor()
    cur.execute("SELECT id, name, qty FROM items WHERE id=?", (item_id,))
    r = cur.fetchone()
    if not r:
        raise HTTPException(404, "not found")
    return {"id": r[0], "name": r[1], "qty": r[2]}


@app.put("/items/{item_id}")
def update_item(item_id: int, it: ItemIn):
    c = conn()
    cur = c.cursor()
    cur.execute("UPDATE items SET name=?, qty=? WHERE id=?",
                (it.name, it.qty, item_id))
    if cur.rowcount == 0:
        raise HTTPException(404, "not found")
    c.commit()
    return {"id": item_id, "name": it.name, "qty": it.qty}


@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    c = conn()
    cur = c.cursor()
    cur.execute("DELETE FROM items WHERE id=?", (item_id,))
    if cur.rowcount == 0:
        raise HTTPException(404, "not found")
    c.commit()
    return {"deleted": item_id}
