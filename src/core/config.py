import os

TURSO_URL = os.environ["TURSO_DATABASE_URL"].replace("libsql://", "https://")
TURSO_TOKEN = os.environ["TURSO_AUTH_TOKEN"]
JWT_SECRET = os.environ["JWT_SECRET"]
TOKEN_TTL = 60 * 60 * 24 * 7