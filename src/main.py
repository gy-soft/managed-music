import sys
import gi
from library_repo import init_db
gi.require_version('Gtk', '4.0')
from gi.repository import Gtk

from drop_target import add_drop_target


def on_activate(app):
    init_db()
    win = Gtk.ApplicationWindow(application=app)

    # Create a new Box to hold the drag-and-drop area and button
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
    box.set_size_request(200, 200)
    win.set_child(box)

    add_drop_target(box)

    btn = Gtk.Button(label="Hello World")
    btn.connect("clicked", lambda x: win.close())
    box.append(btn)

    win.present()
    

app = Gtk.Application(application_id="org.gtk.example")
app.connect("activate", on_activate)
sys.exit(app.run(sys.argv))