"""
graph/build_graph.py

Wires together every node with LangGraph's StateGraph using the
conditional routing logic from edges.py. Every node is single-purpose;
all branching logic lives in route_from_router (no giant if-else chains
inside node bodies).
"""

from langgraph.graph import StateGraph, END

from graph.state import GraphState
from graph.edges import route_from_router

from graph.nodes.router_node import router_node
from graph.nodes.retrieve_faculty_node import retrieve_faculty_node
from graph.nodes.faculty_detail_node import faculty_detail_node
from graph.nodes.show_another_node import show_another_node
from graph.nodes.trend_search_node import trend_search_node
from graph.nodes.collaboration_node import collaboration_node
from graph.nodes.gap_analysis_node import gap_analysis_node
from graph.nodes.project_suggestion_node import project_suggestion_node
from graph.nodes.confirmation_node import confirmation_node
from graph.nodes.clarify_node import clarify_node


def build_graph():
    workflow = StateGraph(GraphState)

    workflow.add_node("router", router_node)
    workflow.add_node("retrieve_faculty", retrieve_faculty_node)
    workflow.add_node("faculty_detail", faculty_detail_node)
    workflow.add_node("show_another", show_another_node)
    workflow.add_node("trend_search", trend_search_node)
    workflow.add_node("collaboration", collaboration_node)
    workflow.add_node("gap_analysis", gap_analysis_node)
    workflow.add_node("project_suggestion", project_suggestion_node)
    workflow.add_node("confirmation", confirmation_node)
    workflow.add_node("clarify", clarify_node)

    workflow.set_entry_point("router")

    workflow.add_conditional_edges(
        "router",
        route_from_router,
        {
            "retrieve_faculty": "retrieve_faculty",
            "faculty_detail": "faculty_detail",
            "show_another": "show_another",
            "trend_search": "trend_search",
            "collaboration": "collaboration",
            "gap_analysis": "gap_analysis",
            "project_suggestion": "project_suggestion",
            "confirmation": "confirmation",
            "clarify": "clarify",
        },
    )

    # Every terminal node ends this turn; the terminal loop in main.py
    # re-enters the graph at "router" on the next user input.
    for node in [
        "retrieve_faculty", "faculty_detail", "show_another", "trend_search",
        "collaboration", "gap_analysis", "project_suggestion", "confirmation", "clarify",
    ]:
        workflow.add_edge(node, END)

    return workflow.compile()
