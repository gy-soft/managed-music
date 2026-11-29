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
    
    dialog.set_margin_top(10)
    dialog.set_margin_bottom(10)
    dialog.set_margin_start(10)
    dialog.set_margin_end(10)

    # Crear y configurar la entrada de texto
    entry = Gtk.Entry()
    entry.set_text(text)
    entry.set_width_chars(40)

    # Permitir que la tecla Enter active el botón de Aceptar
    entry.connect("activate", lambda _: dialog.response(Gtk.ResponseType.OK))

    dialog.get_content_area().append(entry)

    return dialog, entry

def build_confirm_dialog(parent: Gtk.Widget, title: str, text: str):
    root = parent.get_root()
    transient_for = root if isinstance(root, Gtk.Window) else None

    dialog = Gtk.MessageDialog(
        title=title,
        message_type=Gtk.MessageType.QUESTION,
        buttons=Gtk.ButtonsType.YES_NO,
        transient_for=transient_for
    )
    dialog.set_markup(text)

    return dialog


def build_click_gesture(handler):
    clicked_gesture = Gtk.GestureClick.new()
    clicked_gesture.set_button(1)
    clicked_gesture.connect("pressed", handler)

    return clicked_gesture