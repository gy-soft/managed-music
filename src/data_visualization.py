from gi.repository import Gtk, Gio, GObject
from library_repo import get_all_files

class Song(GObject.Object):
    artist = GObject.Property(type=str)
    album = GObject.Property(type=str)
    title = GObject.Property(type=str)

    def __init__(self, artist, album, title):
        super().__init__()
        self.artist = artist
        self.album = album
        self.title = title

def add_column_view(box: Gtk.Box):
    # Creamos el almacén de datos (model)
    store = Gio.ListStore(item_type=Song)
    
    # Cargamos los datos iniciales desde la DB
    for row in get_all_files():
        store.append(Song(artist=row[0], album=row[1], title=row[2]))

    # Configuramos el modelo de selección para el ColumnView
    selection = Gtk.SingleSelection(model=store)
    column_view = Gtk.ColumnView(model=selection)

    def create_factory(property_name):
        factory = Gtk.SignalListItemFactory()
        
        def on_setup(factory, list_item):
            label = Gtk.Label(xalign=0)
            list_item.set_child(label)
        
        def on_bind(factory, list_item):
            song = list_item.get_item()
            label = list_item.get_child()
            label.set_label(getattr(song, property_name) or "")
            
        factory.connect("setup", on_setup)
        factory.connect("bind", on_bind)
        return factory

    artist_col = Gtk.ColumnViewColumn.new("Artist", create_factory("artist"))
    artist_col.set_resizable(True)
    column_view.append_column(artist_col)

    album_col = Gtk.ColumnViewColumn.new("Album", create_factory("album"))
    album_col.set_resizable(True)
    column_view.append_column(album_col)

    title_col = Gtk.ColumnViewColumn.new("Title", create_factory("title"))
    title_col.set_resizable(True)
    column_view.append_column(title_col)

    box.append(column_view)