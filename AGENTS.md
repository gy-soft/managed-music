# AGENTS.md — managed-music

## 1. Freshness Header
- **Generated At:** 2026-11-30 21:39 UTC
- **Git Commit:** `0a8a32a` (branch: `static-analizer`)
- **Regeneration Command:** `python3 generate_agents_md.py --project .`

## 2. Stack & Versions
- **Python Runtime:** `3.13.5`
- **Detected Build / Config Files:** `pyproject.toml`, `pytest.ini`
- **Flatpak Manifests:** None detected
- **Installed Python Packages (`importlib.metadata`):**
- `ruff`: `0.17.6`
- `crewai`: `1.15.45`
- **System GTK / Libadwaita / Build / Packaging Notes:** `TODO (manual): Confirm system GTK4, libadwaita, meson, and Flatpak runtime versions.`

## 3. Exact Commands & 4. File Map
### Exact Commands

| Action | Command | Notes |
|-------|--------|-------|
| Build | `python -m build` | TODO: verify in repo (no build system detected) |
| Run | `python src/main.py` | Runs the application entry point |
| Test | `pytest test/` | Detected `pytest.ini`, runs tests in test directory |
| Lint | `ruff check src/ test/` | Detected `ruff` in installed versions; config in tooling rules; applies to `src` and `test` |
| Format | `ruff format src/ test/` | Detected `ruff` with formatting rules; applies to `src` and `test` directories |
| Typecheck | `mypy src/ test/` | No `mypy.ini` or `.mypy.ini` detected; not configured; TODO: verify in repo |
| Regenerate Docs | `crewai generate docs` | Detected `crewai` in installed versions; used in git history for documentation; command not explicitly defined in config; TODO: verify in repo |

### File Map

| Path | Responsibility | Notes |
|------|---------------|-------|
| src/data/files_repo.py | Manages file operations (add, handle) | Functions: add_output_file, add_output_file_cue, add_flac_file, add_m3u_file, add_cue_file; imports from turso, models, utils |
| src/data/library_repo.py | Handles library data (artist, album, URL) | Functions: get_all_files, get_all_artist, get_albums, get_url, update_artist, update_album; imports from repo_common |
| src/data/playlists_repo.py | Manages playlists (add, remove, get) | Functions: get_playlists, add_playlist, remove_playlist, add_song_to_playlist, get_playlist_songs; imports from repo_common |
| src/data/repo_common.py | Shared database operations | Functions: init_db, _open_connection; imports turso |
| src/events.py | EventBus for event handling | Class: EventBus with subscribe/unsubscribe/publish; no imports |
| src/file_management.py | UI file handling (drop, add, choose) | Class: FileManager; inherits from GObject.Object; imports from gi.repository and data.files_repo |
| src/main.py | Application entry point | Function: on_activate; imports from gi, events, file_management, music_library, playlist_manager |
| src/models.py | Defines Song, Tags, CueTags classes | Classes: Song, Tags, CueTags; inherits from GObject.Object; imports from gi.repository |
| src/music_library.py | Manages music library UI and logic | Class: MusicLibrary; methods for UI interactions and data handling; imports from gi.repository and data.library_repo |
| src/playlist_manager.py | Manages playlist UI and operations | Class: PlaylistManager; methods for playlist setup and interaction; imports from gi.repository and data.playlists_repo |
| src/utils/music.py | Extracts audio metadata (sample rate, cue) | Functions: get_sample_rate, get_cue_flac; imports os, ffmpeg |
| src/utils/paths.py | Path manipulation utilities | Functions: cleanup_path, full_path; imports pathlib.Path |
| src/utils/tags.py | Extracts metadata tags from files | Functions: extract_tag, extract_flac_tags, extract_cue_tags; imports re, mutagen.flac |
| src/widgets.py | Builds UI dialogs and gestures | Functions: build_text_entry_dialog, build_confirm_dialog, build_click_gesture; imports from gi.repository |
| test/test_event_bus.py | Tests EventBus functionality | Function: test_event_bus_delivers_payload_to_subscribers; imports from events |
| test/utils/test_tags.py | Tests tag extraction functions | Function: test_extract_cue_tags_parsing; imports from utils.tags |

