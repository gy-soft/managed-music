from gi.repository import Gtk, GObject

from data.playlists_repo import get_playlists, remove_playlist, add_playlist, add_song_to_playlist
from widgets import build_confirm_dialog, build_text_entry_dialog

class PlaylistManager(GObject.Object):
    def __init__(self, box: Gtk.Box, event_bus):
        super().__init__()
        self.box = box
        self.event_bus = event_bus
        self.setup_ui()
        self.event_bus.subscribe("song-request-add-to-playlist", self.on_song_requested_add_to_playlist)

    def setup_ui(self):
        self.box.append(Gtk.Label(label="<b>Playlists</b>", use_markup=True))
        self.box.append(Gtk.Separator())

        self.playlist_list = Gtk.ListBox()
        self.box.append(self.playlist_list)

        self.refresh_playlists()

        self.add_btn = Gtk.Button.new_from_icon_name("list-add-symbolic")
        self.add_btn.connect("clicked", self.on_add_button_clicked)

        self.subs_btn = Gtk.Button.new_from_icon_name("list-remove-symbolic")
        self.subs_btn.connect("clicked", self.on_subs_button_clicked)

        button_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        button_box.append(self.add_btn)
        button_box.append(self.subs_btn)

        self.box.append(button_box)
        self.box.append(Gtk.Separator())

    def refresh_playlists(self):
        # Limpiar la lista actual antes de repoblar
        while (child := self.playlist_list.get_first_child()):
            self.playlist_list.remove(child)

        self.playlist_list.append(Gtk.Label(label="Biblioteca", xalign=0, margin_start=6, margin_end=6))
        setattr(self.playlist_list.get_last_child(), "playlist_id", -1)

        # Obtener los datos y añadirlos al ListBox
        for playlist_id, name in get_playlists():
            label = Gtk.Label(label=name, xalign=0, margin_start=6, margin_end=6)
            self.playlist_list.append(label)
            # Guardamos el ID en la fila (ListBoxRow) que GTK crea automáticamente
            row = self.playlist_list.get_last_child()
            setattr(row, "playlist_id", playlist_id)

    def get_selected_playlist_id(self) -> int | None:
        selected_row = self.playlist_list.get_selected_row()
        if selected_row:
            pid = getattr(selected_row, "playlist_id", -1)
            return pid if pid != -1 else None
        return None

    def on_song_requested_add_to_playlist(self, song_id):
        playlist_id = self.get_selected_playlist_id()
        if playlist_id:
            add_song_to_playlist(playlist_id, song_id)

    def on_add_button_clicked(self, button):
        dialog, entry = build_text_entry_dialog(button, "Nueva Lista de Reproducción", "")

        def on_response(d, response_id):
            if response_id == Gtk.ResponseType.OK:
                name = entry.get_text().strip()
                if name:
                    add_playlist(name)
                    self.refresh_playlists()
            d.destroy()

        dialog.connect("response", on_response)
        dialog.present()

    def on_subs_button_clicked(self, button):
        selected_row = self.playlist_list.get_selected_row()
        if not selected_row:
            return

        dialog = build_confirm_dialog(
            button,
            "Confirmar eliminación",
            "¿Estás seguro de que quieres eliminar esta lista de reproducción?"
        )

        def on_response(dialog, response_id):
            if response_id == Gtk.ResponseType.YES:
                remove_playlist(getattr(selected_row, "playlist_id"))
                self.refresh_playlists()
            dialog.destroy()

        dialog.connect("response", on_response)
        dialog.present()