from data.repo_common import _open_connection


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

def add_song_to_playlist(playlist_id: int, file_id: int):
    conn, cur = _open_connection()

    query = """
    INSERT INTO playlist_songs (playlist_id, file_id)
    VALUES (?, ?)
    """
    cur.execute(query, (playlist_id, file_id))

    conn.commit()
    conn.close()