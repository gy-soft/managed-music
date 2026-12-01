# ARCHITECTURE.md

## 1. System Overview

The `managed-music` application is a modular, event-driven GTK4 desktop application designed to manage music metadata and playlists. It follows a clean separation of concerns, with distinct layers for user interface (UI), data management, and utility functions. The architecture is built upon GTK4's object model and signal-based event system, enabling responsive, real-time interactions between user actions and backend data.

At the core, the application initializes through a single entry point (`src/main.py`) that launches a `Gtk.Application` instance. This entry point orchestrates the setup of key components—file management, music library, and playlist management—while establishing communication via an `EventBus`. The system operates on a publish-subscribe model, allowing components to react to events without direct dependencies, promoting maintainability and scalability.

User interactions—such as file drops, clicks, and right-click gestures—are captured by GTK4 widgets and routed to appropriate handler methods. These handlers trigger backend operations (e.g., file ingestion, metadata parsing, playlist creation), which update internal data models. The changes are then propagated to the UI through synchronized refresh operations, ensuring real-time consistency between the user interface and persistent data.

This architecture supports extensibility, testability, and responsiveness, making it well-suited for a desktop music management tool with a rich user experience.

---

## 2. Component & Module Map

| Module | Directory | Primary Responsibility | Key Dependencies |
|-------|----------|------------------------|------------------|
| `src/main.py` | `src/main.py` | Application lifecycle and entry point. Initializes the GTK4 app, sets up core services, and launches the UI. | `Gtk.Application`, `EventBus`, `FileManager`, `MusicLibrary`, `PlaylistManager` |
| `src/file_management.py` | `src/file_management.py` | Handles file input operations (drag-and-drop, file selection). Manages file ingestion and metadata extraction. | `data/files_repo`, `EventBus`, `widgets` |
| `src/music_library.py` | `src/music_library.py` | Provides a tree-based UI for displaying and interacting with music metadata (artists, albums, songs). | `data/library_repo`, `models`, `widgets`, `EventBus` |
| `src/playlist_manager.py` | `src/playlist_manager.py` | Manages playlist operations (creation, deletion, song addition). Provides UI controls and list view. | `data/playlists_repo`, `widgets`, `EventBus` |
| `src/data/repo_common.py` | `src/data/repo_common.py` | Provides shared database initialization and connection logic. Used by all data repositories. | `turso` (database) |
| `src/data/files_repo.py` | `src/data/files_repo.py` | Manages file ingestion and metadata extraction from FLAC, M3U, and CUE files. | `utils/music`, `utils/tags`, `models` |
| `src/data/library_repo.py` | `src/data/library_repo.py` | Manages relationships between artists, albums, and songs. Provides CRUD operations for metadata. | `data/repo_common` |
| `src/data/playlists_repo.py` | `src/data/playlists_repo.py` | Manages playlist operations (add, delete, add song). Provides backend logic for playlist management. | `data/repo_common` |
| `src/models.py` | `src/models.py` | Defines core data models (e.g., `Song`, `Tags`, `CueTags`) used across the application. | `GObject.Object` |
| `src/utils/music.py` | `src/utils/music.py` | Extracts audio metadata (e.g., sample rate) using `ffmpeg` and `os`. | `ffmpeg`, `os` |
| `src/utils/paths.py` | `src/utils/paths.py` | Handles path manipulation (e.g., full path resolution, path cleaning). | `os` |
| `src/utils/tags.py` | `src/utils/tags.py` | Parses audio file tags (FLAC, CUE) using `mutagen.flac`. | `mutagen.flac` |
| `src/events.py` | `src/events.py` | Implements an `EventBus` class for decoupled communication between components. | All modules (used for inter-module signaling) |

---

## 3. Widget & Class Hierarchy

The UI is structured as a hierarchical widget tree, built upon GTK4 components and organized into logical views. The hierarchy reflects both user interaction patterns and component responsibilities.

