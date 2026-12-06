from fastapi import FastAPI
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