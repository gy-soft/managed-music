from __future__ import annotations

import ast
import importlib.metadata
import json
import re
import subprocess
import sys
import tomllib
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from crewai import Agent, Crew, Process, Task, LLM

from config import IGNORED_DIRS, llm_config

TRACKED_EXTENSIONS = {".py"}
local_llm = LLM(**llm_config)


# ---------------------------------------------------------------------------
# 1. Extracción Determinista (Git, Fecha, Stack, Archivos, AST, Reglas, Notes)
# ---------------------------------------------------------------------------
def _run_cmd(cmd: list[str], cwd: Path) -> str:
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


def collect_deterministic_facts(project_root: Path) -> dict[str, Any]:
    root = project_root.resolve()
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    git_commit = _run_cmd(["git", "rev-parse", "--short", "HEAD"], root)
    git_branch = _run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"], root)
    git_recent_commits = _run_cmd(["git", "log", "-n", "20", "--oneline"], root)

    # Detección de archivos clave de build / lint / test / flatpak
    detected_configs = {
        name: (root / name).exists()
        for name in [
            "pyproject.toml",
            "meson.build",
            "Makefile",
            "pytest.ini",
            "ruff.toml",
            ".ruff.toml",
            "mypy.ini",
            ".pre-commit-config.yaml",
        ]
    }

    flatpak_manifests = [
        str(p.relative_to(root))
        for p in root.rglob("*")
        if p.is_file()
        and not any(part in IGNORED_DIRS for part in p.parts)
        and (
            "flatpak" in p.name.lower()
            or re.search(r"org\.[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+\.(json|ya?ml)$", p.name)
        )
    ]

    # Parseo de pyproject.toml
    pyproject_data: dict[str, Any] = {}
    if detected_configs["pyproject.toml"]:
        try:
            pyproject_data = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
        except Exception as exc:
            pyproject_data = {"parse_error": str(exc)}

    # Versiones instaladas en el entorno Python
    tracked_pkgs = [
        "PyGObject",
        "pygobject",
        "pycairo",
        "ruff",
        "mypy",
        "pytest",
        "meson",
        "ninja",
        "crewai",
    ]
    installed_versions: dict[str, str] = {}
    for pkg in tracked_pkgs:
        try:
            installed_versions[pkg] = importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:
            continue

    # Extracto de meson.build y Flatpak
    meson_excerpt = ""
    if detected_configs["meson.build"]:
        meson_excerpt = (root / "meson.build").read_text(encoding="utf-8", errors="replace")[:2500]

    flatpak_excerpt = ""
    if flatpak_manifests:
        fp_path = root / flatpak_manifests[0]
        flatpak_excerpt = fp_path.read_text(encoding="utf-8", errors="replace")[:2000]

    # Escaneo de archivos, AST, grafo de imports, subsistemas y comentarios marcados
    files_inventory: list[dict[str, Any]] = []
    subsystems: dict[str, list[str]] = defaultdict(list)
    import_graph: dict[str, list[str]] = {}
    marked_comments: list[dict[str, Any]] = []

    for path in sorted(root.rglob("*")):
        if not path.is_file() or any(part in IGNORED_DIRS for part in path.parts):
            continue

        rel = path.relative_to(root)
        rel_str = str(rel)
        top_dir = rel.parts[0] if len(rel.parts) > 1 else "."

        if path.suffix in TRACKED_EXTENSIONS:
            subsystems[top_dir].append(rel_str)

        # Buscar # NOTE:, # FIXME:, # TODO:, # HACK:, # XXX: en código fuente
        if path.suffix in {".py", ".ui", ".blp", ".meson"}:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
            for idx, line in enumerate(lines, start=1):
                if re.search(r"#\s*(NOTE|FIXME|TODO|HACK|XXX)\b", line):
                    marked_comments.append({
                        "file": rel_str,
                        "line": idx,
                        "comment": line.strip(),
                    })

        if path.suffix == ".py":
            source = path.read_text(encoding="utf-8", errors="replace")
            classes_info: list[dict[str, Any]] = []
            functions_info: list[str] = []
            imports_list: list[str] = []

            try:
                tree = ast.parse(source, filename=rel_str)
                for node in tree.body:
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            imports_list.append(alias.name)
                    elif isinstance(node, ast.ImportFrom):
                        mod = node.module or ""
                        names = ", ".join(a.name for a in node.names)
                        imports_list.append(f"from {mod} import {names}".strip())
                    elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        functions_info.append(node.name)

                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef):
                        bases = [ast.unparse(b) for b in node.bases]
                        methods = [
                            n.name
                            for n in node.body
                            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                        ]
                        classes_info.append({
                            "name": node.name,
                            "bases": bases,
                            "methods": methods,
                            "docstring": (ast.get_docstring(node) or "").splitlines()[0]
                            if ast.get_docstring(node)
                            else "",
                            "line": node.lineno,
                        })
            except SyntaxError as exc:
                classes_info.append({"syntax_error": f"Line {exc.lineno}: {exc.msg}"})

            import_graph[rel_str] = imports_list
            files_inventory.append({
                "file": rel_str,
                "subsystem": top_dir,
                "module_docstring": (ast.get_docstring(tree) or "").splitlines()[0]
                if "tree" in locals() and ast.get_docstring(tree)
                else "",
                "classes": classes_info,
                "functions": functions_info,
                "imports_count": len(imports_list),
            })
        elif path.suffix in {".ui", ".blp", ".gresource"}:
            files_inventory.append({
                "file": rel_str,
                "subsystem": top_dir,
                "type": path.suffix,
            })

    # Reglas verificables de ruff / mypy si existen en pyproject.toml
    tooling_rules: dict[str, Any] = {}
    if isinstance(pyproject_data, dict):
        tool_section = pyproject_data.get("tool", {})
        for key in ("ruff", "mypy", "pytest"):
            if key in tool_section:
                tooling_rules[key] = tool_section[key]

    return {
        "project_name": root.name,
        "root_path": str(root),
        "generated_at": now_iso,
        "git_commit": git_commit,
        "git_branch": git_branch,
        "git_recent_commits": git_recent_commits,
        "python_version": sys.version.split()[0],
        "detected_configs": detected_configs,
        "flatpak_manifests": flatpak_manifests,
        "installed_versions": installed_versions,
        "pyproject_project": pyproject_data.get("project", {}) if isinstance(pyproject_data, dict) else {},
        "meson_excerpt": meson_excerpt,
        "flatpak_excerpt": flatpak_excerpt,
        "tooling_rules": tooling_rules,
        "subsystems": dict(subsystems),
        "files_inventory": files_inventory,
        "import_graph": import_graph,
        "marked_comments": marked_comments[:60],
    }


