import turso
from turso import Connection, Cursor

from models import Tags, CueTags
from utils.music import get_sample_rate, get_cue_flac
from utils.tags import extract_cue_tags, extract_flac_tags
from utils.paths import full_path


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

def add_output_file(id: int, tags: Tags, cursor: Cursor):
    query = """
INSERT INTO output_files (input_id, artist, album, tracknumber, title, date, genre)
VALUES (?, ?, ?, ?, ?, ?, ?)
"""

    valores = (
        id,
        tags.artist,
        tags.album,
        tags.tracknumber,
        tags.title,
        tags.date,
        tags.genre
    )
    cursor.execute(query, valores)

def add_output_file_cue(id: int, tags: CueTags, cursor: Cursor):
    query = """
INSERT INTO output_files (input_id, artist, album, tracknumber, title, date, genre, ss, [to])
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

    valores = (
        id,
        tags.artist,
        tags.album,
        tags.tracknumber,
        tags.title,
        tags.date,
        tags.genre,
        tags.ss,
        tags.to
    )
    cursor.execute(query, valores)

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

    sample_rate = get_sample_rate(path)

    query = """
INSERT INTO input_files (id, url, sample_rate)
VALUES (?, ?, ?)
"""
    valores = (
        hash_path,
        path,
        sample_rate
    )
    cursor.execute(query, valores)

    if terminate_at_end:
        print(f"1 file added: {path}")
        tags = extract_flac_tags(path)
        add_output_file(hash_path, tags, cursor)
        connection.commit()
        connection.close()

    return hash_path

def add_m3u_file(path: str):
    conn, cur = _open_connection()

    try:
        with open(path, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except UnicodeDecodeError:
        with open(path, "r", encoding="iso-8859-1") as f:
            lines = f.readlines()

    for inner_file in lines:
        if not inner_file.strip().startswith("#"):
            file_path = full_path(path, inner_file)
            id = add_flac_file(file_path, conn, cur)
            if id != 0:
                tags = extract_flac_tags(file_path)
                add_output_file(id, tags, cur)

    conn.commit()
    conn.close()

def add_cue_file(path: str):
    conn, cur = _open_connection()

    flac_file = get_cue_flac(path)
    flac_url = full_path(path, flac_file)
    id = add_flac_file(flac_url, conn, cur)
    if id != 0:
        tags_list = extract_cue_tags(path)
        for tags in tags_list:
            add_output_file_cue(id, tags, cur)

    conn.commit()
    conn.close()

def get_all_files():
    conn, cur = _open_connection()

    query = """
SELECT input_id, artist, album, title, tracknumber, genre
FROM output_files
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
FROM output_files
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
        FROM output_files
        WHERE artist = ?
        ORDER BY album COLLATE NOCASE
        """
        cur.execute(query, (artist,))
    else:
        query = """
        SELECT DISTINCT album
        FROM output_files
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

def update_artist(old_artist: str, new_artist: str):
    conn, cur = _open_connection()

    query = """
    UPDATE output_files
    SET artist = ?
    WHERE artist = ?
    """
    cur.execute(query, (new_artist, old_artist))

    conn.commit()
    conn.close()

def update_album(old_album: str, new_album: str):
    conn, cur = _open_connection()

    query = """
    UPDATE output_files
    SET album = ?
    WHERE album = ?
    """
    cur.execute(query, (new_album, old_album))

    conn.commit()
    conn.close()

def get_playlists():
    conn, cur = _open_connection()

    query = """
    SELECT id, name
    FROM playlists
    """
    cur.execute(query)
    rows = cur.fetchall()

    conn.close()

    return rows

def add_playlist(name: str):
    conn, cur = _open_connection()

    query = """
    INSERT INTO playlists (name)
    VALUES (?)
    """
    cur.execute(query, (name,))

    conn.commit()
    conn.close()

def remove_playlist(id: int):
    conn, cur = _open_connection()

    query = """
    DELETE FROM playlists
    WHERE id = ?
    """
    cur.execute(query, (id,))

    conn.commit()
    conn.close()

def _open_connection() -> tuple[Connection, Cursor]:
    connection = turso.connect(DB_PATH)
    cursor = connection.cursor()

    return connection, cursor
