from . import repository as repo


class NoteNotFound(Exception):
    pass


async def add(c, owner_id: int, title: str, content: str):
    note_id = await repo.create(c, owner_id, title.strip(), content)
    return await repo.get(c, owner_id, note_id)


async def get(c, owner_id: int, note_id: int):
    note = await repo.get(c, owner_id, note_id)
    if not note:
        raise NoteNotFound()
    return note


async def list_mine(c, owner_id: int, limit: int, offset: int):
    return await repo.list_by_owner(c, owner_id, limit, offset)


async def edit(c, owner_id: int, note_id: int, changes: dict):
    if "title" in changes:
        changes["title"] = changes["title"].strip()
    if changes and not await repo.update(c, owner_id, note_id, changes):
        raise NoteNotFound()
    return await get(c, owner_id, note_id)


async def remove(c, owner_id: int, note_id: int):
    if not await repo.delete(c, owner_id, note_id):
        raise NoteNotFound()