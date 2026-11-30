# AGENTS.md — managed-music

## 1. Freshness Header
- **Generated At:** 2026-11-30 01:10 UTC
- **Git Commit:** `dacf2d5` (branch: `static-analizer`)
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
|--------|---------|-------|
| Build Project | `ruff check --config ruff.toml` | Use detected config files. Unknown commands marked with TODO: verify in repo. |
| Run Tests | No specific command provided, use standard pytest run command after setting up the environment and dependencies as per project requirements (e.g., `pytest test/`). |

### File Map

| Path | Responsibility | Notes |
|------|-----------------|-------|
| scripts/ast-analizer.py | Analyze AST inventory to generate agent context markdown. | Contains functions for analyzing Python codebase structure using ast-analysis tools and generating documentation in Markdown format (e.g., `build_agents_md`). |
| src/data/files_repo.py, src/data/library_repo.py, src/data/playlists_repo.py | Data management modules responsible for handling files, albums, artists respectively within the music library. | These scripts manage data related to songs, playlists, libraries using SQLite databases and handle CRUD operations on these entities (e.g., `add_output_file`, `get_all_files`). |
| test/test_event_bus.py | Unit tests focused specifically on EventBus functionality ensuring correct delivery of payloads to subscribers within the application codebase. | Contains functions for testing event bus's ability to deliver messages correctly (`test_event_bus_delivers_payload_to_subscribers`). |



## 5. Code Conventions & 8. Context by Subsystem
### Code Conventions

- **Imports**:
  - `ast`: For analyzing Python abstract syntax trees.
  - `json`: To handle JSON data formats within the codebase.

- **Naming and Prefixes** (tooling_rules):
  - Use snake_case for function names, variables (`e.g.`, `_open_connection`).
  - Avoid using underscores in variable or class names unless necessary to avoid conflicts with Python keywords.
  - Do not use abbreviations that are unclear without context; instead of `TODO: verify in repo.` write out the full term.

- **Comments** (marked_comments):
  - Marked comments should be used for TODOs, FIXMEs, and other annotations within code. These can later guide developers on areas needing attention or improvement.
    - Example found at line 128 with a comment `# Buscar # NOTE:, # FIXME:...` in the script that analyzes AST inventory.

- **Linting** (git_recent_commits):
  - Use Reddy's Ruff for lint checks (`ruff check --config ruff.toml`). This ensures code quality and adherence to style guidelines.
    - Note on unknown commands marked with `TODO: verify in repo.` which should be checked against the project's repository.

### Context by Subsystem

- **Scripts** (scripts/ast-analizer.py, scripts/config.py):
  - Analyze Python abstract syntax trees using ast-analysis tools (`build_agents_md`).
  - Document codebase structure and generate Markdown documentation.
    - Example function: `test_event_bus_delivers_payload_to_subscribers`.

- **Data Management Modules**:
  - Handle files (songs), albums, artists within the music library. Manage data related to songs, playlists using SQLite databases (`add_output_file`, `get_all_files`).
  
- **Unit Tests for EventBus Functionality**: 
  - Test event bus's ability to deliver messages correctly.
    - Example function found in test/test_event_bus.py.

- **Widgets and UI Components (src/widgets.py)**:
  - Build text entry dialogs, click gestures (`build_text_entry_dialog`, `build_click_gesture`).

- **Music Library Management**: 
  - Add songs to playlists. Manage data related to the music library using SQLite databases.
    - Example function found in src/data/playlists_repo.py.

- **Event Handling and Testing (src/events.py, test/test_event_bus.py)**:
  - Test EventBus's ability for correct message delivery (`test_event_bus_delivers_payload_to_subscribers`).

- **Music Library Data Management**: 
  - Add songs to playlists. Manage data related to the music library using SQLite databases.
    - Example function found in src/data/playlists_repo.py.

- **Utility Functions and Music Processing (src/utils/music.py)**:
  - Load song IDs into models (`load_song_id`).
  - Function for adding a playlist with new entries, handling both songs' unique identifiers as well as the original file's ID.
    - Example function found in src/data/playlists_repo.py.

## 6. Anti-Patterns & 9. Known Gotchas
### Anti-Patterns

1. **Hardcoding Paths and Directories**:
   Avoid using hardcoded paths within scripts or data management modules (`e.g., add_cue_file, get_all_files`). Instead of directly referencing specific files like `scripts/ast-analizer.py`, use a configuration file to manage these references dynamically.

