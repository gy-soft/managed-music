import turso
from turso import Connection, Cursor


DB_PATH = "./library.db"

def init_db():
    conn, cur = _open_connection()

    query = """
CREATE TABLE IF NOT EXISTS input_files (
    id INTEGER PRIMARY KEY, 
    url TEXT,
    sample_rate INTEGER
)
"""
    cur.execute(query)

    query = """
CREATE TABLE IF NOT EXISTS output_files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    input_id INTEGER,
    artist TEXT, 
    album TEXT, 
    tracknumber TEXT, 
    title TEXT, 
    date TEXT, 
    genre TEXT,
    ss TEXT,
    [to] TEXT,
    FOREIGN KEY (input_id) REFERENCES input_files (id)
)
"""
    cur.execute(query)

    query = """
CREATE TABLE IF NOT EXISTS playlists (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT
)"""
    cur.execute(query)

    query = """
CREATE TABLE IF NOT EXISTS playlist_songs (
    playlist_id INTEGER,
    file_id INTEGER,
    FOREIGN KEY (playlist_id) REFERENCES playlists (id),
    FOREIGN KEY (file_id) REFERENCES output_files (id)
)"""
    cur.execute(query)

    conn.commit()
    conn.close()

def _open_connection() -> tuple[Connection, Cursor]:
    connection = turso.connect(DB_PATH)
    cursor = connection.cursor()

    return connection, cursor