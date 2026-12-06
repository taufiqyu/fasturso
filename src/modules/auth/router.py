from fastapi import APIRouter, Depends, HTTPException
from ...core.db import get_db
from ..ratelimit.deps import enforce, limit
from . import service
from .deps import current_session
from .schemas import Cred, TokenOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    status_code=201,
    dependencies=[Depends(limit("register-ip", 5, 3600))],
)
async def register(body: Cred, c=Depends(get_db)):
    try:
        return await service.register(c, body.email, body.password)
    except service.EmailTaken:
        raise HTTPException(409, "Email sudah terdaftar")


@router.post(
    "/login",
    response_model=TokenOut,
    dependencies=[Depends(limit("login-ip", 10, 300))],
)
async def login(body: Cred, c=Depends(get_db)):
    await enforce(c, f"login-email:{body.email.strip().lower()}", 8, 900)
    try:
        token = await service.login(c, body.email, body.password)
    except service.InvalidCredentials:
        raise HTTPException(401, "Email atau password salah")
    return {"access_token": token}


@router.post("/logout", status_code=204)
async def logout(session=Depends(current_session), c=Depends(get_db)):
    await service.logout(c, session["jti"], session["exp"])