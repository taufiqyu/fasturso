from ...core.security import hash_pw, make_token, verify_pw
from ..users import repository as users
from . import repository as auth_repo


class EmailTaken(Exception):
    pass


class InvalidCredentials(Exception):
    pass


async def register(c, email: str, password: str):
    email = email.strip().lower()
    try:
        uid = await users.create(c, email, hash_pw(password))
    except Exception as e:
        if "UNIQUE" in str(e).upper():
            raise EmailTaken()
        raise
    return {"id": uid, "email": email}


async def login(c, email: str, password: str) -> str:
    row = await users.get_by_email(c, email.strip().lower())
    if not row or not verify_pw(password, row["password_hash"]):
        raise InvalidCredentials()
    return make_token(row["id"])


async def logout(c, jti: str, exp: int):
    await auth_repo.revoke(c, jti, exp)