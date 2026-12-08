import requests
import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database import get_connection, create_tables

app = FastAPI()
create_tables()


class EndpointCreate(BaseModel):
    url: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/endpoints")
def register_endpoint(data: EndpointCreate):
    conn = get_connection()
    cursor = conn.execute("INSERT INTO endpoints (url) VALUES (?)", (data.url,))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return {"id": new_id, "url": data.url}

@app.get("/endpoints")
def list_endpoints():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM endpoints").fetchall()
    conn.close()
    return [dict(row) for row in rows]

@app.delete("/endpoints/{endpoint_id}")
def delete_endpoint(endpoint_id: int):
    conn = get_connection()
    cursor = conn.execute("DELETE FROM endpoints WHERE id = ?", (endpoint_id,))
    conn.commit()
    conn.close()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Endpoint not found")
    return {"deleted": endpoint_id}


class EventCreate(BaseModel):
    type: str
    payload: dict

@app.post("/events")
def create_event(data: EventCreate):
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO events (type, payload) VALUES (?, ?)",
        (data.type, json.dumps(data.payload)),
    )
    conn.commit()
    new_id = cursor.lastrowid
    endpoints = conn.execute(
        "SELECT * FROM endpoints WHERE is_active = 1"
    ).fetchall()
    conn.close()

    results = []
    for ep in endpoints:
        try:
            response = requests.post(
                ep["url"],
                json={"type": data.type, "payload": data.payload},
                timeout=5,
            )
            results.append({"endpoint_id": ep["id"], "status": response.status_code})
        except requests.RequestException as e:
            results.append({"endpoint_id": ep["id"], "status": "failed", "error": str(e)})

    return {"id": new_id, "type": data.type, "deliveries": results}