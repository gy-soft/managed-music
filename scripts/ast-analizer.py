import ast
import json

from pathlib import Path
from typing import Any

IGNORED_DIRS = {
    "__pycache__",
    ".git",
    ".vscode",
    "venv",
    ".ruff_cache",
    ".pytest_cache",
}

def _format_args(args: ast.arguments) -> list[str]:
    """Extrae nombres de argumentos de forma legible para agentes."""
    params: list[str] = []

    for arg in args.posonlyargs:
        params.append(arg.arg)
    for arg in args.args:
        params.append(arg.arg)
    if args.vararg:
        params.append(f"*{args.vararg.arg}")
    for arg in args.kwonlyargs:
        params.append(f"{arg.arg} (kw-only)")
    if args.kwarg:
        params.append(f"**{args.kwarg.arg}")

    return params

def extract_classes(file: Path) -> list[dict[str, Any]]:
    """Extrae clases, herencia, métodos y docstrings de un archivo Python."""
    source = file.read_text(encoding="utf-8", errors="replace")
    tree = ast.parse(source, filename=str(file))
    result: list[dict[str, Any]] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            bases = [ast.unparse(b) for b in node.bases]
            methods: list[dict[str, Any]] = []

            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    methods.append({
                        "name": item.name,
                        "async": isinstance(item, ast.AsyncFunctionDef),
                        "args": _format_args(item.args),
                        "docstring": ast.get_docstring(item),
                        "line": item.lineno,
                    })

            result.append({
                "file": str(file),
                "class": node.name,
                "inherit_from": bases,
                "methods": [m["name"] for m in methods],  # Compatibilidad directa con tu estructura
                "method_details": methods,
                "docstring": ast.get_docstring(node),
                "line": node.lineno,
            })

    return result

def extract_module_summary(file: Path, project_root: Path) -> dict[str, Any]:
    """Analiza un archivo completo: clases, funciones top-level e imports."""
    source = file.read_text(encoding="utf-8", errors="replace")
    tree = ast.parse(source, filename=str(file))
    rel_path = str(file.relative_to(project_root))

    imports: list[str] = []
    top_level_functions: list[dict[str, Any]] = []

    for node in tree.body:
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            names = ", ".join(alias.name for alias in node.names)
            imports.append(f"from {module} import {names}".strip())
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            top_level_functions.append({
                "name": node.name,
                "async": isinstance(node, ast.AsyncFunctionDef),
                "args": _format_args(node.args),
                "docstring": ast.get_docstring(node),
                "line": node.lineno,
            })

    classes = extract_classes(file)
    for cls in classes:
        cls["file"] = rel_path

    return {
        "file": rel_path,
        "module_docstring": ast.get_docstring(tree),
        "imports": imports,
        "classes": classes,
        "functions": top_level_functions,
    }

def analyze_project(
    project_path: str | Path,
    extra_ignored_dirs: set[str] | None = None,
) -> dict[str, Any]:
    """Recorre el proyecto y construye un mapa estructural completo."""
    root = Path(project_path).resolve()
    if not root.exists():
        raise FileNotFoundError(f"La ruta no existe: {root}")

    ignored = IGNORED_DIRS | (extra_ignored_dirs or set())
    modules: list[dict[str, Any]] = []
    all_classes: list[dict[str, Any]] = []
    parse_errors: list[dict[str, str]] = []

    for path in sorted(root.rglob("*.py")):
        if any(part in ignored for part in path.parts):
            continue

        try:
            module_data = extract_module_summary(path, root)
            modules.append(module_data)
            all_classes.extend(module_data["classes"])
        except SyntaxError as exc:
            parse_errors.append({
                "file": str(path.relative_to(root)),
                "error": f"SyntaxError en línea {exc.lineno}: {exc.msg}",
            })
        except Exception as exc:
            parse_errors.append({
                "file": str(path.relative_to(root)),
                "error": str(exc),
            })

    return {
        "project_name": root.name,
        "root_path": str(root),
        "stats": {
            "total_modules": len(modules),
            "total_classes": len(all_classes),
            "total_functions": sum(len(m["functions"]) for m in modules),
            "parse_errors": len(parse_errors),
        },
        "classes": all_classes,
        "modules": modules,
        "parse_errors": parse_errors,
    }

def build_agent_context_markdown(analysis: dict[str, Any], max_chars: int = 24000) -> str:
    """Convierte el análisis AST en un resumen Markdown compacto para LLMs/agentes."""
    lines: list[str] = [
        f"# Project Structure: {analysis['project_name']}",
        f"- **Modules analized:** {analysis['stats']['total_modules']}",
        f"- **Total classes:** {analysis['stats']['total_classes']}",
        f"- **Total functions top-level:** {analysis['stats']['total_functions']}",
        "",
        "## Clases Detected",
    ]

    for cls in analysis["classes"]:
        bases = ", ".join(cls["inherit_from"]) if cls["inherit_from"] else "object"
        methods = ", ".join(cls["methods"]) if cls["methods"] else "ninguno"
        doc = (cls["docstring"] or "").strip().splitlines()[0] if cls["docstring"] else "Sin docstring"
        lines.append(
            f"- **`{cls['class']}`** (`{cls['file']}:{cls['line']}`) "
            f"| Hereda de: `{bases}` | Métodos: `{methods}` | Resumen: {doc}"
        )

    lines.append("")
    lines.append("## Detail per Module")

    for mod in analysis["modules"]:
        lines.append(f"### `{mod['file']}`")
        if mod["module_docstring"]:
            first_line = mod["module_docstring"].strip().splitlines()[0]
            lines.append(f"- Docstring: {first_line}")
        if mod["imports"]:
            lines.append(f"- Key imports: {', '.join(f'`{i}`' for i in mod['imports'][:12])}")
        if mod["functions"]:
            fn_names = ", ".join(f"`{f['name']}({', '.join(f['args'])})`" for f in mod["functions"])
            lines.append(f"- Functions: {fn_names}")
        lines.append("")

    context_str = "\n".join(lines)
    if len(context_str) > max_chars:
        context_str = context_str[:max_chars] + "\n\n...[Contexto truncado por límite de caracteres]..."
    return context_str

if __name__ == "__main__":
    report = analyze_project(".")
    Path("project_ast_context.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    Path("project_ast_context.md").write_text(
        build_agent_context_markdown(report),
        encoding="utf-8",
    )
    print(f"Análisis completado: {report['stats']}")