import time


async def revoke(c, jti: str, exp: int):
    await c.execute("INSERT OR IGNORE INTO revoked_tokens (jti, exp) VALUES (?, ?)", [jti, exp])
    await c.execute("DELETE FROM revoked_tokens WHERE exp < ?", [int(time.time())])


async def is_revoked(c, jti: str) -> bool:
    rs = await c.execute("SELECT 1 FROM revoked_tokens WHERE jti = ?", [jti])
    return bool(rs.rows)