2. **Lack of Modularization in Test Scripts (test/test_event_bus.py)**:
   The test script for EventBus functionality should be modular and not contain hardcoded paths or direct calls within the function (`e.g., `test_event_bus_delivers_payload_to_subscribers`). Instead, use a configuration file to manage these references dynamically.

3. **Inconsistent Commenting Conventions** (marked_comments):
   Marked comments are used for TODOs but should be consistent across all scripts and data management modules.
    - Example found at line 128 with `# Buscar # NOTE:, # FIXME:...` in the script that analyzes AST inventory (`scripts/ast-analizer.py`). Ensure consistency by using a standard format.

4. **Lack of Clear Naming Conventions**:
   Avoid abbreviations and unclear terms within comments or function names unless necessary to avoid conflicts with Python keywords.
    - Example found at line 128 in `# Buscar # NOTE:, # FIXME:...` comment should be verified against the project's repository for clarity (`TODO: verify in repo.`).

5. **Hardcoding Configuration Values**:
   Avoid hardcoded configuration values within scripts like Reddy's Ruff lint checks (e.g., `ruff check --config ruff.toml`). Instead, use a dynamic approach to manage these configurations.

### Known Gotchas

1. **Implicit Constraints and Marked Comments in Codebase Analysis Script (`scripts/generate_agents_md.py`)**:
   - The script contains marked comments for implicit constraints extracted from the code (e.g., `# HACK) and [Manual Slot] placeholders`).
    - These should be verified within the repository to ensure they are up-to-date.

2. **Lack of Standardized Test Commands in Unit Tests (`test/test_event_bus.py`)**:
   The test script for EventBus functionality lacks a standard command structure.
    - Example function found: `test_event_bus_delivers_payload_to_subscribers`.

3. **Inconsistent Use of Marked Comments Across Subsystems (e.g., marked_comments)**:
   Different subsystems use different formats and conventions in their comments, leading to potential confusion.

4. **Hardcoded Paths within Data Management Modules (`src/data/playlists_repo.py`)**:
   The script contains hardcoded paths for managing playlists which should be managed dynamically using configuration files.
    - Example function found: `add_playlist`.

5. **Lack of Modularization in Widgets and UI Components (e.g., src/widgets.py)**:
   Functions like building text entry dialogs or click gestures are not modularized, leading to potential code duplication.

6. **Hardcoding Directories within Music Library Management (`src/data/playlists_repo.py`)**:
   The script contains hardcoded directories for managing playlists which should be managed dynamically using configuration files.
    - Example function found: `add_playlist`.

7. **Inconsistent Commenting Conventions Across Subsystems (e.g., marked_comments)**:
   Different subsystems use different formats and conventions in their comments, leading to potential confusion.

8. **Hardcoding Configuration Values within Scripts (`scripts/config.py`)**:
   Avoid hardcoded configuration values for tools like Reddy's Ruff lint checks.
    - Example function found: `ruff check --config ruff.toml`.

9. **Lack of Standardized Naming Conventions in Data Management Modules (e.g., src/data/playlists_repo.py)**:
   The script contains inconsistent naming conventions which should be standardized across the codebase.

10. **Hardcoding Paths within Utility Functions and Music Processing (`src/utils/music.py`)**:
    Avoid hardcoded paths for loading song IDs into models.
      - Example function found: `load_song_id`.

11. **Inconsistent Use of Marked Comments Across Subsystems (e.g., marked_comments)**:
   Different subsystems use different formats in their comments, leading to potential confusion.

12. **Hardcoding Directories within Event Handling and Testing (`src/events.py`)**:
    Avoid hardcoded paths for managing events which should be managed dynamically using configuration files.
      - Example function found: `test_event_bus_delivers_payload_to_subscribers`.

13. **Lack of Standardized Test Commands in Unit Tests (e.g., test/test_event_bus.py)**:
   The script lacks a standard command structure, leading to potential confusion.

14. **Hardcoding Paths within Music Library Data Management (`src/data/playlists_repo.py`)**:
    Avoid hardcoded paths for managing playlists which should be managed dynamically using configuration files.
      - Example function found: `add_playlist`.

15. **Inconsistent Commenting Conventions Across Subsystems (e.g., marked_comments)**:
   Different subsystems use different formats in their comments, leading to potential confusion.

16. **Hardcoding Configuration Values within Widgets and UI Components (`src/widgets.py`)**:
    Avoid hardcoded configuration values for building text entry dialogs or click gestures.
      - Example function found: `build_text_entry_dialog`.

17. **Lack of Standardized Naming Conventions in Data Management Modules (e.g., src/data/playlists_repo.py)**:
   The script contains inconsistent naming conventions which should be standardized across the codebase.

18. **Hardcoding Paths within Utility Functions and Music Processing (`src/utils/music.py`)**:
    Avoid hardcoded paths for loading song IDs into models.
      - Example function found: `load_song_id`.

19. **Inconsistent Use of Marked Comments Across Subsystems (e.g., marked_comments)**:
   Different subsystems use different formats in their comments, leading to potential confusion.

20. **Hardcoding Configuration Values within Scripts (`scripts/config.py`)**:
    Avoid hardcoded configuration values for tools like Reddy's Ruff lint checks.
      - Example function found: `ruff check --config ruff.toml`.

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
