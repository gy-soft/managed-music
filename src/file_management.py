from gi.repository import Gtk, Gdk, Gio
from library_repo import add_flac_file, add_m3u_file

def add_drop_target(box: Gtk.Box):
    # Create a new Label for the drag-and-drop area
    label = Gtk.Label(label="Drag and drop files here")
    label.set_size_request(200, 200)
    
    # Create a DropTarget for files (URIs)
    drop_target = Gtk.DropTarget.new(Gio.File, Gdk.DragAction.COPY)
    drop_target.connect("drop", on_drop)
    label.add_controller(drop_target)
    
    box.append(label)

def on_drop(target, value, x, y):
    if isinstance(value, Gio.File):
        return handle_file(value)
    return False

def add_file_chooser(box: Gtk.Box):
    btn = Gtk.Button(label="Add File...")
    btn.connect("clicked", lambda _: choose_file())
    box.append(btn)

def choose_file():
    dialog = Gtk.FileChooserDialog(title="Select a File",
                                   action=Gtk.FileChooserAction.OPEN)
    dialog.add_buttons("_Cancel", Gtk.ResponseType.CANCEL,
                      "_Open", Gtk.ResponseType.OK)

    def on_response(dialog, response_id):
        if response_id == Gtk.ResponseType.OK:
            file = dialog.get_file()
            if file:
                handle_file(file)
        dialog.destroy()

    dialog.connect("response", on_response)
    dialog.show()

def handle_file(file: Gio.File):
    file_path = file.get_path()

    if file_path:
        print(f"File chosen: {file_path}")
        if file_path.lower().endswith('.flac'):
            add_flac_file(file_path)
        if file_path.lower().endswith('.m3u'):
            add_m3u_file(file_path)
        
        return True
    return False