"""
graph/nodes/collaboration_node.py

Collaboration Node — single responsibility: compare two (or more) faculty
members' research areas and propose why/how they could collaborate.

If the user names two specific professors, compare those two.
Otherwise, scan all faculty pairs and surface the strongest match.
"""

import re
import itertools
from graph.state import GraphState
from utils.chroma_loader import list_all_faculty, get_full_profile

NAME_PATTERN = re.compile(r"dr\.?\s+[a-z]+", re.IGNORECASE)


def _get_areas(faculty_name: str) -> str:
    profile = get_full_profile(faculty_name)
    for line in profile.splitlines():
        if line.lower().startswith("research areas:"):
            return line.split(":", 1)[1].strip()
    return ""


def _find_named_faculty(query: str):
    all_faculty = list_all_faculty()
    matches = []
    for fac in all_faculty:
        surname = fac["name"].split()[-1].lower()
        if surname in query.lower():
            matches.append(fac["name"])
    return matches


def _propose_project(areas_a: str, areas_b: str) -> str:
    a_tokens = [t.strip() for t in areas_a.split(",")]
    b_tokens = [t.strip() for t in areas_b.split(",")]
    return f"{a_tokens[0]}-informed {b_tokens[0]} research initiative"


def collaboration_node(state: GraphState) -> GraphState:
    query = state.get("query", "")
    named = _find_named_faculty(query)

    if len(named) >= 2:
        fac_a, fac_b = named[0], named[1]
        areas_a, areas_b = _get_areas(fac_a), _get_areas(fac_b)
        project = _propose_project(areas_a, areas_b)
        rationale = (
            f"{fac_a}'s work in {areas_a.split(',')[0].strip()} complements "
            f"{fac_b}'s work in {areas_b.split(',')[0].strip()}, enabling a joint research direction."
        )
        result = {
            "faculty_a": fac_a, "areas_a": areas_a,
            "faculty_b": fac_b, "areas_b": areas_b,
            "suggested_project": project, "rationale": rationale,
        }
        state["collaboration_result"] = result
        state["pending_action"] = {"type": "collaboration", "data": result}
        state["final_action"] = (
            f"{fac_a} ({areas_a})\n+\n{fac_b} ({areas_b})\n\n"
            f"Possible collaboration: {project}\n\nWhy: {rationale}\n\n"
            "Do you want to save this recommendation? (yes/no)"
        )
        return state

    # No two names given -> scan all pairs, pick the best complementary match
    all_faculty = list_all_faculty()
    best_pair, best_score = None, -1
    for fac_a, fac_b in itertools.combinations(all_faculty, 2):
        areas_a = set(a.strip().lower() for a in fac_a["research_areas"].split(","))
        areas_b = set(b.strip().lower() for b in fac_b["research_areas"].split(","))
        overlap = len(areas_a & areas_b)
        complementary = len(areas_a ^ areas_b)
        score = overlap * 2 + (1 if complementary else 0)
        if score > best_score:
            best_score = score
            best_pair = (fac_a, fac_b)

    if not best_pair:
        state["final_action"] = "Not enough faculty data to suggest a collaboration."
        return state

    fac_a, fac_b = best_pair
    project = _propose_project(fac_a["research_areas"], fac_b["research_areas"])
    rationale = (
        f"{fac_a['name']}'s focus on {fac_a['research_areas'].split(',')[0].strip()} "
        f"pairs naturally with {fac_b['name']}'s focus on {fac_b['research_areas'].split(',')[0].strip()}."
    )
    result = {
        "faculty_a": fac_a["name"], "areas_a": fac_a["research_areas"],
        "faculty_b": fac_b["name"], "areas_b": fac_b["research_areas"],
        "suggested_project": project, "rationale": rationale,
    }
    state["collaboration_result"] = result
    state["pending_action"] = {"type": "collaboration", "data": result}
    state["final_action"] = (
        f"Suggested collaboration:\n{fac_a['name']} ({fac_a['research_areas']})\n+\n"
        f"{fac_b['name']} ({fac_b['research_areas']})\n\n"
        f"Possible collaboration: {project}\n\nWhy: {rationale}\n\n"
        "Do you want to save this recommendation? (yes/no)"
    )
    return state
