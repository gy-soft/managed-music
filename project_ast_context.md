# Project Structure: managed-music
- **Modules analized:** 17
- **Total classes:** 7
- **Total functions top-level:** 36

## Clases Detected
- **`EventBus`** (`src/events.py:1`) | Hereda de: `object` | Métodos: `__init__, subscribe, unsubscribe, publish` | Resumen: Sin docstring
- **`FileManager`** (`src/file_management.py:6`) | Hereda de: `GObject.Object` | Métodos: `__init__, setup_ui, on_drop, on_add_button_clicked, choose_file, handle_file, handle_files` | Resumen: Sin docstring
- **`Song`** (`src/models.py:4`) | Hereda de: `GObject.Object` | Métodos: `__init__` | Resumen: Sin docstring
- **`Tags`** (`src/models.py:17`) | Hereda de: `object` | Métodos: `__init__` | Resumen: Sin docstring
- **`CueTags`** (`src/models.py:30`) | Hereda de: `Tags` | Métodos: `__init__` | Resumen: Sin docstring
- **`MusicLibrary`** (`src/music_library.py:18`) | Hereda de: `GObject.Object` | Métodos: `__init__, setup_ui, on_right_click, match_song, artist_gesture_handler, on_artist_clicked, on_artist_double_clicked, album_gesture_handler, on_album_clicked, on_album_double_clicked, on_row_activated, refresh_store, update_album_list` | Resumen: Sin docstring
- **`PlaylistManager`** (`src/playlist_manager.py:12`) | Hereda de: `GObject.Object` | Métodos: `__init__, setup_ui, refresh_playlists, get_selected_playlist_id, on_song_requested_add_to_playlist, on_add_button_clicked, on_subs_button_clicked` | Resumen: Sin docstring

## Detail per Module
### `scripts/ast-analizer.py`
- Key imports: `ast`, `json`, `from pathlib import Path`, `from typing import Any`
- Functions: `_format_args(args)`, `extract_classes(file)`, `extract_module_summary(file, project_root)`, `analyze_project(project_path, extra_ignored_dirs)`, `build_agent_context_markdown(analysis, max_chars)`

### `src/data/files_repo.py`
- Key imports: `from turso import Connection, Cursor`, `from data.repo_common import _open_connection`, `from models import CueTags, Tags`, `from utils.music import get_cue_flac, get_sample_rate`, `from utils.paths import full_path`, `from utils.tags import extract_cue_tags, extract_flac_tags`
- Functions: `add_output_file(id, tags, cursor)`, `add_output_file_cue(id, tags, cursor)`, `add_flac_file(path, connection, cursor)`, `add_m3u_file(path)`, `add_cue_file(path)`

### `src/data/library_repo.py`
- Key imports: `from data.repo_common import _open_connection`
- Functions: `get_all_files()`, `get_all_artist()`, `get_albums(artist)`, `get_url(id)`, `update_artist(old_artist, new_artist)`, `update_album(old_album, new_album)`

### `src/data/playlists_repo.py`
- Key imports: `from data.repo_common import _open_connection`
- Functions: `get_playlists()`, `add_playlist(name)`, `remove_playlist(id)`, `add_song_to_playlist(playlist_id, file_id)`, `get_playlist_songs(id)`

### `src/data/repo_common.py`
- Key imports: `turso`, `from turso import Connection, Cursor`
- Functions: `init_db()`, `_open_connection()`

### `src/events.py`

### `src/file_management.py`
- Key imports: `from gi.repository import Gdk, Gio, GObject, Gtk`, `from data.files_repo import add_cue_file, add_flac_file, add_m3u_file`

### `src/main.py`
- Key imports: `sys`, `gi`, `from gi.repository import Gtk`, `from data.repo_common import init_db`, `from events import EventBus`, `from file_management import FileManager`, `from music_library import MusicLibrary`, `from playlist_manager import PlaylistManager`
- Functions: `on_activate(app)`

### `src/models.py`
- Key imports: `from gi.repository import GObject`

### `src/music_library.py`
- Key imports: `gi`, `from gi.repository import Gdk, Gio, GObject, Gtk`, `from data.library_repo import get_albums, get_all_artist, get_all_files, get_url, update_album, update_artist`, `from models import Song`, `from widgets import build_click_gesture, build_text_entry_dialog`

### `src/playlist_manager.py`
- Key imports: `from gi.repository import GObject, Gtk`, `from data.playlists_repo import add_playlist, add_song_to_playlist, get_playlists, remove_playlist`, `from widgets import build_confirm_dialog, build_text_entry_dialog`

### `src/utils/music.py`
- Key imports: `os`, `ffmpeg`
- Functions: `get_sample_rate(path)`, `get_cue_flac(path)`

### `src/utils/paths.py`
- Key imports: `from pathlib import Path`
- Functions: `cleanup_path(path)`, `full_path(m3u, flac)`

### `src/utils/tags.py`
- Key imports: `re`, `from mutagen.flac import FLAC`, `from models import CueTags, Tags`
- Functions: `extract_tag(audio, tag_name)`, `extract_flac_tags(path)`, `extract_cue_tags(path)`

### `src/widgets.py`
- Key imports: `gi`, `from gi.repository import Gtk`
- Functions: `build_text_entry_dialog(parent, title, text)`, `build_confirm_dialog(parent, title, text)`, `build_click_gesture(handler)`

### `test/test_event_bus.py`
- Key imports: `from events import EventBus`
- Functions: `test_event_bus_delivers_payload_to_subscribers()`

### `test/utils/test_tags.py`
- Key imports: `from utils.tags import extract_cue_tags`
- Functions: `test_extract_cue_tags_parsing(tmp_path)`
