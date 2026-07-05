"""
graph/nodes/retrieve_faculty_node.py

Retrieve Faculty Node — single responsibility: run a semantic similarity
search against ChromaDB for the user's topic query and store ranked
results (with similarity scores) into state.
"""

from graph.state import GraphState
from utils.chroma_loader import query_faculty


def retrieve_faculty_node(state: GraphState) -> GraphState:
    query = state.get("query", "")
    results = query_faculty(query, top_k=5)

    state["retrieved_docs"] = results
    state["result_pointer"] = 0

    if not results:
        state["final_action"] = "No matching faculty found for that topic."
        return state

    lines = ["Top matches:"]
    for i, r in enumerate(results, start=1):
        lines.append(f"  {i}. {r['faculty_name']}  (similarity: {r['score']})")
    lines.append("\nSay 'show another' to see more, or 'tell me about <name>' for details.")
    state["final_action"] = "\n".join(lines)
    return state
