from mutagen.flac import FLAC


class Tags:

    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            # setattr(self, 'title', value) es lo mismo que hacer self.title = value
            setattr(self, key, value)

    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, value):
        self._title = value

    @property
    def artist(self):
        return self._artist

    @artist.setter
    def artist(self, value):
        self._artist = value

    @property
    def album(self):
        return self._album

    @album.setter
    def album(self, value):
        self._album = value

    @property
    def date(self):
        return self._date

    @date.setter
    def date(self, value):
        self._date = value

    @property
    def genre(self):
        return self._genre

    @genre.setter
    def genre(self, value):
        self._genre = value

    @property
    def tracknumber(self):
        return self._tracknumber

    @tracknumber.setter
    def tracknumber(self, value):
        self._tracknumber = value

def extract_flac_tags(path: str):
    audio = FLAC(path)

    metadata = {
        "title": audio.get("TITLE", ""),
        "artist": audio.get("ARTIST", ""),
        "album": audio.get("ALBUM", ""),
        "tracknumber": audio.get("TRACKNUMBER", ""),
        "date": audio.get("DATE", ""),
        "genre": audio.get("GENRE", "")
    }

    tags = Tags(**metadata)

    return tags