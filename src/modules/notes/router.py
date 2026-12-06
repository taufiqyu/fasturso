from fastapi import APIRouter, Depends, HTTPException, Query
from ...core.db import get_db
from ..auth.deps import current_user
from . import service
from .schemas import NoteIn, NoteOut, NoteUpdate

router = APIRouter(prefix="/notes", tags=["notes"])


def not_found():
    return HTTPException(404, "Catatan tidak ditemukan")


@router.post("", status_code=201, response_model=NoteOut)
async def create_note(body: NoteIn, user=Depends(current_user), c=Depends(get_db)):
    return await service.add(c, user["id"], body.title, body.content)


@router.get("", response_model=list[NoteOut])
async def list_notes(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user=Depends(current_user),
    c=Depends(get_db),
):
    return await service.list_mine(c, user["id"], limit, offset)


@router.get("/{note_id}", response_model=NoteOut)
async def get_note(note_id: int, user=Depends(current_user), c=Depends(get_db)):
    try:
        return await service.get(c, user["id"], note_id)
    except service.NoteNotFound:
        raise not_found()


@router.patch("/{note_id}", response_model=NoteOut)
async def update_note(
    note_id: int, body: NoteUpdate, user=Depends(current_user), c=Depends(get_db)
):
    try:
        return await service.edit(c, user["id"], note_id, body.model_dump(exclude_none=True))
    except service.NoteNotFound:
        raise not_found()


@router.delete("/{note_id}", status_code=204)
async def delete_note(note_id: int, user=Depends(current_user), c=Depends(get_db)):
    try:
        await service.remove(c, user["id"], note_id)
    except service.NoteNotFound:
        raise not_found()