import gi

gi.require_version('Gtk', '4.0')
from gi.repository import Gdk, Gio, GObject, Gtk

from data.library_repo import (
    get_albums,
    get_all_artist,
    get_all_files,
    get_url,
    update_album,
    update_artist,
)
from models import Song
from widgets import build_click_gesture, build_text_entry_dialog


class MusicLibrary(GObject.Object):
    def __init__(self, box: Gtk.Box, event_bus):
        super().__init__()
        self.box = box
        self.event_bus = event_bus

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
        # --- CONTROLES DE FILTRADO (LISTBOXES CON SCROLL) ---
        filter_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        filter_box.set_margin_bottom(10)

        def create_list_row(item):
            return Gtk.Label(label=item.get_string(), xalign=0, margin_start=6, margin_end=6)

        # Panel de Artistas
        artist_vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        artist_vbox.set_hexpand(True)
        artist_vbox.append(Gtk.Label(label="Artista:", xalign=0))

        self.artist_listbox = Gtk.ListBox()
        self.artist_listbox.bind_model(self.artist_strings, create_list_row)
        self.artist_listbox.set_activate_on_single_click(False)

        self.artist_listbox.add_controller(build_click_gesture(self.artist_gesture_handler))

        artist_scroll = Gtk.ScrolledWindow(min_content_height=150, vexpand=False)
        artist_scroll.set_child(self.artist_listbox)
        artist_vbox.append(artist_scroll)

        # Panel de Álbumes
        album_vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        album_vbox.set_hexpand(True)
        album_vbox.append(Gtk.Label(label="Álbum:", xalign=0))

        self.album_listbox = Gtk.ListBox()
        self.album_listbox.bind_model(self.album_strings, create_list_row)

        self.album_listbox.add_controller(build_click_gesture(self.album_gesture_handler))

        album_scroll = Gtk.ScrolledWindow(min_content_height=150, vexpand=False)
        album_scroll.set_child(self.album_listbox)
        album_vbox.append(album_scroll)

        filter_box.append(artist_vbox)
        filter_box.append(album_vbox)

        self.box.append(filter_box)

        # --- CONFIGURACIÓN DEL FILTRO GTK4 ---
        self.song_filter = Gtk.CustomFilter.new(self.match_song)
        self.filter_model = Gtk.FilterListModel.new(self.store, self.song_filter)

        # El SingleSelection ahora usa el filter_model, no el store original
        selection = Gtk.SingleSelection(model=self.filter_model)
        self.selection = selection
        
        column_view = Gtk.ColumnView(model=selection)
        self.column_view = column_view

        right_click_gesture = Gtk.GestureClick.new()
        right_click_gesture.set_button(3)
        right_click_gesture.connect("pressed", self.on_right_click)
        column_view.add_controller(right_click_gesture)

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
        artist_col.set_fixed_width(150)
        column_view.append_column(artist_col)

        album_col = Gtk.ColumnViewColumn.new("Album", create_factory("album"))
        album_col.set_resizable(True)
        column_view.append_column(album_col)

        title_col = Gtk.ColumnViewColumn.new("Title", create_factory("title"))
        title_col.set_resizable(True)
        title_col.set_fixed_width(150)
        column_view.append_column(title_col)

        genre_col = Gtk.ColumnViewColumn.new("Genre", create_factory("genre"))
        genre_col.set_resizable(True)
        genre_col.set_fixed_width(150)
        column_view.append_column(genre_col)

        # Usar el señal 'activate' que maneja doble-click y la tecla Enter
        column_view.connect("activate", self.on_row_activated)

        scrolled_window = Gtk.ScrolledWindow()
        scrolled_window.set_size_request(600, 400)
        scrolled_window.set_child(column_view)
        scrolled_window.set_vexpand(True)
        self.box.append(scrolled_window)

    def on_right_click(self, gesture, n_clicks, x, y):
        item = self.selection.get_selected_item()
        if not isinstance(item, Song):
            return

        popover = Gtk.Popover()
        popover.set_parent(self.column_view)
        popover.set_pointing_to(Gdk.Rectangle(x=x, y=y, width=1, height=1))
        
        btn = Gtk.Button(label="Añadir al playlist", has_frame=False)
        btn.set_halign(Gtk.Align.START)
        
        def on_add_clicked(_):
            popover.popdown()
            self.event_bus.publish("song-request-add-to-playlist", song_id=item.id)

        btn.connect("clicked", on_add_clicked)
        popover.set_child(btn)
        popover.popup()

    # --- LÓGICA DE MATCH PARA EL FILTRO ---
    def match_song(self, item):
        # Si el dropdown está en "Todos", no filtramos por ese campo
        if self.current_artist != "Todos" and item.artist != self.current_artist:
            return False
        if self.current_album != "Todos" and item.album != self.current_album:
            return False
        return True

    # --- EVENTOS DE LOS LISTBOXES ---
    def artist_gesture_handler(self, gesture, n_clicks, x, y):
        row = self.artist_listbox.get_row_at_y(y)
        if row is None:
            return

        if n_clicks == 1:
            self.on_artist_clicked(row)
        elif n_clicks == 2:
            self.on_artist_double_clicked(row)

    def on_artist_clicked(self, row: Gtk.ListBoxRow):
        selected = self.artist_strings.get_item(row.get_index())
        self.current_artist = selected.get_string() if selected else "Todos"

        # 1. Al cambiar artista, actualizamos la lista de álbumes
        self.update_album_list()

        # 2. Reiniciamos el álbum seleccionado a "Todos"
        self.current_album = "Todos"
        first_row = self.album_listbox.get_row_at_index(0)
        if first_row:
            self.album_listbox.select_row(first_row)

        # 3. Notificamos al filtro que debe reevaluar todo
        self.song_filter.changed(Gtk.FilterChange.DIFFERENT)

    def on_artist_double_clicked(self, row: Gtk.ListBoxRow):
        current_artist = self.artist_strings.get_string(row.get_index())
        if current_artist is None or current_artist == "Todos":
            return

        dialog, entry = build_text_entry_dialog(row, "Editar Artista", current_artist)

        def on_response(d, response_id):
            if response_id == Gtk.ResponseType.OK:
                # Capturar el texto en una variable
                new_name = entry.get_text().strip()
                if new_name and new_name != current_artist:
                    update_artist(current_artist, new_name)
                    self.refresh_store()
            d.destroy()

        dialog.connect("response", on_response)
        dialog.present()

    def album_gesture_handler(self, gesture, n_clicks, x, y):
        row = self.album_listbox.get_row_at_y(y)
        if row is None:
            return
        
        if n_clicks == 1:
            self.on_album_clicked(row)
        if n_clicks == 2:
            self.on_album_double_clicked(row)

    def on_album_clicked(self, row: Gtk.ListBoxRow):
        selected = self.album_strings.get_item(row.get_index())
        self.current_album = selected.get_string() if selected else "Todos"

        # Solo necesitamos reevaluar el filtro
        self.song_filter.changed(Gtk.FilterChange.DIFFERENT)

    def on_album_double_clicked(self, row: Gtk.ListBoxRow):
        current_album = self.album_strings.get_string(row.get_index())
        if current_album is None or current_album == "Todos":
            return
        
        dialog, entry = build_text_entry_dialog(row, "Editar Album", current_album)

        def on_response(d, response_id):
            if response_id == Gtk.ResponseType.OK:
                new_name = entry.get_text().strip()
                if new_name and new_name != current_album:
                    update_album(current_album, new_name)
                    self.refresh_store()
            d.destroy()

        dialog.connect("response", on_response)
        dialog.present()

    def on_row_activated(self, column_view, position):
        # Obtenemos el item directamente por su posición en el modelo
        selection = column_view.get_model()
        item = selection.get_item(position)
        if item:
            # Obtenemos la URL/ruta y abrimos con el reproductor del sistema
            url = get_url(item.input_id)
            file = Gio.File.new_for_path(url)
            Gio.AppInfo.launch_default_for_uri(file.get_uri(), None)

    # --- CARGA Y ACTUALIZACIÓN DE DATOS ---
    def refresh_store(self):
        self.store.remove_all()

        # Usamos sets para extraer artistas y álbumes únicos rápidamente
        artists = set()

        for row in get_all_files():
            song = Song(id=row[0], input_id=row[1], artist=row[2], album=row[3], title=row[4], tracknumber=row[5], genre=row[6])
            self.store.append(song)

        # Poblar el dropdown de artistas
        artists = get_all_artist()
        self.artist_strings.splice(
            0,
            self.artist_strings.get_n_items(),
            ["Todos"] + sorted(list(artists))
        )

        # Seleccionamos el primer elemento por defecto
        first_row = self.artist_listbox.get_row_at_index(0)
        if first_row:
            self.artist_listbox.select_row(first_row)

        self.update_album_list()

    def update_album_list(self):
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

        # Seleccionamos el primer elemento por defecto
        first_row = self.album_listbox.get_row_at_index(0)
        if first_row:
            self.album_listbox.select_row(first_row)