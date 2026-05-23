from gi.repository import Gtk, Gdk, Gio
from library_repo import add_flac_file, add_m3u_file

def add_drop_target(box: Gtk.Box):
    # Create a new Label for the drag-and-drop area
    label = Gtk.Label(label="Drag and drop FLAC files here")
    label.set_size_request(200, 200)
    
    # Create a DropTarget for files (URIs)
    drop_target = Gtk.DropTarget.new(Gio.File, Gdk.DragAction.COPY)
    drop_target.connect("drop", on_drop)
    label.add_controller(drop_target)
    
    box.append(label)

def on_drop(target, value, x, y):
    if isinstance(value, Gio.File):
        path = value.get_path()
        if path:
            print(f"File dropped: {path}")
            if path.lower().endswith('.flac'):
                add_flac_file(path)
            if path.lower().endswith('.m3u'):
                add_m3u_file(path)
            
            return True
    return False