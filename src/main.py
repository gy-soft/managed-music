import sys
import gi
from library_repo import init_db
gi.require_version('Gtk', '4.0')
from gi.repository import Gtk

from file_management import add_drop_target, add_file_chooser


def on_activate(app):
    init_db()
    win = Gtk.ApplicationWindow(application=app)

    # Create a new Box to hold the drag-and-drop area and button
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
    win.set_child(box)

    add_drop_target(box)
    add_file_chooser(box)

    win.present()
    

app = Gtk.Application(application_id="org.gtk.example")
app.connect("activate", on_activate)
sys.exit(app.run(sys.argv))