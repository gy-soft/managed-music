from gi.repository import GObject


class Song(GObject.Object):
    id = GObject.Property(type=GObject.TYPE_INT64)  # type: ignore
    input_id = GObject.Property(type=GObject.TYPE_INT64)  # type: ignore
    artist = GObject.Property(type=str)
    album = GObject.Property(type=str)
    title = GObject.Property(type=str)
    tracknumber = GObject.Property(type=str)
    genre = GObject.Property(type=str)

    def __init__(self, id, input_id, artist, album, title, tracknumber, genre):
        super().__init__()
        self.set_properties(id=id, input_id=input_id, artist=artist, album=album, title=title, tracknumber=tracknumber, genre=genre)

class Tags:
    def __init__(self, id=0, title="", artist="", album="", date="", genre="", tracknumber="", **kwargs):
        self.id = id
        self.title = title
        self.artist = artist
        self.album = album
        self.date = date
        self.genre = genre
        self.tracknumber = tracknumber
        
        for key, value in kwargs.items():
            setattr(self, key, value)

class CueTags(Tags):
    def __init__(self, ss="", to="", **kwargs):
        super().__init__(**kwargs)
        self.ss = ss
        self.to = to