import os
from fastapi import FastAPI
import libsql_client

app = FastAPI()

def client():
    url = os.environ["TURSO_URL"].replace("libsql://", "https://")
    return libsql_client.create_client(url=url, auth_token=os.environ["TURSO_TOKEN"])

@app.get("/")
async def root():
    return {"ok": True}