# ---------------------------------------------------------------------------
# 2. Generación Híbrida con CrewAI (Salidas en Inglés para evitar confusión)
# ---------------------------------------------------------------------------
def generate_hybrid_sections_in_english(facts: dict[str, Any]) -> dict[str, str]:
    context_compact = json.dumps(
        {
            "project_name": facts["project_name"],
            "python_version": facts["python_version"],
            "installed_versions": facts["installed_versions"],
            "detected_configs": facts["detected_configs"],
            "flatpak_manifests": facts["flatpak_manifests"],
            "pyproject_project": facts["pyproject_project"],
            "meson_excerpt": facts["meson_excerpt"][:1200],
            "flatpak_excerpt": facts["flatpak_excerpt"][:1200],
            "tooling_rules": facts["tooling_rules"],
            "subsystems": facts["subsystems"],
            "files_inventory": facts["files_inventory"][:80],
            "import_graph": dict(list(facts["import_graph"].items())[:50]),
            "marked_comments": facts["marked_comments"],
            "git_recent_commits": facts["git_recent_commits"],
        },
        indent=2,
        ensure_ascii=False,
    )[:18000]

    analyst_agent = Agent(
        role="GTK4 Repository & Build Systems Analyst",
        goal="Extract accurate commands, file responsibilities, subsystem guides, code conventions, anti-patterns, and gotchas from AST and repo facts.",
        backstory=(
            "You analyze Python/GTK4 repositories using deterministic AST inventories, build files, "
            "linter configs, git history, and marked code comments. You strictly report facts present in the input."
        ),
        llm=local_llm,
        verbose=False,
    )

    writer_agent = Agent(
        role="Technical Documentation Engineer",
        goal="Write clean, structured Markdown sections for AGENTS.md strictly in English.",
        backstory=(
            "You produce concise, high-signal Markdown tables and bullet points in English for AI coding agents "
            "working on GTK4/Python codebases. Never invent file paths, commands, or symbols."
        ),
        llm=local_llm,
        verbose=False,
    )

    task_commands_and_files = Task(
        description=(
            "Based ONLY on the JSON context below, generate two Markdown blocks strictly in English:\n"
            "1. `### Exact Commands`: A Markdown table with columns `Action | Command | Notes` covering "
            "build, run, test, lint, format, typecheck, and regenerate docs based on detected config files "
            "(mark unknown/unconfigured commands as `TODO: verify in repo`).\n"
            "2. `### File Map`: A Markdown table with columns `Path | Responsibility | Notes` covering the key "
            "files in `files_inventory` (classes, module docstrings, file types).\n\n"
            f"CONTEXT:\n{context_compact}"
        ),
        expected_output="Two Markdown tables in English: Exact Commands and File Map.",
        agent=analyst_agent,
    )

    task_conventions_and_subsystems = Task(
        description=(
            "Based ONLY on the JSON context below, generate two Markdown blocks strictly in English:\n"
            "1. `### Code Conventions`: Bullet points covering imports, naming, declarative UI (.ui/.blp), "
            "async patterns, error handling, and prefixes derived from `tooling_rules` or code; use "
            "`TODO (manual): ...` where team policy is not verifiable from files.\n"
            "2. `### Context by Subsystem`: For each entry in `subsystems`, list what files to read and what "
            "checks/tests to run before modifying that subsystem.\n\n"
            f"CONTEXT:\n{context_compact}"
        ),
        expected_output="Two Markdown sections in English: Code Conventions and Context by Subsystem.",
        agent=writer_agent,
        context=[task_commands_and_files],
    )

    task_antipatterns_and_gotchas = Task(
        description=(
            "Based ONLY on the JSON context below, generate two Markdown blocks strictly in English:\n"
            "1. `### Anti-Patterns (Candidates)`: Explicit 'Never do this' bullets covering GTK3-to-GTK4 pitfalls, "
            "blocking I/O on main/UI thread, layer mixing, and any patterns hinted by `tooling_rules` or "
            "`git_recent_commits`. Tag inferred items with `[Candidate - Human Review Required]`.\n"
            "2. `### Known Gotchas`: Implicit constraints extracted from `marked_comments` (# NOTE, # FIXME, # TODO, "
            "# HACK) and `git_recent_commits`, plus `[Manual Slot]` placeholders for undocumented gotchas.\n\n"
            f"CONTEXT:\n{context_compact}"
        ),
        expected_output="Two Markdown sections in English: Anti-Patterns and Known Gotchas.",
        agent=writer_agent,
        context=[task_commands_and_files, task_conventions_and_subsystems],
    )

    crew = Crew(
        agents=[analyst_agent, writer_agent],
        tasks=[task_commands_and_files, task_conventions_and_subsystems, task_antipatterns_and_gotchas],
        process=Process.sequential,
        verbose=False,
    )
    crew.kickoff()

    return {
        "commands_and_files": str(task_commands_and_files.output.raw),
        "conventions_and_subsystems": str(task_conventions_and_subsystems.output.raw),
        "antipatterns_and_gotchas": str(task_antipatterns_and_gotchas.output.raw),
    }


