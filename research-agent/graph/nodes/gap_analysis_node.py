"""
graph/nodes/gap_analysis_node.py

Gap Analysis Node — single responsibility: compare current Tavily-sourced
trending topics against the department's aggregated faculty expertise,
and report which trending areas aren't covered by any faculty member.
"""

from graph.state import GraphState
from utils.chroma_loader import list_all_faculty
from utils.tavily_client import search_research_trends, extract_trending_keywords


def gap_analysis_node(state: GraphState) -> GraphState:
    # Reuse existing trend results if we already have them this session,
    # otherwise fetch fresh ones for a broad "AI research" sweep.
    trend_results = state.get("trend_results")
    if not trend_results:
        try:
            trend_results = search_research_trends("artificial intelligence and computer science")
        except EnvironmentError as e:
            state["final_action"] = str(e)
            return state
        state["trend_results"] = trend_results

    trending_keywords = extract_trending_keywords(trend_results)
    state["trend_keywords"] = trending_keywords

    all_faculty = list_all_faculty()
    covered_areas = set()
    for fac in all_faculty:
        for area in fac["research_areas"].split(","):
            covered_areas.add(area.strip().lower())

    missing = [
        topic for topic in trending_keywords
        if not any(topic.lower() in covered or covered in topic.lower() for covered in covered_areas)
    ]

    result = {
        "trending_topics": trending_keywords,
        "department_coverage": sorted(covered_areas),
        "missing_topics": missing if missing else ["None — department covers all detected trends"],
    }
    state["gap_analysis"] = result

    lines = [
        "Trending: " + ", ".join(result["trending_topics"]),
        "Department Covers: " + ", ".join(sorted({a.title() for a in covered_areas})[:8]) + " ...",
        "Missing: " + ", ".join(result["missing_topics"]),
    ]
    state["final_action"] = "\n".join(lines)
    return state
