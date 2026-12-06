from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from ...core.db import get_db
from ...core.security import read_token
from ..users import repository as users
from . import repository as auth_repo

bearer = HTTPBearer()


async def current_session(
    cred: HTTPAuthorizationCredentials = Depends(bearer),
    c=Depends(get_db),
):
    try:
        payload = read_token(cred.credentials)
    except Exception:
        raise HTTPException(401, "Token tidak valid")
    if await auth_repo.is_revoked(c, payload["jti"]):
        raise HTTPException(401, "Token sudah tidak berlaku")
    return payload


async def current_user(session=Depends(current_session), c=Depends(get_db)):
    row = await users.get_by_id(c, int(session["sub"]))
    if not row:
        raise HTTPException(401, "User tidak ditemukan")
    return {"id": row["id"], "email": row["email"]}