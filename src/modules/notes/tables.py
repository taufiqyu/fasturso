SCHEMA = [
    "CREATE TABLE IF NOT EXISTS notes ("
    "id INTEGER PRIMARY KEY AUTOINCREMENT, "
    "owner_id INTEGER NOT NULL, "
    "title TEXT NOT NULL, "
    "content TEXT NOT NULL DEFAULT '', "
    "created_at INTEGER NOT NULL, "
    "updated_at INTEGER NOT NULL)",
    "CREATE INDEX IF NOT EXISTS idx_notes_owner ON notes (owner_id, id)",
]