import os
import sqlite3
import secrets
import string
from contextlib import contextmanager, asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

DB_DIR = "data"
DB_PATH = os.path.join(DB_DIR, "shorturl.db")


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
            CREATE TABLE IF NOT EXISTS urls (
                short_id TEXT PRIMARY KEY,
                full_url TEXT NOT NULL
            )
        """)
        conn.commit()


def generate_short_id():
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(6))


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Short URL Service", lifespan=lifespan)


class URLRequest(BaseModel):
    url: HttpUrl


@app.post("/shorten")
def shorten_url(payload: URLRequest, request: Request):
    full_url = str(payload.url)

    with get_connection() as conn:
        while True:
            short_id = generate_short_id()

            cursor = conn.execute(
                "INSERT OR IGNORE INTO urls (short_id, full_url) VALUES (?, ?)",
                (short_id, full_url)
            )

            if cursor.rowcount == 1:
                break

        conn.commit()

    return {
        "short_id": short_id,
        "short_url": f"{request.base_url}{short_id}",
        "full_url": full_url
    }


@app.get("/stats/{short_id}")
def get_stats(short_id: str):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM urls WHERE short_id = ?", (short_id,)
        ).fetchone()

    if row is None:
        raise HTTPException(404, "Short URL not found")

    return dict(row)


@app.get("/{short_id}")
def redirect_to_url(short_id: str):
    url = get_stats(short_id)["full_url"]
    return RedirectResponse(url, status_code=307)