```
Application Window (Gtk.ApplicationWindow or Adw.ApplicationWindow)
│
├── File Input Area
│   └── Drop Target (GtkDropTarget)
│       └── File Input Button (GtkButton)
│
├── Music Library View
│   └── Tree View (GtkTreeView)
│       ├── Artist Rows (GtkTreeRow)
│       │   ├── Click → on_artist_clicked / on_artist_double_clicked
│       │   └── Right-Click → on_right_click / artist_gesture_handler
│       ├── Album Rows (GtkTreeRow)
│       │   ├── Click → on_album_clicked / on_album_double_clicked
│       │   └── Right-Click → album_gesture_handler
│       └── Row Activation → on_row_activated
│
└── Playlist Manager View
    └── Playlist List (GtkListStore or GtkScrolledWindow)
        ├── Add Playlist Button (GtkButton)
        │   └── Click → on_add_button_clicked
        └── Subscriptions Button (GtkButton)
            └── Click → on_subs_button_clicked
```

**Inheritance Chain**:
- All core components inherit from `GObject.Object`, the base class for GTK4 components.
- `FileManager`, `MusicLibrary`, and `PlaylistManager` are all subclasses of `GObject.Object`, enabling signal emission and event handling.
- The `EventBus` is implemented as a plain Python `object` with custom signal methods (`subscribe`, `publish`, `unsubscribe`), leveraging Python's object model for decoupled communication.

**UI Composition**:
- The top-level window contains three primary views: file input, music library, and playlist manager.
- Each view is managed by a dedicated component that owns its widget tree and handles user interactions.
- Widgets are connected to handler methods via GTK4 signal bindings (e.g., `clicked`, `drop`, `pressed`, `activate`).
- Dialogs (e.g., input, confirmation) are built using utility functions in `widgets.py` and bound to response handlers.

---

## 4. GTK4 Signals, Actions & Event Flow

### Signal Table

| Emitter | Signal | Handler | Purpose |
|--------|--------|--------|--------|
| `FileManager` | `on_drop` | `on_drop()` | Processes file drop events and extracts metadata. |
| `FileManager` | `on_add_button_clicked` | `on_add_button_clicked()` | Handles "Add File" button click. |
| `MusicLibrary` | `on_artist_clicked` | `on_artist_clicked()` | Responds to artist row click. |
| `MusicLibrary` | `on_artist_double_clicked` | `on_artist_double_clicked()` | Handles double-click on artist row (e.g., edit). |
| `MusicLibrary` | `on_album_clicked` | `on_album_clicked()` | Responds to album row click. |
| `MusicLibrary` | `on_album_double_clicked` | `on_album_double_clicked()` | Handles double-click on album row. |
| `MusicLibrary` | `on_row_activated` | `on_row_activated()` | Handles row selection/activation. |
| `MusicLibrary` | `on_right_click` | `on_right_click()` | Captures right-click gesture on any row. |
| `MusicLibrary` | `artist_gesture_handler` | `artist_gesture_handler()` | Handles right-click context menu for artists. |
| `MusicLibrary` | `album_gesture_handler` | `album_gesture_handler()` | Handles right-click context menu for albums. |
| `PlaylistManager` | `on_add_button_clicked` | `on_add_button_clicked()` | Triggers new playlist creation. |
| `PlaylistManager` | `on_subs_button_clicked` | `on_subs_button_clicked()` | Triggers subscription management. |
| `PlaylistManager` | `on_response` | `on_response()` | Handles dialog confirmation (e.g., delete). |
| `FileManager` | `files-changed` | `files-changed` (emitted) | Notifies music library of file changes. |
| `MusicLibrary` | `refresh_store()` | `refresh_store()` | Updates internal data model and UI tree. |
| `PlaylistManager` | `refresh_playlists()` | `refresh_playlists()` | Updates playlist list view. |

### Mermaid Flowchart: Primary Event Loop

