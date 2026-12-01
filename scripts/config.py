IGNORED_DIRS = {
    "__pycache__",
    ".git",
    ".vscode",
    "venv",
    ".ruff_cache",
    ".pytest_cache",
    "scripts"
}

llm_config = {
    "model":"ollama/qwen3:4b-instruct",
    "base_url":"http://localhost:11434",
    "temperature":0.1,
    "context_window_size":250000,
}
