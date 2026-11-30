# ARCHITECTURE.md

## System Overview
The GTK4 application architecture outlined in the provided context is designed with a clear separation of concerns. The primary entry point, located within `src/main.py`, initializes and runs the main GtkApplication instance using Libadwaita for styling consistency across platforms.

Key components include custom widgets defined possibly under `src/widgets.py` that manage UI elements; data models residing in modules like `src/models.py`; an event bus system found typically at `src/events.py`; utility functions scattered throughout various submodules (e.g., path manipulation utilities); and a central entry point orchestrating the initialization of these components.

## Component & Module Map

| Directory/Module | Responsibility |
|-------------------|----------------|
| src/main.py       | Application Entry Point: Initializes GtkApplication, sets up event connections. |
| src/widgets.py    | Defines custom widgets inheriting from GTK4 widget subclasses for UI composition. |
| src/file_management.py  | Manages file-related operations (e.g., reading/writing files). |
| src/music_library.py   | Handles music library functionalities like searching and retrieving songs, albums etc. |
| src/playlist_manager.py | Controls playlist management including adding/removing tracks from playlists. |
| src/events.py      | Central service layer for event handling using an EventBus system or similar constructs. |
| src/models.py     | Contains data models representing entities such as Songs, Albums (inheriting from GObject.Object). |

## Widget & Class Hierarchy

The widget hierarchy is not explicitly detailed in the context provided but can be inferred to consist of custom widgets that may inherit directly from Gtk.Widget or its derivatives. These could include classes like `CustomButton`, `PlaylistWidget`, etc., which would then manage their own state and UI updates.

Data models such as those found within `src/models.py` (e.g., Song, Album) likely extend GObject.Object to leverage object-oriented features provided by GLib/GObject for managing properties and signals across the application lifecycle. Custom widgets may also inherit from these data model classes if they need access to shared attributes or behaviors.

## GTK4 Signals, Actions & Event Flow

| Emitter | Signal       | Handler        | Purpose |
|----------|--------------|-----------------|---------|
| `CustomButton` (src/widgets.py)  | button_press_event | custom_button_handler() | Updates secondary widget's label with new text upon a click event. |
| PlaylistManager (src/models.py) | playlist_changed     | on_playlist_change()    | Notifies UI to refresh song list when the selected item changes in a playlist. |

**Event Flow Sequence:**

1. User clicks `CustomButton`.
2. Signal emitted (`button_press_event`).
3. Connected handler method invoked (`custom_button_handler()`).

## Data & State Management

Data flows between backend logic and GTK widgets through signals, custom GObject signals (if any), Gio.SimpleAction bindings for actions like play/pause in a music player context.

- Signals are used to propagate changes from the model layer up to UI components.
- Custom GObject signals (`__gsignals__`) can be employed by models or other backend services when they need to notify widgets of state changes without relying on direct signal connections (e.g., `PlaylistManager` notifying a playlist widget).
- Gio.SimpleAction bindings are used for actions that require user interaction, such as playing music. These bind UI elements with handler methods in the background logic.

The separation between data handling and presentation is maintained by using signals to communicate changes from models or services back down through custom widgets until they reach the appropriate handlers responsible for updating the GUI accordingly.


**Conclusion:**

This architecture document provides a high-level overview of an application built on GTK4, with Libadwaita styling. It details how components are organized into modules and directories; describes widget hierarchies that may consist of both standard Gtk.Widget subclasses as well as custom classes inheriting from them or GObject.Object for data models.

The signal table outlines the primary event-driven flows within this architecture: signals emitted by widgets upon user interaction, such as button clicks (`button_press_event`), and how these propagate through connected handler methods to update UI elements (e.g., `custom_button_handler()`).

Data management is handled via a combination of GTK4 signals for immediate state changes in the GUI components; custom GObject signals or Gio.SimpleAction bindings when more complex interactions with backend services are required. This ensures that data flows smoothly from models through widgets, maintaining separation between business logic and presentation layers.

The architecture outlined here aims to provide clarity on how an application is structured using GTK4 for desktop applications while ensuring maintainability by keeping concerns separated into distinct modules or classes within the codebase.
