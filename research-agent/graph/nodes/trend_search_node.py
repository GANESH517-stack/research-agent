"""
graph/nodes/trend_search_node.py

Trend Search Node — single responsibility: query Tavily for current
research trends on a topic. Never used for faculty lookup.
"""

import re
from graph.state import GraphState
from utils.tavily_client import search_research_trends, extract_trending_keywords


def _extract_topic(query: str) -> str:
    cleaned = re.sub(
        r"(what'?s trending in|trending in|what's new in|whats new in|latest (research|topics?) (in|on)|emerging areas? (in|of)|recent advances? in)",
        "", query, flags=re.IGNORECASE,
    ).strip(" ?.")
    return cleaned if cleaned else "artificial intelligence"


def trend_search_node(state: GraphState) -> GraphState:
    query = state.get("query", "")
    topic = _extract_topic(query)

    try:
        results = search_research_trends(topic)
    except EnvironmentError as e:
        state["final_action"] = str(e)
        state["trend_results"] = []
        return state

    state["trend_results"] = results
    state["trend_keywords"] = extract_trending_keywords(results)

    if not results:
        state["final_action"] = f"No trend results found for '{topic}'."
        return state

    lines = [f"Current trends in {topic}:"]
    for r in results[:5]:
        lines.append(f"  - {r['title']} ({r['url']})")
    state["final_action"] = "\n".join(lines)
    return state
