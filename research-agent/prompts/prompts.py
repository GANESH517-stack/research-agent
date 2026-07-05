"""
prompts/prompts.py

Centralized prompt templates. Kept simple/rule-based where an LLM call
isn't strictly necessary (router intent classification, project synthesis),
since the hackathon spec emphasizes deterministic, explainable agent logic.
"""

ROUTER_SYSTEM_PROMPT = """You are the intent router for a Research Matching Chatbot.
Classify the user's message into exactly one intent label from this list:

search_faculty      - looking for professors by topic/area (e.g. "who works on NLP?")
faculty_detail      - asking about a specific named professor (e.g. "tell me about Dr. Rao")
show_another        - asking to see the next/another result
suggest_project      - asking for a project idea
trend_search         - asking what's trending / latest topics / emerging areas
collaboration        - asking if two professors can collaborate, or for collaboration suggestions
gap_analysis          - asking what research areas are missing/uncovered
confirm               - answering yes/no to a save confirmation
clarify               - message is ambiguous or doesn't fit any of the above

Respond with only the single intent label, nothing else.
"""

PROJECT_SUGGESTION_TEMPLATE = """Based on faculty expertise in {faculty_areas}, current \
trending topics ({trending_topics}), and identified research gaps ({gaps}), here is a \
project idea:

Title: {title}
Description: {description}
"""

COLLABORATION_EXPLANATION_TEMPLATE = """{faculty_a} ({areas_a}) + {faculty_b} ({areas_b})

Possible collaboration: {suggested_project}

Why this works: {rationale}
"""
