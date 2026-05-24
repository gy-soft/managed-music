from gi.repository import Gtk


def add_column_view(box: Gtk.Box):
    column_view = Gtk.ColumnView()

    artist_col = Gtk.ColumnViewColumn.new("Artist")
    artist_col.set_resizable(True)
    column_view.append_column(artist_col)

    album_col = Gtk.ColumnViewColumn.new("Artist")
    album_col.set_resizable(True)
    column_view.append_column(album_col)

    title_col = Gtk.ColumnViewColumn.new("Artist")
    title_col.set_resizable(True)
    column_view.append_column(title_col)

    box.append(column_view)