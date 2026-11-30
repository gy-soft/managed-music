from crewai import LLM

IGNORED_DIRS = {
    "__pycache__",
    ".git",
    ".vscode",
    "venv",
    ".ruff_cache",
    ".pytest_cache",
}

def base_llm():
    return LLM(
        model="ollama/qwen2.5-coder",
        base_url="http://localhost:11434",
        temperature=0.1,
    )