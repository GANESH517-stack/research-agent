"""
graph/nodes/router_node.py

Router Node — single responsibility: classify the latest user message
into an `intent` label so conditional edges know where to send state next.

Uses lightweight rule-based classification (regex/keyword matching) rather
than an LLM call, keeping the router fast, deterministic, and dependency-light.
This matches the "no giant if-else" spirit by centralizing all classification
logic in one place instead of scattering it across nodes.
"""

import re
from graph.state import GraphState


NAME_PATTERN = re.compile(r"dr\.?\s+[a-z]+", re.IGNORECASE)


def router_node(state: GraphState) -> GraphState:
    query = state.get("query", "").strip().lower()

    if not query:
        state["intent"] = "clarify"
        return state

    if query in {"exit", "quit", "bye", "goodbye"}:
        state["should_end"] = True
        state["intent"] = "clarify"
        return state

    # Confirmation answers take priority if we're awaiting one
    if state.get("pending_action") is not None and query in {
        "yes", "y", "no", "n", "save", "don't save", "do not save"
    }:
        state["intent"] = "confirm"
        return state

    if any(p in query for p in ["show another", "next one", "another result", "show more"]):
        state["intent"] = "show_another"
        return state

    if any(p in query for p in ["suggest a project", "project idea", "suggest project"]):
        state["intent"] = "suggest_project"
        return state

    if any(p in query for p in [
        "trending", "trend", "latest topic", "latest research", "emerging area",
        "recent advance", "what's new in", "whats new in"
    ]):
        state["intent"] = "trend_search"
        return state

    if any(p in query for p in ["collaborate", "collaboration", "work together", "joint project"]):
        state["intent"] = "collaboration"
        return state

    if any(p in query for p in ["missing", "gap", "not covered", "what areas are"]):
        state["intent"] = "gap_analysis"
        return state

    if any(p in query for p in ["tell me about", "details about", "detail on"]) or NAME_PATTERN.search(query):
        state["intent"] = "faculty_detail"
        return state

    if any(p in query for p in [
        "who works on", "who researches", "find professor", "find professors",
        "who in our department", "who's working on", "search", "who does research on"
    ]):
        state["intent"] = "search_faculty"
        return state

    # Fallback: if it reads like a topic query (short, no verbs we recognize), treat as search
    if len(query.split()) <= 8 and not query.endswith("?") is False:
        state["intent"] = "search_faculty"
        return state

    state["intent"] = "clarify"
    return state
