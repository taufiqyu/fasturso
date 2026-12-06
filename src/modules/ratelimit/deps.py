from fastapi import Depends, HTTPException, Request
from ...core.db import get_db
from . import service


def client_ip(request: Request) -> str:
    fwd = request.headers.get("x-forwarded-for", "")
    return fwd.split(",")[0].strip() or (request.client.host if request.client else "unknown")


async def enforce(c, key: str, max_hits: int, window: int):
    try:
        await service.check(c, key, max_hits, window)
    except service.TooManyRequests as e:
        raise HTTPException(
            429,
            "Terlalu banyak percobaan, coba lagi nanti",
            headers={"Retry-After": str(e.retry_after)},
        )


def limit(scope: str, max_hits: int, window: int):
    async def dep(request: Request, c=Depends(get_db)):
        await enforce(c, f"{scope}:{client_ip(request)}", max_hits, window)

    return dep