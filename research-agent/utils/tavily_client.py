"""
utils/tavily_client.py

Tavily is used EXCLUSIVELY for external research-trend queries:
current trends, latest topics, emerging areas, recent advances.

It is NEVER used for faculty lookup — that stays local via ChromaDB.
"""

import os
from typing import List, Dict

from tavily import TavilyClient

_client = None


def _get_client() -> TavilyClient:
    global _client
    if _client is None:
        api_key = os.getenv("TAVILY_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "TAVILY_API_KEY not set. Add it to your .env file to use trend search."
            )
        _client = TavilyClient(api_key=api_key)
    return _client


def search_research_trends(topic: str, max_results: int = 5) -> List[Dict[str, str]]:
    """
    Searches for current research trends related to `topic`.
    Returns a list of {title, url, snippet}.
    """
    client = _get_client()
    query = f"latest research trends and emerging topics in {topic} 2025 2026"

    try:
        response = client.search(
            query=query, search_depth="advanced", max_results=max_results
        )
    except Exception as e:
        return [{"title": "Tavily search failed", "url": "", "snippet": str(e)}]

    results = []
    for item in response.get("results", []):
        results.append(
            {
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "snippet": item.get("content", "")[:300],
            }
        )
    return results


def extract_trending_keywords(trend_results: List[Dict[str, str]]) -> List[str]:
    """
    Very lightweight keyword surfacing from trend snippets, used by the
    Gap Analysis node to compare against faculty research areas.
    NOTE: this is a heuristic keyword extractor, not an NLP model call,
    to keep the pipeline fast and dependency-light.
    """
    candidate_terms = [
        "AI Agents", "Multimodal LLMs", "Diffusion Models", "Retrieval-Augmented Generation",
        "RAG", "Reasoning Models", "Vision-Language Models", "Federated Learning",
        "Graph Neural Networks", "Edge AI", "Generative AI", "Knowledge Graphs",
        "Zero-Trust Security", "Quantum Machine Learning", "LLM Agents",
        "Explainable AI", "Foundation Models", "Synthetic Data", "Self-Supervised Learning",
    ]
    text_blob = " ".join(r.get("snippet", "") + " " + r.get("title", "") for r in trend_results).lower()
    found = [term for term in candidate_terms if term.lower() in text_blob]
    return sorted(set(found)) if found else ["AI Agents", "Multimodal LLMs", "RAG"]
