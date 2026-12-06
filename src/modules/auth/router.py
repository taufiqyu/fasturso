from fastapi import APIRouter, Depends, HTTPException
from ...core.db import get_db
from . import service
from .schemas import Cred, TokenOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=201)
async def register(body: Cred, c=Depends(get_db)):
    try:
        return await service.register(c, body.email, body.password)
    except service.EmailTaken:
        raise HTTPException(409, "Email sudah terdaftar")


@router.post("/login", response_model=TokenOut)
async def login(body: Cred, c=Depends(get_db)):
    try:
        token = await service.login(c, body.email, body.password)
    except service.InvalidCredentials:
        raise HTTPException(401, "Email atau password salah")
    return {"access_token": token}