# ---------------------------------------------------------------------------
# 3. Ensamblado Final de AGENTS.md (en Inglés)
# ---------------------------------------------------------------------------
def build_agents_md(facts: dict[str, Any], llm_sections: dict[str, str]) -> str:
    pkg_lines = (
        "\n".join(f"- `{k}`: `{v}`" for k, v in facts["installed_versions"].items())
        or "- `PyGObject` / system packages: check system environment (`TODO: verify system GTK/Adwaita versions`)"
    )
    manifests_str = (
        ", ".join(f"`{m}`" for m in facts["flatpak_manifests"])
        if facts["flatpak_manifests"]
        else "None detected"
    )
    detected_str = ", ".join(
        f"`{k}`" for k, present in facts["detected_configs"].items() if present
    ) or "None detected"

    return f"""# AGENTS.md — {facts["project_name"]}

## 1. Freshness Header
- **Generated At:** {facts["generated_at"]}
- **Git Commit:** `{facts["git_commit"]}` (branch: `{facts["git_branch"]}`)
- **Regeneration Command:** `python3 generate_agents_md.py --project .`

## 2. Stack & Versions
- **Python Runtime:** `{facts["python_version"]}`
- **Detected Build / Config Files:** {detected_str}
- **Flatpak Manifests:** {manifests_str}
- **Installed Python Packages (`importlib.metadata`):**
{pkg_lines}
- **System GTK / Libadwaita / Build / Packaging Notes:** `TODO (manual): Confirm system GTK4, libadwaita, meson, and Flatpak runtime versions.`

## 3. Exact Commands & 4. File Map
{llm_sections["commands_and_files"]}

## 5. Code Conventions & 8. Context by Subsystem
{llm_sections["conventions_and_subsystems"]}

## 6. Anti-Patterns & 9. Known Gotchas
{llm_sections["antipatterns_and_gotchas"]}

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
"""


def main() -> None:
    project_arg = sys.argv[1] if len(sys.argv) > 1 else "."
    output_arg = sys.argv[2] if len(sys.argv) > 2 else "AGENTS.md"

    root = Path(project_arg)
    facts = collect_deterministic_facts(root)
    llm_sections = generate_hybrid_sections_in_english(facts)
    markdown_out = build_agents_md(facts, llm_sections)

    out_path = Path(output_arg)
    out_path.write_text(markdown_out, encoding="utf-8")
    print(f"Generated {out_path.resolve()} (commit {facts['git_commit']})")


if __name__ == "__main__":
    main()