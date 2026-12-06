import time


def _row(r):
    return {"id": r[0], "email": r[1], "password_hash": r[2]}


async def create(c, email: str, password_hash: str) -> int:
    rs = await c.execute(
        "INSERT INTO users (email, password_hash, created_at) VALUES (?, ?, ?)",
        [email, password_hash, int(time.time())],
    )
    return rs.last_insert_rowid


async def get_by_email(c, email: str):
    rs = await c.execute("SELECT id, email, password_hash FROM users WHERE email = ?", [email])
    return _row(rs.rows[0]) if rs.rows else None


async def get_by_id(c, user_id: int):
    rs = await c.execute("SELECT id, email, password_hash FROM users WHERE id = ?", [user_id])
    return _row(rs.rows[0]) if rs.rows else None