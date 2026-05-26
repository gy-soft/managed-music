from gi.repository import GObject

class Song(GObject.Object):
    id = GObject.Property(type=GObject.TYPE_INT64)  # type: ignore
    artist = GObject.Property(type=str)
    album = GObject.Property(type=str)
    title = GObject.Property(type=str)
    tracknumber = GObject.Property(type=str)
    genre = GObject.Property(type=str)

    def __init__(self, id, artist, album, title, tracknumber, genre):
        super().__init__()
        self.set_properties(id=id, artist=artist, album=album, title=title, tracknumber=tracknumber, genre=genre)