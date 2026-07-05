"""
graph/edges.py

Conditional Edges — every branch decision the graph can take, explained.

    ROUTER (entry) branches on `state["intent"]`, which was set by router_node:

        intent == "confirm"          -> confirmation_node
        intent == "show_another"     -> show_another_node
        intent == "faculty_detail"   -> faculty_detail_node
        intent == "search_faculty"   -> retrieve_faculty_node
        intent == "trend_search"     -> trend_search_node          (professor-leaning, but allowed in both modes)
        intent == "collaboration"    -> collaboration_node          (professor mode only)
        intent == "gap_analysis"     -> gap_analysis_node           (professor mode only)
        intent == "suggest_project"  -> project_suggestion_node
        intent == "clarify"          -> clarify_node

    Mode gating: collaboration_node and gap_analysis_node are professor-mode
    features. If a student somehow triggers that intent, we redirect to clarify
    instead of executing it, keeping mode boundaries enforced at the edge level
    (not buried inside each node).

ASCII WORKFLOW
===============

                              +----------------+
                              |   Router Node  |
                              +----------------+
                                      |
        +---------+---------+--------+--------+-----------+-----------+-----------+
        |         |         |                 |           |           |          |
   search_faculty |    faculty_detail     show_another  trend_search collaboration gap_analysis
        |         |         |                 |           |           |          |
        v         |         v                 v           v           v          v
+----------------+|  +----------------+ +--------------+ +-----------+ +--------------+ +----------------+
|Retrieve Faculty ||  |Faculty Detail  | |Show Another  | |Trend Search| |Collaboration | |Gap Analysis    |
|Node (Chroma RAG)||  |Node            | |Node          | |Node (Tavily)| |Node          | |Node            |
+--------+--------+|  +--------+-------+ +------+-------+ +-----+-----+ +------+-------+ +--------+-------+
         |          |           |                |              |              |                 |
         v          |           v                v              v              v                 v
     [final_action set, awaiting next user turn] --------------------------------------------------+
                                                                                                       |
        suggest_project                                                                              |
              |                                                                                       |
              v                                                                                       |
     +----------------------+                                                                        |
     | Project Suggestion   |<-------------------------------------------------------------------------
     | Node                 |
     +-----------+----------+
                 |
                 v
       pending_action set --> user replies yes/no --> intent="confirm"
                 |
                 v
     +----------------------+
     | Confirmation Node    | --(yes)--> utils/logger.save_confirmed_action() --> JSON log
     +----------------------+ --(no)---> discard, final_action = "not saved"

     clarify --> Clarify Node --> ask user to rephrase / show example commands

     "exit"/"quit" at any point --> should_end=True --> End Node --> terminate loop
"""

from graph.state import GraphState

PROFESSOR_ONLY_INTENTS = {"collaboration", "gap_analysis"}


def route_from_router(state: GraphState) -> str:
    """Returns the name of the next node based on classified intent + mode gating."""
    intent = state.get("intent", "clarify")

    if state.get("should_end"):
        return "clarify"  # clarify_node also handles goodbye/exit messaging

    if intent in PROFESSOR_ONLY_INTENTS and state.get("mode") != "professor":
        return "clarify"

    mapping = {
        "confirm": "confirmation",
        "show_another": "show_another",
        "faculty_detail": "faculty_detail",
        "search_faculty": "retrieve_faculty",
        "trend_search": "trend_search",
        "collaboration": "collaboration",
        "gap_analysis": "gap_analysis",
        "suggest_project": "project_suggestion",
        "clarify": "clarify",
    }
    return mapping.get(intent, "clarify")
