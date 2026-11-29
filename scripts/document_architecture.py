from __future__ import annotations

import ast
import json
from pathlib import Path
from typing import Any

from crewai import Agent, Crew, LLM, Process, Task
from crewai.tools import tool

# ---------------------------------------------------------------------------
# 1. Configuración del LLM Local (Ollama)
# ---------------------------------------------------------------------------
local_llm = LLM(
    model="ollama/gemma4:e4b",
    base_url="http://localhost:11434",
    temperature=0.1,
)

# ---------------------------------------------------------------------------
# 2. Carga de artefactos AST generados previamente
# ---------------------------------------------------------------------------
AST_JSON_PATH = Path("project_ast_context.json")
AST_MD_PATH = Path("project_ast_context.md")

if not AST_JSON_PATH.exists() or not AST_MD_PATH.exists():
    raise FileNotFoundError(
        "No se encontraron 'project_ast_context.json' o 'project_ast_context.md'. "
        "Ejecuta primero el analizador AST."
    )

PROJECT_DATA: dict[str, Any] = json.loads(AST_JSON_PATH.read_text(encoding="utf-8"))
PROJECT_ROOT = Path(PROJECT_DATA["root_path"])
AST_SUMMARY_MD = AST_MD_PATH.read_text(encoding="utf-8")

# ---------------------------------------------------------------------------
# 3. Herramientas AST especializadas en GTK4 para los agentes
# ---------------------------------------------------------------------------
@tool("extract_gtk_signals_and_actions")
def extract_gtk_signals_and_actions(relative_file_path: str) -> str:
    """
    Inspects a Python file in the project using AST to extract GTK4 signal connections
    (.connect), GObject signals (__gsignals__), Gio.SimpleAction bindings, and
    Gtk.Template callbacks. Input must be a relative file path from the project root.
    """
    target = (PROJECT_ROOT / relative_file_path).resolve()
    if not target.exists() or not target.is_file():
        return f"File not found: {relative_file_path}"

    source = target.read_text(encoding="utf-8", errors="replace")
    try:
        tree = ast.parse(source, filename=str(target))
    except SyntaxError as exc:
        return f"SyntaxError in {relative_file_path}: {exc}"

    findings: list[str] = []

    for node in ast.walk(tree):
        # 1. Detectar llamadas a .connect("signal-name", handler) o .emit("signal-name")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if node.func.attr in {"connect", "connect_after", "emit", "bind_property"}:
                caller = ast.unparse(node.func.value)
                args = [ast.unparse(a) for a in node.args]
                findings.append(
                    f"Line {node.lineno}: `{caller}.{node.func.attr}({', '.join(args)})`"
                )

        # 2. Detectar decoradores @Gtk.Template.Callback o @GObject.Signal
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for dec in node.decorator_list:
                dec_str = ast.unparse(dec)
                if any(k in dec_str for k in ("Template.Callback", "Signal", "Property")):
                    findings.append(
                        f"Line {node.lineno}: Decorator `@{dec_str}` on `{node.name}()`"
                    )

        # 3. Detectar definición de __gsignals__ o __gtype_name__ en clases
        elif isinstance(node, ast.Assign):
            for target_node in node.targets:
                if isinstance(target_node, ast.Name) and target_node.id in {
                    "__gsignals__",
                    "__gtype_name__",
                    "__gproperties__",
                }:
                    findings.append(
                        f"Line {node.lineno}: `{target_node.id} = {ast.unparse(node.value)}`"
                    )

    if not findings:
        return f"No explicit GTK signal bindings or GObject metadata found in `{relative_file_path}`."

    return f"### GTK Signals & Bindings in `{relative_file_path}`\n" + "\n".join(
        f"- {item}" for item in findings
    )


@tool("inspect_module_details")
def inspect_module_details(relative_file_path: str) -> str:
    """
    Returns classes, inheritance, methods, docstrings, and imports for a specific
    module from project_ast_context.json.
    """
    for mod in PROJECT_DATA.get("modules", []):
        if mod["file"] == relative_file_path:
            return json.dumps(mod, indent=2)
    available = [m["file"] for m in PROJECT_DATA.get("modules", [])]
    return f"Module '{relative_file_path}' not found. Available modules: {available}"

# ---------------------------------------------------------------------------
# 4. Definición de Agentes (Prompts en inglés para mayor precisión en LLM local)
# ---------------------------------------------------------------------------
component_analyst = Agent(
    role="GTK4 Component & Hierarchy Analyst",
    goal="Map all Python modules, GTK4 widget subclasses, application entrypoints, and separation of concerns.",
    backstory=(
        "You are a senior Python and GTK4/Libadwaita engineer. You analyze AST metadata to "
        "identify Gtk.Application, Gtk.ApplicationWindow, composite templates, controllers, "
        "and non-UI service layers."
    ),
    tools=[inspect_module_details],
    llm=local_llm,
    verbose=True,
)

