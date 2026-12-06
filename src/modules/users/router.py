from fastapi import APIRouter, Depends
from ..auth.deps import current_user
from .schemas import UserOut

router = APIRouter(tags=["users"])


@router.get("/me", response_model=UserOut)
async def me(user=Depends(current_user)):
    return user