## 5. Code Conventions & 8. Context by Subsystem
### Code Conventions
- Imports: Use `from gi.repository import ...` for GTK4 components; all imports must be explicitly listed in the file, with no implicit or inline imports.
- Naming: Classes and functions follow Python naming conventions (e.g., `CamelCase` for classes, `snake_case` for functions); module-level names use `snake_case` (e.g., `music_library.py`).
- Declarative UI: No `.ui` or `.blp` files detected; UI is implemented via GTK4 bindings in Python, with no external declarative UI files referenced.
- Async Patterns: No asynchronous functions or async/await patterns detected in any file; all operations appear synchronous and blocking.
- Error Handling: No explicit error handling (try/except) or logging mechanisms observed in any file; error handling is not defined in the codebase.
- Prefixes: All files follow a `src/` or `test/` prefix; modules are organized under `src/data/`, `src/utils/`, `src/models/`, etc., with consistent directory structure derived from `tooling_rules` and file responsibilities.

TODO (manual): Verify whether async patterns or error handling are intended or implemented in the codebase.

### Context by Subsystem
- **src/data/files_repo.py**:  
  - Files to read: `src/data/repo_common.py`, `src/models.py`, `src/utils/music.py`, `src/utils/paths.py`, `src/utils/tags.py`.  
  - Checks/tests to run: Ensure `add_flac_file`, `add_cue_file` functions correctly parse file metadata and paths; validate `extract_flac_tags` and `extract_cue_tags` functions with sample files.

- **src/data/library_repo.py**:  
  - Files to read: `src/data/repo_common.py`.  
  - Checks/tests to run: Verify `get_all_files`, `get_all_artist`, `get_albums`, and `update_artist`/`update_album` functions return correct data and update database state properly.

- **src/data/playlists_repo.py**:  
  - Files to read: `src/data/repo_common.py`.  
  - Checks/tests to run: Confirm `get_playlists`, `add_playlist`, `remove_playlist`, and `add_song_to_playlist` functions correctly manage playlist state and data consistency.

- **src/data/repo_common.py**:  
  - Files to read: `src/data/files_repo.py`, `src/data/library_repo.py`, `src/data/playlists_repo.py`.  
  - Checks/tests to run: Validate `init_db` and `_open_connection` functions establish and manage database connections correctly; ensure consistent DB access across subsystems.

- **src/events.py**:  
  - Files to read: `src/main.py`, `src/music_library.py`, `src/playlist_manager.py`.  
  - Checks/tests to run: Confirm `EventBus` class correctly subscribes/unsubscribes and delivers payloads to subscribers; validate event flow in UI interactions.

- **src/file_management.py**:  
  - Files to read: `src/data/files_repo.py`.  
  - Checks/tests to run: Test `on_drop`, `on_add_button_clicked`, and `choose_file` functions handle file selection and processing correctly; ensure file operations are properly routed to `files_repo`.

- **src/main.py**:  
  - Files to read: `src/events.py`, `src/file_management.py`, `src/music_library.py`, `src/playlist_manager.py`.  
  - Checks/tests to run: Validate `on_activate` function initializes all subsystems and sets up the UI correctly; ensure all components are properly instantiated and connected.

- **src/models.py**:  
  - Files to read: `src/music_library.py`, `src/playlist_manager.py`.  
  - Checks/tests to run: Confirm `Song`, `Tags`, and `CueTags` classes correctly represent metadata and are used in data handling; ensure inheritance from `GObject.Object` is properly implemented.

- **src/music_library.py**:  
  - Files to read: `src/data/library_repo.py`, `src/models.py`, `src/widgets.py`.  
  - Checks/tests to run: Verify `MusicLibrary` class methods (e.g., `on_right_click`, `on_artist_clicked`) correctly respond to user actions and update the UI; ensure data retrieval and refresh logic is consistent.

- **src/playlist_manager.py**:  
  - Files to read: `src/data/playlists_repo.py`, `src/widgets.py`.  
  - Checks/tests to run: Confirm `PlaylistManager` class correctly manages playlist operations and UI interactions; validate `on_song_requested_add_to_playlist` and `on_add_button_clicked` functions behave as expected.

- **src/utils/music.py**:  
  - Files to read: `src/utils/music.py`, `src/utils/tags.py`.  
  - Checks/tests to run: Test `get_sample_rate` and `get_cue_flac` functions with valid FLAC files; ensure metadata extraction is accurate and consistent.

