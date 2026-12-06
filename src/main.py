from fastapi import FastAPI
from .core import db
from .modules.registry import ROUTERS, SCHEMAS

db.SCHEMAS.extend(SCHEMAS)

app = FastAPI()
for r in ROUTERS:
    app.include_router(r)


@app.get("/")
async def root():
    return {"ok": True}