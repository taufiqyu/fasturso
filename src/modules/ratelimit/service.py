import time
from . import repository as repo


class TooManyRequests(Exception):
    def __init__(self, retry_after: int):
        self.retry_after = retry_after


async def check(c, key: str, max_hits: int, window: int):
    count, start = await repo.hit(c, key, window)
    if count > max_hits:
        raise TooManyRequests(max(1, start + window - int(time.time())))