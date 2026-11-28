# CONTINUE.md

## 1. Project Overview

This project is a music library application built with Python and the GTK framework. It provides a graphical user interface for managing music files, playlists, and metadata.

**Key Technologies Used:**
- Python 3.13 (primary language)
- GTK 4.0 (GUI framework for desktop application)
- Object-Oriented Programming principles
- Event-driven architecture for component communication

**High-Level Architecture:**
The application follows a modular architecture with distinct components:
- **UI Layer**: Built with GTK to create the graphical interface
- **Data Management Layer**: Handles database operations and file management
- **Business Logic Layer**: Manages playlists, music library, and file operations
- **Event System**: Enables communication between components through events

## 2. Getting Started

### Prerequisites
- Python 3.13 or higher
- GTK 4.0 development libraries
- pip package manager
- A modern desktop environment (Linux, macOS, or Windows with WSL)

### Installation Instructions
1. Clone the repository or download the source code
2. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Install GTK 4.0 development libraries:
   - On Ubuntu/Debian: `sudo apt-get install libgtk-4-dev`
   - On macOS: `brew install gtk+4`
   - On Windows: Install GTK from https://www.gtk.org/

### Basic Usage
The application starts with a main entry point that initializes the database, creates a window with a split pane, and sets up components for file management, playlist handling, and music library display.

### Running Tests
To run the test suite:
1. Ensure all dependencies are installed
2. Execute:
   ```bash
   pytest
   ```

## 3. Project Structure

### Main Directories and Their Purpose

**src/** - Source code directory
- **main.py**: Entry point for the application
- **data/**: Contains repository classes for data access
  - **repo_common.py**: Shared functionality for repositories
  - **library_repo.py**: Manages music library data
  - **playlists_repo.py**: Handles playlist data
  - **files_repo.py**: Manages file operations
- **widgets.py**: UI components and custom widgets
- **music_library.py**: Music library functionality
- **playlist_manager.py**: Playlist management logic
- **file_management.py**: File operations and drag-and-drop handling
- **events.py**: Event bus implementation for component communication

**test/** - Test files directory
- Contains unit and integration tests for various components

**.continue/** - Continue configuration directory
- Contains project-specific rules and documentation

**requirements.txt** - Lists all Python dependencies

**pytest.ini** - Configuration for pytest testing framework

## 4. Development Workflow

### Coding Standards
- Follow Python PEP 8 style guide
- Use descriptive variable and function names
- Maintain consistent indentation and formatting
- Use meaningful class and function names

### Testing Approach
- Unit tests for individual components
- Integration tests for component interactions
- Test coverage should be maintained at 80% minimum

### Build and Deployment Process
1. Development: Run the application with `python src/main.py`
2. Testing: Execute tests with `pytest`
3. Packaging: The application can be packaged using PyInstaller or similar tools
4. Distribution: Build a standalone executable for target platforms

### Contribution Guidelines
- Submit pull requests with clear descriptions
- Include tests for new features
- Follow the same code style and architecture patterns
- Document changes in README or relevant files

## 5. Key Concepts

**Domain-Specific Terminology:**
- **Music Library**: Collection of music files with metadata
- **Playlists**: Ordered collections of songs
- **File Management**: Handling file operations like drag-and-drop
- **Event Bus**: Centralized communication mechanism between components

**Core Abstractions:**
- Repository pattern for data access
- Event-driven architecture for component communication
- Observer pattern for UI updates

**Design Patterns Used:**
- Repository pattern (for data access)
- Observer pattern (for UI updates)
- MVC-like architecture (Model-View-Controller concepts)

## 6. Common Tasks

### Setting Up the Development Environment
1. Clone the repository
2. Create and activate a virtual environment
3. Install dependencies from requirements.txt
4. Verify GTK installation

### Running the Application
```bash
python src/main.py
```

### Adding New Features
1. Create a new file in the appropriate directory
2. Implement the functionality using the existing patterns
3. Connect it to the event system
4. Add tests for the new feature

### Debugging
1. Use print statements in the main.py and component files
2. Check event flow using event_bus logs
3. Verify database connections with init_db() calls

## 7. Troubleshooting

**Common Issues and Solutions:**

| Issue | Solution |
|------|----------|
| GTK not found | Install GTK 4.0 development libraries |
| Database initialization fails | Check database path in init_db() function |
| UI elements not appearing | Verify GTK widget creation and layout |
| Events not propagating | Check event bus connection and lambda functions |
| Missing dependencies | Install requirements from requirements.txt |

**Debugging Tips:**
- Add print statements to trace execution flow
- Use the debugger (pdb) for step-by-step execution
- Check logs in the console for error messages
- Verify that all components are properly initialized

## 8. References

- [GTK Documentation](https://www.gtk.org/)
- [Python Documentation](https://docs.python.org/)
- [PEP 8 Style Guide](https://pep8.org/)
- [Pytest Documentation](https://docs.pytest.org/)

Note: Some files like README.md, package.json, and config.py were not accessible. The project appears to be a Python-based application with minimal documentation, so this guide is based on available code structure and typical patterns for such applications.