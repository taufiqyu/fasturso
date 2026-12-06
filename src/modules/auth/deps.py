from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from ...core.db import get_db
from ...core.security import read_token
from ..users import repository as users

bearer = HTTPBearer()


async def current_user(
    cred: HTTPAuthorizationCredentials = Depends(bearer),
    c=Depends(get_db),
):
    try:
        uid = read_token(cred.credentials)
    except Exception:
        raise HTTPException(401, "Token tidak valid")
    row = await users.get_by_id(c, uid)
    if not row:
        raise HTTPException(401, "User tidak ditemukan")
    return {"id": row["id"], "email": row["email"]}