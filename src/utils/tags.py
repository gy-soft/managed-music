from mutagen.flac import FLAC
import re
from typing import List

from models import Tags, CueTags


def extract_tag(audio: FLAC, tag_name: str):
    value = audio.get(tag_name, "")
    
    if isinstance(value, list):
        value = value[0] if value else ""

    return str(value).strip()

def extract_flac_tags(path: str):
    audio = FLAC(path)

    metadata = {
        "title": extract_tag(audio, "TITLE"),
        "artist": extract_tag(audio, "ARTIST"),
        "album": extract_tag(audio, "ALBUM"),
        "tracknumber": extract_tag(audio, "TRACKNUMBER"),
        "date": extract_tag(audio, "DATE"),
        "genre": extract_tag(audio, "GENRE")
    }

    tags = Tags(**metadata)

    return tags

def extract_cue_tags(path: str) -> List[CueTags]:
    album_info = {"genre": "", "date": "", "album": "", "artist": ""}
    tracks_metadata = []
    current_track = None

    # Expresiones regulares para encontrar los datos sin importar los espacios
    re_genre = re.compile(r'REM GENRE\s+(.+)')
    re_date = re.compile(r'REM DATE\s+(\d+)')
    re_performer = re.compile(r'PERFORMER\s+"([^"]+)"')
    re_title = re.compile(r'TITLE\s+"([^"]+)"')
    re_track = re.compile(r'TRACK\s+(\d+)\s+AUDIO')
    re_index = re.compile(r'INDEX 01\s+(\d{2}:\d{2}:\d{2})')

    try:
        with open(path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except UnicodeDecodeError:
        with open(path, 'r', encoding='iso-8859-1') as f:
            lines = f.readlines()

    for line in lines:
        line = line.strip()

        # --- 1. Extraer datos globales del álbum ---
        if current_track is None:
            if match := re_genre.match(line):
                album_info["genre"] = match.group(1)
            elif match := re_date.match(line):
                album_info["date"] = match.group(1)
            elif match := re_performer.match(line):
                album_info["artist"] = match.group(1)
            elif match := re_title.match(line):
                album_info["album"] = match.group(1)
        
        # --- 2. Detectar inicio de una nueva canción ---
        if match := re_track.match(line):
            # Si ya estábamos procesando una pista, la guardamos
            if current_track:
                tracks_metadata.append(current_track)
            
            # Iniciamos una nueva pista heredando los datos del álbum
            current_track = {
                "tracknumber": match.group(1),
                "album": album_info["album"],
                "date": album_info["date"],
                "genre": album_info["genre"],
                "artist": album_info["artist"], # Por defecto hereda el artista del álbum
                "title": "",
                "ss": "",
                "to": ""
            }

        # --- 3. Extraer datos específicos de la canción ---
        elif current_track is not None: # Verificamos que estamos dentro de un TRACK
            if match := re_title.match(line):
                current_track["title"] = match.group(1)
            elif match := re_performer.match(line):
                # Si la canción tiene un artista diferente, lo sobrescribe
                current_track["artist"] = match.group(1)
            elif match := re_index.match(line):
                current_track["ss"] = match.group(1)

    # Guardar la última pista al terminar de leer el archivo
    if current_track:
        tracks_metadata.append(current_track)

    # Calcular el tiempo "to" (fin) basado en el "ss" de la siguiente pista
    for i in range(len(tracks_metadata) - 1):
        tracks_metadata[i]["to"] = tracks_metadata[i+1]["ss"]

    # Convertimos los diccionarios en objetos de tu clase Tags
    return [CueTags(**metadata) for metadata in tracks_metadata]