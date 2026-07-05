"""
graph/state.py

GraphState — the single shared state object passed between every node
in the LangGraph workflow.

Field-by-field rationale:

    messages              : list  -> Full conversation history (role/content dicts),
                                      so nodes have context of prior turns.
    mode                  : str   -> "student" or "professor". Set once at session start,
                                      drives which branch of the graph is reachable.
    query                 : str   -> The raw latest user input string for this turn.
    intent                : str   -> Classified intent from the Router Node
                                      (e.g. "search_faculty", "faculty_detail", "show_another",
                                      "suggest_project", "trend_search", "collaboration",
                                      "gap_analysis", "confirm", "clarify").
    retrieved_docs        : list  -> Ranked ChromaDB retrieval results for the current query
                                      (each: faculty_name, source_file, text, score).
    result_pointer        : int   -> Index into retrieved_docs; used by "show another" to
                                      page through results without re-querying Chroma.
    selected_faculty      : str   -> Name of the faculty member currently in focus
                                      (set by faculty_detail_node or collaboration_node).
    faculty_profile        : str  -> Full raw profile text of selected_faculty.
    trend_results         : list  -> Raw Tavily search results for a research-trend query.
    trend_keywords        : list  -> Extracted trending keyword list, used by Gap Analysis.
    collaboration_result  : dict  -> {faculty_a, faculty_b, shared/complementary areas,
                                       suggested_project, rationale}.
    gap_analysis          : dict  -> {trending_topics, department_coverage, missing_topics}.
    project_suggestion    : dict  -> {title, description, based_on} combining faculty
                                      expertise + trends + gaps.
    pending_action        : dict  -> The action awaiting user confirmation before being logged
                                      (e.g. a project suggestion or collaboration match).
    confirmation           : bool -> Optional[bool]; True/False once user answers "do you want
                                      to save this?", None while awaiting answer.
    final_action           : str -> Human-readable summary of what was done this turn
                                      (used for terminal output / final response formatting).
    awaiting_clarification : bool-> True when Router could not confidently classify intent,
                                      so next turn should be treated as clarification, not a
                                      fresh query.
    should_end              : bool -> True when the user asks to exit the session.
"""

from typing import TypedDict, List, Dict, Any, Optional


class GraphState(TypedDict, total=False):
    messages: List[Dict[str, str]]
    mode: str
    query: str
    intent: str
    retrieved_docs: List[Dict[str, Any]]
    result_pointer: int
    selected_faculty: Optional[str]
    faculty_profile: Optional[str]
    trend_results: List[Dict[str, str]]
    trend_keywords: List[str]
    collaboration_result: Optional[Dict[str, Any]]
    gap_analysis: Optional[Dict[str, Any]]
    project_suggestion: Optional[Dict[str, Any]]
    pending_action: Optional[Dict[str, Any]]
    confirmation: Optional[bool]
    final_action: str
    awaiting_clarification: bool
    should_end: bool
