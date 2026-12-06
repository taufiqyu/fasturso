from .auth import router as auth_router
from .auth import tables as auth_tables
from .notes import router as notes_router
from .notes import tables as notes_tables
from .ratelimit import tables as ratelimit_tables
from .users import router as users_router
from .users import tables as users_tables

ROUTERS = [auth_router.router, users_router.router, notes_router.router]
SCHEMAS = [
    *users_tables.SCHEMA,
    *auth_tables.SCHEMA,
    *ratelimit_tables.SCHEMA,
    *notes_tables.SCHEMA,
]