import libsql_client
from . import config

SCHEMAS: list[str] = []
_ready = False


async def get_db():
    global _ready
    async with libsql_client.create_client(
        url=config.TURSO_URL, auth_token=config.TURSO_TOKEN
    ) as c:
        if not _ready:
            for sql in SCHEMAS:
                await c.execute(sql)
            _ready = True
        yield c