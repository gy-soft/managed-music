import gi
gi.require_version('Gtk', '4.0')
from gi.repository import Gtk, Gio, GObject

from library_repo import get_albums, get_all_artist, get_all_files

class Song(GObject.Object):
    artist = GObject.Property(type=str)
    album = GObject.Property(type=str)
    title = GObject.Property(type=str)
    tracknumber = GObject.Property(type=str)
    genre = GObject.Property(type=str)

    def __init__(self, artist, album, title, tracknumber, genre):
        super().__init__()
        self.artist = artist
        self.album = album
        self.title = title
        self.tracknumber = tracknumber
        self.genre = genre

class MusicLibrary(GObject.Object):
    def __init__(self, box: Gtk.Box):
        super().__init__()
        self.box = box
        
        # 1. Almacenes de datos
        self.store = Gio.ListStore(item_type=Song)
        self.artist_strings = Gtk.StringList()
        self.album_strings = Gtk.StringList()
        
        # Variables de estado para los filtros
        self.current_artist = "Todos"
        self.current_album = "Todos"
        
        self.setup_ui()
        self.refresh_store()

    def setup_ui(self):
        # --- CONTROLES DE FILTRADO (DROPDOWNS) ---
        filter_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        
        self.artist_dropdown = Gtk.DropDown(model=self.artist_strings)
        self.artist_dropdown.connect("notify::selected-item", self.on_artist_selected)
        
        self.album_dropdown = Gtk.DropDown(model=self.album_strings)
        self.album_dropdown.connect("notify::selected-item", self.on_album_selected)
        
        filter_box.append(Gtk.Label(label="Artista:"))
        filter_box.append(self.artist_dropdown)
        filter_box.append(Gtk.Label(label="Álbum:"))
        filter_box.append(self.album_dropdown)
        
        self.box.append(filter_box)

        # --- CONFIGURACIÓN DEL FILTRO GTK4 ---
        self.song_filter = Gtk.CustomFilter.new(self.match_song)
        self.filter_model = Gtk.FilterListModel.new(self.store, self.song_filter)
        
        # El SingleSelection ahora usa el filter_model, no el store original
        selection = Gtk.SingleSelection(model=self.filter_model)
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

        trackno_col = Gtk.ColumnViewColumn.new("#", create_factory("tracknumber"))
        trackno_col.set_resizable(True)
        column_view.append_column(trackno_col)

        artist_col = Gtk.ColumnViewColumn.new("Artist", create_factory("artist"))
        artist_col.set_resizable(True)
        column_view.append_column(artist_col)

        album_col = Gtk.ColumnViewColumn.new("Album", create_factory("album"))
        album_col.set_resizable(True)
        column_view.append_column(album_col)

        title_col = Gtk.ColumnViewColumn.new("Title", create_factory("title"))
        title_col.set_resizable(True)
        column_view.append_column(title_col)

        genre_col = Gtk.ColumnViewColumn.new("Genre", create_factory("genre"))
        genre_col.set_resizable(True)
        column_view.append_column(genre_col)

        scrolled_window = Gtk.ScrolledWindow()
        scrolled_window.set_child(column_view)
        scrolled_window.set_vexpand(True)
        self.box.append(scrolled_window)

    # --- LÓGICA DE MATCH PARA EL FILTRO ---
    def match_song(self, item):
        # Si el dropdown está en "Todos", no filtramos por ese campo
        if self.current_artist != "Todos" and item.artist != self.current_artist:
            return False
        if self.current_album != "Todos" and item.album != self.current_album:
            return False
        return True

    # --- EVENTOS DE LOS DROPDOWNS ---
    def on_artist_selected(self, dropdown, pspec):
        selected = dropdown.get_selected_item()
        self.current_artist = selected.get_string() if selected else "Todos"
        
        # 1. Al cambiar artista, actualizamos la lista de álbumes
        self.update_album_dropdown()
        
        # 2. Reiniciamos el álbum seleccionado a "Todos"
        self.current_album = "Todos"
        self.album_dropdown.set_selected(0) # 0 asumiendo que "Todos" es el primer item
        
        # 3. Notificamos al filtro que debe reevaluar todo
        self.song_filter.changed(Gtk.FilterChange.DIFFERENT)

    def on_album_selected(self, dropdown, pspec):
        selected = dropdown.get_selected_item()
        self.current_album = selected.get_string() if selected else "Todos"
        
        # Solo necesitamos reevaluar el filtro
        self.song_filter.changed(Gtk.FilterChange.DIFFERENT)

    # --- CARGA Y ACTUALIZACIÓN DE DATOS ---
    def refresh_store(self):
        self.store.remove_all()
        
        # Usamos sets para extraer artistas y álbumes únicos rápidamente
        artists = set()
        
        for row in get_all_files():
            song = Song(artist=row[0], album=row[1], title=row[2], tracknumber=row[3], genre=row[4])
            self.store.append(song)

        # Poblar el dropdown de artistas
        artists = get_all_artist()
        self.artist_strings.splice(
            0,
            self.artist_strings.get_n_items(),
            ["Todos"] + sorted(list(artists))
        )
        
        self.update_album_dropdown()

    def update_album_dropdown(self):
        # 1. Determinamos el parámetro a enviar a la BD
        # Si está seleccionado "Todos", enviamos None para que traiga toda la biblioteca
        param_artist = None if self.current_artist == "Todos" else self.current_artist
        
        # 2. Consultamos directamente a SQLite
        albums = get_albums(param_artist)
        
        # 3. Actualizamos el Gtk.StringList del DropDown
        # splice borra todo lo actual y mete la nueva lista ("Todos" + los resultados)
        self.album_strings.splice(
            0, 
            self.album_strings.get_n_items(), 
            ["Todos"] + albums
        )