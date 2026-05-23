import os

import turso
from turso import Connection, Cursor

from paths import full_path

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

    hash_path = hash(path)

    cursor.execute("SELECT Count(1) FROM files WHERE ID = ?", (hash_path,))
    found = cursor.fetchone()[0] == 1
    if found:
        print(f"File already added: {path}")
        return 0

    cursor.execute("INSERT INTO files (id, url) VALUES (?, ?)", (hash_path, path))

    if terminate_at_end:
        print(f"1 file added: {path}")
        connection.commit()
        connection.close()

    return 1

def add_m3u_file(path: str):
    conn, cur = _open_connection()

    with open(path, "r", encoding="utf-8") as f:
        for inner_file in f:
            file_path = full_path(path, inner_file)
            add_flac_file(file_path, conn, cur)

    conn.commit()
    conn.close()

def _open_connection() -> tuple[Connection, Cursor]:
    connection = turso.connect("./library.db")
    cursor = connection.cursor()

    return connection, cursor
