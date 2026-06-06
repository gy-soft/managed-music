from gi.repository import Gtk, Gdk, Gio, GObject
from library_repo import add_flac_file, add_m3u_file, add_cue_file


class FileManager(GObject.Object):
    # Definimos una señal para avisar que la base de datos ha cambiado
    __gsignals__ = {
        'files-changed': (GObject.SignalFlags.RUN_FIRST, None, ()),
    }

    def __init__(self, box: Gtk.Box):
        super().__init__()
        self.box = box
        self.setup_ui()

    def setup_ui(self):
        # Create a new Label for the drag-and-drop area
        self.drop_label = Gtk.Label(label="Drag and drop files here")
        self.drop_label.set_size_request(200, 200)
        
        # Create a DropTarget for files (URIs)
        drop_target = Gtk.DropTarget.new(Gio.File, Gdk.DragAction.COPY)
        drop_target.connect("drop", self.on_drop)
        self.drop_label.add_controller(drop_target)
        self.box.append(self.drop_label)

        # Create a Button for file selection
        self.add_btn = Gtk.Button(label="Add File...")
        self.add_btn.connect("clicked", self.on_add_button_clicked)
        self.box.append(self.add_btn)

    def on_drop(self, target, value, x, y):
        if isinstance(value, Gio.File):
            return self.handle_file(value)
        return False

    def on_add_button_clicked(self, button):
        self.choose_file(button.get_root())

    def choose_file(self, parent_window):
        dialog = Gtk.FileDialog(title="Select a File")

        def on_open_finished(dialog, result):
            try:
                file = dialog.open_finish(result)
                if file:
                    self.handle_file(file)
            except Exception:
                pass

        dialog.open(parent_window, None, on_open_finished)

    def handle_file(self, file: Gio.File):
        file_path = file.get_path()
        if file_path:
            print(f"File chosen: {file_path}")
            if file_path.lower().endswith('.flac'):
                add_flac_file(file_path)
            elif file_path.lower().endswith('.m3u') or file_path.lower().endswith('.m3u8'):
                add_m3u_file(file_path)
            elif file_path.lower().endswith('.cue'):
                add_cue_file(file_path)
            
            # Emitimos la señal en lugar de llamar directamente a la librería
            self.emit("files-changed")

            return True
        return False