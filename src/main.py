import sys
import gi
gi.require_version('Gtk', '4.0')
from gi.repository import Gtk

from library_repo import init_db
from music_library import MusicLibrary
from file_management import add_drop_target, add_file_chooser


def on_activate(app):
    init_db()
    win = Gtk.ApplicationWindow(application=app)

    paned = Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL)
    win.set_child(paned)

    # Create a new Box to hold the drag-and-drop area and button
    box1 = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
    paned.set_start_child(box1)

    add_drop_target(box1)
    add_file_chooser(box1)

    box2 = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
    paned.set_end_child(box2)

    music_library = MusicLibrary(box2)

    win.present()
    

app = Gtk.Application(application_id="org.gtk.example")
app.connect("activate", on_activate)
sys.exit(app.run(sys.argv))