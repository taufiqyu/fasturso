import time

COLS = "id, title, content, created_at, updated_at"
EDITABLE = {"title", "content"}


def _row(r):
    return {"id": r[0], "title": r[1], "content": r[2], "created_at": r[3], "updated_at": r[4]}


async def create(c, owner_id: int, title: str, content: str) -> int:
    now = int(time.time())
    rs = await c.execute(
        "INSERT INTO notes (owner_id, title, content, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
        [owner_id, title, content, now, now],
    )
    return rs.last_insert_rowid


async def get(c, owner_id: int, note_id: int):
    rs = await c.execute(
        f"SELECT {COLS} FROM notes WHERE id = ? AND owner_id = ?", [note_id, owner_id]
    )
    return _row(rs.rows[0]) if rs.rows else None


async def list_by_owner(c, owner_id: int, limit: int, offset: int):
    rs = await c.execute(
        f"SELECT {COLS} FROM notes WHERE owner_id = ? ORDER BY id DESC LIMIT ? OFFSET ?",
        [owner_id, limit, offset],
    )
    return [_row(r) for r in rs.rows]


async def update(c, owner_id: int, note_id: int, fields: dict) -> bool:
    fields = {k: v for k, v in fields.items() if k in EDITABLE}  # whitelist kolom
    if not fields:
        return False
    sets = ", ".join(f"{k} = ?" for k in fields)
    rs = await c.execute(
        f"UPDATE notes SET {sets}, updated_at = ? WHERE id = ? AND owner_id = ?",
        [*fields.values(), int(time.time()), note_id, owner_id],
    )
    return rs.rows_affected > 0


async def delete(c, owner_id: int, note_id: int) -> bool:
    rs = await c.execute("DELETE FROM notes WHERE id = ? AND owner_id = ?", [note_id, owner_id])
    return rs.rows_affected > 0