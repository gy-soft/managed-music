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
    btn.connect("clicked", lambda b: choose_file(b.get_root()))
    box.append(btn)

def choose_file(parent_window):
    dialog = Gtk.FileDialog(title="Select a File")

    def on_open_finished(dialog, result):
        try:
            file = dialog.open_finish(result)
            if file:
                handle_file(file)
        except Exception:
            # Se lanza una excepción si el usuario cancela la selección
            pass

    dialog.open(parent_window, None, on_open_finished)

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