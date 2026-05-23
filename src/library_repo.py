import os

import turso
from turso import Connection, Cursor

from paths import cleanup_path

DB_PATH = "./library.db"

def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    
    conn, cur = _open_connection()

    cur.execute("CREATE TABLE files (id INTEGER PRIMARY KEY, url TEXT)")

    conn.commit()
    conn.close()

def add_flac_file(path: str, connection: Connection | None = None, cursor: Cursor | None = None):
    terminate_at_end = connection is None

    if connection is None or cursor is None:
        connection, cursor = _open_connection()

    cursor.execute("SELECT MAX(id) FROM files")
    max_id = cursor.fetchone()[0]
    if max_id is None:
        max_id = 0
    new_id = max_id + 1

    cursor.execute("INSERT INTO files (id, url) VALUES (?, ?)", (new_id, path))

    if terminate_at_end:
        connection.commit()
        connection.close()

def add_m3u_file(path: str):
    conn, cur = _open_connection()

    with open(path, "r", encoding="utf-8") as f:
        for inner_file in f:
            add_flac_file(cleanup_path(inner_file), conn, cur)

    conn.commit()
    conn.close()

def _open_connection() -> tuple[Connection, Cursor]:
    connection = turso.connect("./library.db")
    cursor = connection.cursor()

    return connection, cursor
