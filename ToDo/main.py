import os
import sqlite3
from contextlib import contextmanager, asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DB_DIR = "data"
DB_PATH = os.path.join(DB_DIR, "todo.db")


@contextmanager
def get_connection():
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        yield conn
    finally:
        conn.close()


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed BOOLEAN NOT NULL DEFAULT 0
            )
        """)
        conn.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="ToDo Service", lifespan=lifespan)


class Item(BaseModel):
    title: str
    description: str | None = None
    completed: bool = False


def item_to_dict(row):
    item = dict(row)
    item["completed"] = bool(item["completed"])
    return item


@app.post("/items", status_code=201)
def create_item(item: Item):
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO items (title, description, completed) VALUES (?, ?, ?)",
            (item.title, item.description, item.completed)
        )
        conn.commit()
        item_id = cursor.lastrowid

    return get_item(item_id)


@app.get("/items")
def get_items():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM items").fetchall()

    return [item_to_dict(row) for row in rows]


@app.get("/items/{item_id}")
def get_item(item_id: int):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM items WHERE id = ?", (item_id,)
        ).fetchone()

    if row is None:
        raise HTTPException(404, "Item not found")

    return item_to_dict(row)


@app.put("/items/{item_id}")
def update_item(item_id: int, item: Item):
    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE items SET title = ?, description = ?, completed = ? WHERE id = ?",
            (item.title, item.description, item.completed, item_id)
        )

        if cursor.rowcount == 0:
            raise HTTPException(404, "Item not found")

        conn.commit()

    return get_item(item_id)


@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM items WHERE id = ?", (item_id,)
        )

        if cursor.rowcount == 0:
            raise HTTPException(404, "Item not found")

        conn.commit()

    return {"detail": "Item deleted"}