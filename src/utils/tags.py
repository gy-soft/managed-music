from mutagen.flac import FLAC

from models import Tags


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