```mermaid
flowchart TD
    A[User Action] --> B{Widget Event}
    B -->|File Drop| C[FileManager.on_drop()]
    B -->|Button Click| D[Handler Method]
    C --> E[Extract Metadata via utils/tags.py]
    C --> F[Call files_repo.add_flac_file / add_m3u_file / add_cue_file]
    F --> G[FileManager emits 'files-changed']
    G --> H[MusicLibrary listens to 'files-changed']
    H --> I[MusicLibrary.refresh_store()]
    I --> J[Query library_repo for updated metadata]
    J --> K[Update Tree View UI]
    
    B -->|Artist/Album Click| L[MusicLibrary.on_artist_clicked() or on_album_clicked()]
    L --> M[Query library_repo for songs/artist data]
    M --> N[Update Tree View UI]
    
    B -->|Right-Click| O[MusicLibrary.on_right_click()]
    O --> P[Trigger artist_gesture_handler or album_gesture_handler()]
    P --> Q[Build Context Menu via widgets.build_click_gesture()]
    Q --> R[User selects option (e.g., edit)]
    R --> S[Call library_repo.update_album() or update_artist()]
    S --> T[MusicLibrary.refresh_store()]
    T --> U[Update Tree View UI]
    
    B -->|Add Playlist Button| V[PlaylistManager.on_add_button_clicked()]
    V --> W[Build text entry dialog via widgets.build_text_entry_dialog()]
    W --> X[User enters name and clicks OK]
    X --> Y[Dialog emits response with Gtk.ResponseType.OK]
    Y --> Z[PlaylistManager.on_response()]
    Z --> AA[Validate input and call playlists_repo.add_playlist()]
    AA --> AB[PlaylistManager.refresh_playlists()]
    AB --> AC[Query playlists_repo.get_playlists()]
    AC --> AD[Update Playlist List UI]
    
    B -->|Add Song to Playlist| AE[on_song_requested_add_to_playlist()]
    AE --> AF[Call playlists_repo.add_song_to_playlist()]
    AF --> AG[PlaylistManager.refresh_playlists()]
    AG --> AH[Update Playlist List UI]
```

---

## 5. Data & State Management

Data flows between backend services and GTK widgets through a well-defined, event-driven pipeline. The architecture ensures that state changes are synchronized between the backend database and the UI, maintaining consistency and responsiveness.

### Data Flow Path

1. **User Input**:
   - A user action (e.g., file drop, button click) is detected by a GTK4 widget.
   - The widget emits a signal (e.g., `clicked`, `drop`).

2. **Handler Execution**:
   - The signal is routed to a handler method in the responsible component (e.g., `FileManager.on_drop()`).
   - The handler performs low-level operations:
     - Validates the file.
     - Extracts metadata using `utils/tags.py` and `utils/music.py`.
     - Persists the file and metadata via `data/files_repo.add_flac_file()` or similar.

3. **Backend State Update**:
   - The backend service (e.g., `data/files_repo`, `data/library_repo`, `data/playlists_repo`) updates the database.
   - Changes are stored in the Turso database via `data/repo_common.init_db()` and `_open_connection()`.

4. **Event Propagation**:
   - The `FileManager` emits a custom GObject signal: `files-changed`.
   - This signal is listened to by `MusicLibrary.refresh_store()`.

5. **UI State Update**:
   - `MusicLibrary.refresh_store()` queries the database for updated metadata (e.g., artists, albums, songs).
   - The data is re-populated into the tree view (`GtkTreeView`), updating the UI in real time.
   - Similar refresh operations occur in `PlaylistManager.refresh_playlists()` when playlists or songs are modified.

### State Synchronization

- All UI state updates are driven by backend data queries, not direct UI manipulation.
- The `refresh_store()` method is the central function for synchronizing UI with backend state.
- The `EventBus` enables cross-component communication (e.g., file added → music library refresh), ensuring that no component is left out of state updates.

### Data Model Structure

- **`Song`** (in `models.py`): Represents a music file with attributes such as `title`, `artist`, `album`, `genre`, `track_number`.
- **`Tags`** (base class): Defines metadata tag structure.
- **`CueTags`**: A specialized tag class for parsing CUE file metadata.

This model layer provides a consistent data structure that is used by both the UI and backend services, ensuring type safety and data integrity across the application.

### Summary

The data and state management system is designed for real-time responsiveness and consistency. It follows a clear flow from user input to backend persistence and back to UI update, with all transitions mediated by signals and refresh operations. This ensures that the user sees an accurate, up-to-date view of their music library and playlists at all times.