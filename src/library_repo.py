import os

from utils.tags import extract_flac_tags
import turso
from turso import Connection, Cursor

from utils.paths import full_path

DB_PATH = "./library.db"

def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    
    conn, cur = _open_connection()

    query = """
CREATE TABLE IF NOT EXISTS input_files (
    id INTEGER PRIMARY KEY, 
    artist TEXT, 
    album TEXT, 
    tracknumber TEXT, 
    title TEXT, 
    date TEXT, 
    genre TEXT, 
    url TEXT
)
"""
    cur.execute(query)

    conn.commit()
    conn.close()

def add_flac_file(path: str, connection: Connection | None = None, cursor: Cursor | None = None):
    terminate_at_end = connection is None

    if connection is None or cursor is None:
        connection, cursor = _open_connection()

    hash_path = hash(path)

    cursor.execute("SELECT Count(1) FROM input_files WHERE ID = ?", (hash_path,))
    found = cursor.fetchone()[0] == 1
    if found:
        print(f"File already added: {path}")
        return 0

    tags = extract_flac_tags(path)
    query = """
INSERT INTO input_files (id, artist, album, tracknumber, title, date, genre, url) 
VALUES (?, ?, ?, ?, ?, ?, ?, ?)
"""
    valores = (
        hash_path,
        tags.artist,
        tags.album,
        tags.tracknumber,
        tags.title,
        tags.date,
        tags.genre,
        path
    )
    cursor.execute(query, valores)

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

def get_all_files():
    conn, cur = _open_connection()

    query = """
SELECT id, artist, album, title, tracknumber, genre
FROM input_files
ORDER BY artist, album, tracknumber COLLATE NOCASE
"""
    cur.execute(query)
    rows = cur.fetchall()

    conn.close()

    return rows

def get_all_artist():
    conn, cur = _open_connection()
    
    query = """
SELECT DISTINCT artist
FROM input_files
ORDER BY album COLLATE NOCASE
"""

    cur.execute(query)
    rows = cur.fetchall()

    conn.close()

    artistas_limpios = [row[0] for row in rows if row[0]]

    return artistas_limpios

def get_albums(artist: str | None = None):
    conn, cur = _open_connection()

    if artist:
        query = """
        SELECT DISTINCT album
        FROM input_files
        WHERE artist = ?
        ORDER BY album COLLATE NOCASE
        """
        cur.execute(query, (artist,))
    else:
        query = """
        SELECT DISTINCT album
        FROM input_files
        ORDER BY album COLLATE NOCASE
        """
        cur.execute(query)

    # Obtenemos los resultados (ej. [('After Hours',), ('Starboy',)])
    rows = cur.fetchall()
    
    conn.close()

    # Convertimos la lista de tuplas en una lista simple de strings, 
    # filtrando por si acaso hay algún álbum vacío (None o "")
    albums_limpios = [row[0] for row in rows if row[0]]

    return albums_limpios

def get_url(id: int):
    conn, cur = _open_connection()

    query = """
    SELECT url
    FROM input_files
    WHERE id = ?
    """
    cur.execute(query, (id,))
    url = cur.fetchone()[0]

    conn.close()

    return url

def _open_connection() -> tuple[Connection, Cursor]:
    connection = turso.connect("./library.db")
    cursor = connection.cursor()

    return connection, cursor