signal_specialist = Agent(
    role="GTK4 Signals & Event Flow Specialist",
    goal="Trace signal connections, custom GObject signals, Gio.Actions, and user interaction flows across modules.",
    backstory=(
        "You specialize in event-driven architectures in GTK4 and GObject. You inspect how UI "
        "widgets emit signals, which handlers process them, and how state changes propagate."
    ),
    tools=[extract_gtk_signals_and_actions, inspect_module_details],
    llm=local_llm,
    verbose=True,
)

architect_writer = Agent(
    role="GTK4 Software Architecture Documentarian",
    goal="Produce a clear, accurate, well-structured ARCHITECTURE.md file in English.",
    backstory=(
        "You are an expert technical writer for GTK4 desktop applications. You synthesize component "
        "maps and signal flows into clean Markdown documentation with ASCII/Mermaid diagrams and tables."
    ),
    llm=local_llm,
    verbose=True,
)

# ---------------------------------------------------------------------------
# 5. Definición de Tareas (Todas con instrucciones y salidas en inglés)
# ---------------------------------------------------------------------------
module_list = [m["file"] for m in PROJECT_DATA.get("modules", [])]

analyze_components_task = Task(
    description=(
        "Review the following AST structural overview of the project and inspect key modules "
        "using `inspect_module_details` as needed.\n\n"
        f"Available modules: {module_list}\n\n"
        f"--- AST OVERVIEW ---\n{AST_SUMMARY_MD[:14000]}\n--- END OVERVIEW ---\n\n"
        "Identify:\n"
        "1. Application lifecycle & entrypoints (Gtk.Application / Adw.Application).\n"
        "2. UI Components & Widget hierarchy (Windows, Dialogs, Views, Custom Widgets).\n"
        "3. Non-UI layers (Services, State/Models, Utilities, Backend workers).\n"
        "4. Responsibility boundaries between modules."
    ),
    expected_output=(
        "A structured technical breakdown in English of all architectural layers, "
        "module responsibilities, and class inheritance hierarchies."
    ),
    agent=component_analyst,
)

analyze_signals_task = Task(
    description=(
        "Using `extract_gtk_signals_and_actions`, inspect the relevant Python modules from "
        f"{module_list} to extract all `.connect()` calls, `@Gtk.Template.Callback` methods, "
        "`__gsignals__`, and `Gio.SimpleAction` bindings.\n"
        "Document:\n"
        "1. Key UI events and the handler methods bound to them.\n"
        "2. Custom GObject signals (`__gsignals__`) used for inter-component communication.\n"
        "3. End-to-end event flows (e.g., User Action -> Signal -> Handler -> State/Backend -> UI Update)."
    ),
    expected_output=(
        "A detailed catalog in English of GTK4 signals, callbacks, actions, and event-driven flows."
    ),
    agent=signal_specialist,
    context=[analyze_components_task],
)

write_architecture_task = Task(
    description=(
        "Using the component analysis and the GTK4 signal/event analysis from previous tasks, "
        "write the complete `ARCHITECTURE.md` document strictly in English.\n\n"
        "Include the following sections:\n"
        "1. **System Overview**: High-level summary of the GTK4 application architecture.\n"
        "2. **Component & Module Map**: Directory/module breakdown and responsibility table.\n"
        "3. **Widget & Class Hierarchy**: Inheritance tree and UI composition.\n"
        "4. **GTK4 Signals, Actions & Event Flow**: Signal table (`Emitter` | `Signal` | `Handler` | `Purpose`) "
        "and a Mermaid sequence or flowchart illustrating primary event loops.\n"
        "5. **Data & State Management**: How data moves between backend logic and GTK widgets.\n\n"
        "Rules:\n"
        "- Output ONLY valid Markdown content ready to be saved to ARCHITECTURE.md.\n"
        "- Do not invent classes or signals that were not found in the AST analysis."
    ),
    expected_output="Complete, publication-ready ARCHITECTURE.md content in English.",
    agent=architect_writer,
    context=[analyze_components_task, analyze_signals_task],
)

# ---------------------------------------------------------------------------
# 6. Ejecución del Crew y guardado de ARCHITECTURE.md
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    gtk_doc_crew = Crew(
        agents=[component_analyst, signal_specialist, architect_writer],
        tasks=[analyze_components_task, analyze_signals_task, write_architecture_task],
        process=Process.sequential,
        verbose=True,
    )

    result = gtk_doc_crew.kickoff()

    output_path = Path("ARCHITECTURE.md")
    output_path.write_text(str(result.raw), encoding="utf-8")
    print(f"\nArchivo generado exitosamente en: {output_path.resolve()}")