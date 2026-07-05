"""
graph/nodes/faculty_detail_node.py

Faculty Detail Node — single responsibility: identify which named faculty
member the user is asking about and return their full profile.
"""

import re
from graph.state import GraphState
from utils.chroma_loader import list_all_faculty, get_full_profile

NAME_PATTERN = re.compile(r"dr\.?\s+[a-z]+", re.IGNORECASE)


def _extract_name_guess(query: str) -> str:
    match = NAME_PATTERN.search(query)
    return match.group(0) if match else ""


def faculty_detail_node(state: GraphState) -> GraphState:
    query = state.get("query", "")
    guess = _extract_name_guess(query).lower().replace("dr.", "dr").strip()

    all_faculty = list_all_faculty()
    matched = None
    for fac in all_faculty:
        surname = fac["name"].split()[-1].lower()
        if surname in query.lower() or fac["name"].lower() in query.lower():
            matched = fac
            break

    if not matched:
        state["final_action"] = (
            "I couldn't identify which faculty member you mean. "
            "Try: 'Tell me about Dr. Rao'."
        )
        state["awaiting_clarification"] = True
        return state

    profile_text = get_full_profile(matched["name"])
    state["selected_faculty"] = matched["name"]
    state["faculty_profile"] = profile_text
    state["final_action"] = profile_text if profile_text else f"Found {matched['name']} but couldn't load full profile."
    return state
