"""API et service du front."""
import logging
import os
import threading
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from link import SerialLink, Simulator
from store import Store

logging.basicConfig(level=logging.INFO)
link = SerialLink(os.environ["SERIAL_PORT"]) if os.getenv("SERIAL_PORT") else Simulator()
store = Store(os.getenv("DB", "entrepot.db"), link.send)


def ticker():
    while True:
        store.tick()
        time.sleep(1)


@asynccontextmanager
async def lifespan(_):
    threading.Thread(target=link.run, args=(store,), daemon=True).start()
    threading.Thread(target=ticker, daemon=True).start()
    yield


app = FastAPI(lifespan=lifespan)


class Name(BaseModel):
    name: str = Field(min_length=1, max_length=60)


@app.get("/api/overview")
def overview():
    return store.overview()


@app.get("/api/bins")
def bins(q: str = ""):
    like = f"%{q}%"
    return store.rows("SELECT * FROM bins WHERE name LIKE ? OR uid LIKE ? ORDER BY name", like, like)


@app.put("/api/bins/{uid}")
def rename(uid: str, body: Name):
    with store.lock, store.db:
        store.db.execute("UPDATE bins SET name=? WHERE uid=?", (body.name, uid))


@app.post("/api/bins/{uid}/locate")
def locate(uid: str):
    error = store.locate(uid)
    if error:
        raise HTTPException(409, error)


@app.get("/api/events")
def events():
    return store.rows("SELECT e.*, b.name FROM events e LEFT JOIN bins b USING(uid) ORDER BY e.id DESC LIMIT 100")


@app.get("/api/alerts")
def alerts():
    return store.rows("SELECT * FROM alerts ORDER BY resolved_at IS NOT NULL, id DESC LIMIT 100")


@app.get("/api/fridges/{fridge}/readings")
def readings(fridge: int):
    return store.rows("SELECT * FROM readings WHERE fridge_id=? ORDER BY at DESC LIMIT 100", fridge)


dist = Path(__file__).parent.parent / "frontend" / "dist"
if dist.exists():
    app.mount("/", StaticFiles(directory=dist, html=True))
