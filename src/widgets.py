import gi
gi.require_version('Gtk', '4.0')
from gi.repository import Gtk

def build_text_entry_dialog(parent: Gtk.Widget, title: str, text: str):
    root = parent.get_root()
    transient_for = root if isinstance(root, Gtk.Window) else None

    dialog = Gtk.Dialog(title=title, transient_for=transient_for, modal=True)
    dialog.add_button("Cancelar", Gtk.ResponseType.CANCEL)
    dialog.add_button("Aceptar", Gtk.ResponseType.OK)
    dialog.set_default_response(Gtk.ResponseType.OK)

    # Crear y configurar la entrada de texto
    entry = Gtk.Entry()
    entry.set_text(text)
    # Permitir que la tecla Enter active el botón de Aceptar
    entry.connect("activate", lambda _: dialog.response(Gtk.ResponseType.OK))

    dialog.get_content_area().append(entry)

    return dialog, entry

def build_click_gesture(handler):
    clicked_gesture = Gtk.GestureClick.new()
    clicked_gesture.set_button(1)
    clicked_gesture.connect("pressed", handler)

    return clicked_gesture