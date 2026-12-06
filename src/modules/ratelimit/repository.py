import random
import time


async def hit(c, key: str, window: int):
    now = int(time.time())
    rs = await c.execute(
        "INSERT INTO rate_limits (key, count, window_start) VALUES (?, 1, ?) "
        "ON CONFLICT(key) DO UPDATE SET "
        "count = CASE WHEN window_start + ? <= ? THEN 1 ELSE count + 1 END, "
        "window_start = CASE WHEN window_start + ? <= ? THEN ? ELSE window_start END "
        "RETURNING count, window_start",
        [key, now, window, now, window, now, now],
    )
    # bersih-bersih sesekali; jangan pakai window lebih dari 1 hari
    if random.random() < 0.01:
        await c.execute("DELETE FROM rate_limits WHERE window_start < ?", [now - 86400])
    return rs.rows[0][0], rs.rows[0][1]