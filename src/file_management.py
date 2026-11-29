from gi.repository import Gdk, Gio, GObject, Gtk

from data.files_repo import add_cue_file, add_flac_file, add_m3u_file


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
        self.drop_label = Gtk.Label(label="Arrastra y suelta aquí")
        self.drop_label.set_size_request(200, 200)
        self.drop_label.set_tooltip_text(".flac, .m3u, .m3u8, .cue")
        
        # Create a DropTarget for files (URIs)
        drop_target = Gtk.DropTarget.new(GObject.GType.from_name("void"), Gdk.DragAction.COPY)
        drop_target.set_gtypes([Gdk.FileList, Gio.File])
        drop_target.connect("drop", self.on_drop)
        self.drop_label.add_controller(drop_target)
        self.box.append(self.drop_label)

        # Create a Button for file selection
        self.add_btn = Gtk.Button(label="Agregar...")
        self.add_btn.connect("clicked", self.on_add_button_clicked)
        self.box.append(self.add_btn)

    def on_drop(self, target, value, x, y):
        if isinstance(value, Gio.File):
            return self.handle_file(value)
        if isinstance(value, Gdk.FileList):
            return self.handle_files(value.get_files())
        return False

    def on_add_button_clicked(self, button):
        self.choose_file(button.get_root())

    def choose_file(self, parent_window):
        dialog = Gtk.FileDialog(title="Select a File")

        def on_open_finished(dialog: Gtk.FileDialog, result):
            file_list_model = dialog.open_multiple_finish(result)
            if not file_list_model:
                return
            n = file_list_model.get_n_items()
            if n == 1:
                file = file_list_model.get_item(0)
                if file:
                    self.handle_file(file)
            else:
                files = [file_list_model.get_item(i) for i in range(n)]
                files = [file for file in files if file]
                self.handle_files(files)

        dialog.open_multiple(parent_window, None, on_open_finished)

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
    
    def handle_files(self, files: list[Gio.File]):
        for file in files:
            file_path = file.get_path()
            if file_path and file_path.lower().endswith('.flac'):
                add_flac_file(file_path)
    
        self.emit("files-changed")
        return True