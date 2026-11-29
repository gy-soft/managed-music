from data.repo_common import _open_connection


def get_all_files():
    conn, cur = _open_connection()

    query = """
SELECT id, input_id, artist, album, title, tracknumber, genre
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
    albumes_limpios = [row[0] for row in rows if row[0]]

    return albumes_limpios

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
