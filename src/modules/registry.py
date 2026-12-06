from .auth import router as auth_router
from .users import router as users_router
from .users import tables as users_tables

ROUTERS = [auth_router.router, users_router.router]
SCHEMAS = [*users_tables.SCHEMA]