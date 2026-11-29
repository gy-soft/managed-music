import sys

import gi

gi.require_version('Gtk', '4.0')
from gi.repository import Gtk

from data.repo_common import init_db
from events import EventBus
from file_management import FileManager
from music_library import MusicLibrary
from playlist_manager import PlaylistManager


def on_activate(app):
    init_db()
    win = Gtk.ApplicationWindow(application=app)
    win.set_title("Music Library")

    paned = Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL)
    win.set_child(paned)

    # Create a new Box to hold the drag-and-drop area and button
    box1 = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
    paned.set_start_child(box1)

    box2 = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
    paned.set_end_child(box2)

    event_bus = EventBus()
    playlist_manager = PlaylistManager(box1, event_bus)
    music_library = MusicLibrary(box2, event_bus)
    file_manager = FileManager(box1)

    # Conectamos los componentes de forma desacoplada
    file_manager.connect("files-changed", lambda _: music_library.refresh_store())

    win.present()
    

app = Gtk.Application(application_id="org.gtk.example")
app.connect("activate", on_activate)
sys.exit(app.run(sys.argv))