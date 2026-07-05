"""
graph/nodes/project_suggestion_node.py

Project Suggestion Node — single responsibility: synthesize a concrete
project idea from faculty expertise + trending topics + gap analysis.

Student mode: grounds the suggestion in the most recently retrieved/selected
faculty member's expertise.
Professor mode: grounds it in department-wide gaps and trends.
"""

from graph.state import GraphState
from utils.chroma_loader import get_full_profile, list_all_faculty
from utils.tavily_client import search_research_trends, extract_trending_keywords


def _get_focus_faculty(state: GraphState):
    if state.get("selected_faculty"):
        return state["selected_faculty"]
    docs = state.get("retrieved_docs", [])
    pointer = state.get("result_pointer", 0)
    if docs and pointer < len(docs):
        return docs[pointer]["faculty_name"]
    all_faculty = list_all_faculty()
    return all_faculty[0]["name"] if all_faculty else None


def project_suggestion_node(state: GraphState) -> GraphState:
    focus_name = _get_focus_faculty(state)
    if not focus_name:
        state["final_action"] = "No faculty context available yet. Search for a topic first."
        return state

    profile = get_full_profile(focus_name)
    areas_line = ""
    for line in profile.splitlines():
        if line.lower().startswith("research areas:"):
            areas_line = line.split(":", 1)[1].strip()
            break

    trend_results = state.get("trend_results")
    if not trend_results:
        try:
            trend_results = search_research_trends(areas_line or "artificial intelligence")
            state["trend_results"] = trend_results
        except EnvironmentError:
            trend_results = []

    trending_keywords = state.get("trend_keywords") or extract_trending_keywords(trend_results)
    primary_area = areas_line.split(",")[0].strip() if areas_line else "AI"
    primary_trend = trending_keywords[0] if trending_keywords else "Retrieval-Augmented Generation"

    title = f"{primary_trend}-Enhanced {primary_area} System"
    description = (
        f"Combine {focus_name}'s expertise in {primary_area} with the emerging trend of "
        f"{primary_trend} to build a novel research prototype, addressing current gaps in "
        f"{', '.join(state.get('gap_analysis', {}).get('missing_topics', ['unexplored areas']))}."
    )

    result = {
        "title": title,
        "description": description,
        "based_on": {
            "faculty": focus_name,
            "faculty_area": primary_area,
            "trending_topic": primary_trend,
        },
    }
    state["project_suggestion"] = result
    state["pending_action"] = {"type": "project_suggestion", "data": result}
    state["final_action"] = (
        f"Project Suggestion:\nTitle: {title}\nDescription: {description}\n\n"
        "Do you want to save this recommendation? (yes/no)"
    )
    return state