- **src/utils/paths.py**:  
  - Files to read: `src/utils/paths.py`, `src/utils/music.py`.  
  - Checks/tests to run: Validate `full_path` and `cleanup_path` functions correctly normalize and sanitize file paths.

- **src/utils/tags.py**:  
  - Files to read: `src/utils/tags.py`, `src/models.py`.  
  - Checks/tests to run: Confirm `extract_tag`, `extract_flac_tags`, and `extract_cue_tags` functions correctly parse metadata from files; ensure compatibility with `mutagen.flac`.

- **src/widgets.py**:  
  - Files to read: `src/music_library.py`, `src/playlist_manager.py`.  
  - Checks/tests to run: Validate `build_text_entry_dialog`, `build_confirm_dialog`, and `build_click_gesture` functions correctly construct UI elements and respond to user input.

- **test/test_event_bus.py**:  
  - Files to read: `src/events.py`.  
  - Checks/tests to run: Confirm `test_event_bus_delivers_payload_to_subscribers` validates event delivery and subscription logic.

- **test/utils/test_tags.py**:  
  - Files to read: `src/utils/tags.py`.  
  - Checks/tests to run: Verify `test_extract_cue_tags_parsing` correctly validates parsing of cue tags from FLAC files.

## 6. Anti-Patterns & 9. Known Gotchas
### Anti-Patterns (Candidates)
- Never use blocking I/O operations (e.g., file reading, database queries) directly on the GTK4 main thread, as this will freeze the UI and cause unresponsive applications. [Candidate - Human Review Required]
- Never mix GTK3 and GTK4 components in the same codebase; the project uses GTK4 via `gi.repository`, and any legacy GTK3-style widgets or APIs must be replaced. [Candidate - Human Review Required]
- Never inherit from `GObject.Object` without properly implementing `__init__` and ensuring all methods are correctly bound to GTK4 signals and callbacks. [Candidate - Human Review Required]
- Never use inline or implicit imports (e.g., `import gi` without explicit `from gi.repository import ...`) as this violates the code convention and may cause runtime errors or undefined behavior. [Candidate - Human Review Required]
- Never call synchronous functions (e.g., `mutagen.flac` tag extraction) within event-driven UI handlers without proper error handling or fallbacks. [Candidate - Human Review Required]

### Known Gotchas
- The `EventBus` class is used across multiple subsystems but lacks explicit error handling or logging when subscribers fail to process payloads. Addittionally it does not provide a documented contract for publisher subscriber communication. [Manual Slot]
- All UI functions (e.g., `on_right_click`, `on_add_button_clicked`) are implemented without try/except blocks, making the application vulnerable to crashes from unhandled exceptions. [Manual Slot]
- The `extract_cue_tags` and `extract_flac_tags` functions rely on `mutagen.flac`, which may fail silently on malformed or unsupported files; no validation or fallback logic is present. [Manual Slot]
- No type checking is configured (e.g., `mypy`), and no error handling or logging is implemented in any file, increasing the risk of silent failures and hard-to-diagnose bugs. [Manual Slot]
- The `MusicLibrary` and `PlaylistManager` classes contain numerous UI interaction methods that may trigger blocking operations (e.g., file reading) without proper async or background threading. [Manual Slot]
- The codebase lacks explicit error handling (e.g., `try-except` blocks) in any module, which may lead to unhandled exceptions and crashes during runtime. [Manual Slot]
- All UI components are implemented directly in Python without `.ui` or `.glade` files, which increases code complexity and reduces maintainability; this pattern may become unsustainable as the UI grows. [Manual Slot]

## 7. Agent Workflow
Before returning code changes, the agent must follow these rules:
1. Read only the relevant files and subsystem context needed for the task.
2. Make minimal, scoped changes that match existing project conventions.
3. Run relevant tests, linters, and typechecks (or report why a command could not be executed).
4. Summarize modified files, assumptions, and remaining verification steps clearly.
5. **Strict Prohibitions:**
   - Never run `git push`.
   - Never run `git commit --amend` on shared/existing commits unless explicitly instructed.
   - Never rewrite git history (`git reset --hard`, `git rebase -i`, force-push).
   - `TODO (manual): Add any additional team-specific workflow constraints.`
