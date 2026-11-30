import subprocess
import sys
from pathlib import Path
from datetime import datetime, timezone

def run_cmd(cmd: list[str], cwd: Path) -> str:
    try:
        res = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        )
        return res.stdout.strip()
    except Exception:
        return "unknown"

def get_freshness_tag(root: Path):
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    git_commit = run_cmd(["git", "rev-parse", "--short", "HEAD"], root)
    git_branch = run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"], root)
    git_recent_commits = run_cmd(["git", "log", "-n", "20", "--oneline"], root)

    return {
        "project_name": root.name,
        "root_path": str(root),
        "generated_at": now_iso,
        "git_commit": git_commit,
        "git_branch": git_branch,
        "git_recent_commits": git_recent_commits,
        "python_version": sys.version.split()[0],
    }