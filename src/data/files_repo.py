from turso import Connection, Cursor

from data.repo_common import _open_connection
from models import CueTags, Tags
from utils.music import get_cue_flac, get_sample_rate
from utils.paths import full_path
from utils.tags import extract_cue_tags, extract_flac_tags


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
