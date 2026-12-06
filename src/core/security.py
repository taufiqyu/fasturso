import hashlib, hmac, secrets, time
import jwt
from . import config


def hash_pw(pw: str) -> str:
    salt = secrets.token_bytes(16)
    h = hashlib.scrypt(pw.encode(), salt=salt, n=2**14, r=8, p=1, dklen=32)
    return salt.hex() + "$" + h.hex()


def verify_pw(pw: str, stored: str) -> bool:
    salt_hex, h_hex = stored.split("$")
    h = hashlib.scrypt(pw.encode(), salt=bytes.fromhex(salt_hex), n=2**14, r=8, p=1, dklen=32)
    return hmac.compare_digest(h.hex(), h_hex)


def make_token(user_id: int) -> str:
    payload = {"sub": str(user_id), "exp": int(time.time()) + config.TOKEN_TTL}
    return jwt.encode(payload, config.JWT_SECRET, algorithm="HS256")


def read_token(token: str) -> int:
    return int(jwt.decode(token, config.JWT_SECRET, algorithms=["HS256"])["sub"])