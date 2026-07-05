"""
main.py

Terminal entry point for the Research Matching Chatbot.

Run with:  python main.py
"""

import os
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel

load_dotenv()

from graph.build_graph import build_graph
from utils.chroma_loader import build_or_load_collection

console = Console()


def choose_mode() -> str:
    console.print(Panel.fit("Research Matching Chatbot", style="bold cyan"))
    while True:
        choice = console.input(
            "\nSelect mode:\n  [1] Student\n  [2] Professor\n> "
        ).strip()
        if choice in {"1", "student"}:
            return "student"
        if choice in {"2", "professor"}:
            return "professor"
        console.print("[yellow]Please enter 1 or 2.[/yellow]")


def print_help(mode: str):
    if mode == "student":
        console.print(
            "[dim]Try: 'Who works on NLP?' | 'Tell me about Dr. Rao' | "
            "'Show another' | 'Suggest a project' | 'exit'[/dim]\n"
        )
    else:
        console.print(
            "[dim]Try: 'What's trending in NLP?' | 'Can Dr. Rao collaborate with Dr. Sharma?' | "
            "'What research areas are missing?' | 'Suggest collaborations' | 'exit'[/dim]\n"
        )


def main():
    console.print("[bold]Initializing ChromaDB and embedding faculty profiles...[/bold]")
    try:
        build_or_load_collection()
    except FileNotFoundError as e:
        console.print(f"[red]{e}[/red]")
        return
    console.print("[green]Vector store ready.[/green]\n")

    graph = build_graph()
    mode = choose_mode()
    print_help(mode)

    state = {
        "messages": [],
        "mode": mode,
        "retrieved_docs": [],
        "result_pointer": 0,
        "selected_faculty": None,
        "faculty_profile": None,
        "trend_results": [],
        "trend_keywords": [],
        "collaboration_result": None,
        "gap_analysis": None,
        "project_suggestion": None,
        "pending_action": None,
        "confirmation": None,
        "final_action": "",
        "awaiting_clarification": False,
        "should_end": False,
    }

    while True:
        try:
            user_input = console.input(f"[bold blue]({mode})[/bold blue] You: ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[cyan]Session ended.[/cyan]")
            break

        if not user_input:
            continue

        state["query"] = user_input
        state["messages"].append({"role": "user", "content": user_input})

        state = graph.invoke(state)

        console.print(f"[bold green]Bot:[/bold green] {state.get('final_action', '')}\n")
        state["messages"].append({"role": "assistant", "content": state.get("final_action", "")})

        if state.get("should_end"):
            break


if __name__ == "__main__":
    main()
