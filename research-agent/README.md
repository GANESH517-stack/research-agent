# Research Matching Chatbot

A terminal-based Agentic AI application built with **LangGraph + LangChain + ChromaDB**
that matches students to faculty research guides via RAG, and helps professors spot
research trends, gaps, and collaboration opportunities.

Runs **entirely in the terminal** — no web UI, no Streamlit/Gradio/Flask/FastAPI frontend.

---

## Architecture

### 1. Graph State (`graph/state.py`)

| Field | Type | Purpose |
|---|---|---|
| `messages` | `List[Dict]` | Full conversation history |
| `mode` | `str` | `"student"` or `"professor"` |
| `query` | `str` | Raw latest user input |
| `intent` | `str` | Classified intent from Router Node |
| `retrieved_docs` | `List[Dict]` | Ranked ChromaDB results (name, source, text, score) |
| `result_pointer` | `int` | Pagination index for "show another" |
| `selected_faculty` | `Optional[str]` | Faculty currently in focus |
| `faculty_profile` | `Optional[str]` | Full raw profile text |
| `trend_results` | `List[Dict]` | Raw Tavily results |
| `trend_keywords` | `List[str]` | Extracted trending keywords |
| `collaboration_result` | `Optional[Dict]` | Collaboration match + rationale |
| `gap_analysis` | `Optional[Dict]` | Trending vs. covered vs. missing topics |
| `project_suggestion` | `Optional[Dict]` | Synthesized project idea |
| `pending_action` | `Optional[Dict]` | Action awaiting yes/no confirmation |
| `confirmation` | `Optional[bool]` | User's confirmation answer |
| `final_action` | `str` | Text shown to the user this turn |
| `awaiting_clarification` | `bool` | Router couldn't classify intent |
| `should_end` | `bool` | User asked to exit |

### 2. Nodes (one responsibility each)

| Node | Responsibility |
|---|---|
| Router Node | Classify user message into an intent label |
| Retrieve Faculty Node | ChromaDB semantic search over faculty profiles |
| Faculty Detail Node | Fetch full profile for a named professor |
| Show Another Node | Page through cached results (no re-query) |
| Trend Search Node | Tavily search for current research trends |
| Collaboration Node | Compare faculty pairs, propose joint project + rationale |
| Gap Analysis Node | Compare trending topics vs. department coverage |
| Project Suggestion Node | Synthesize idea from expertise + trends + gaps |
| Confirmation Node | Human-in-the-loop gate before any JSON write |
| Clarify Node | Ask user to rephrase on ambiguous input |

### 3. Conditional Edges

```
Student mode:
    "who works on X"        -> retrieve_faculty
    "tell me about Dr. X"   -> faculty_detail
    "show another"          -> show_another (pages cached results)
    "suggest a project"     -> project_suggestion
    otherwise                -> clarify

Professor mode (adds):
    "what's trending in X"          -> trend_search
    "can Dr. X collaborate w/ Dr.Y" -> collaboration
    "what areas are missing"        -> gap_analysis

Any mode:
    pending_action set + "yes"/"no" -> confirmation -> logs/recommendations.json
    "exit" / "quit"                 -> End
```

Mode gating (student vs. professor) and all "which node next" decisions live in
`graph/edges.py::route_from_router` — no scattered if/else inside node bodies.

### ASCII Workflow

```
                         +----------------+
                         |   Router Node  |
                         +----------------+
                                 |
   +----------+----------+------+------+-----------+-----------+-----------+
   |          |          |             |           |           |          |
search_faculty|    faculty_detail  show_another trend_search collaboration gap_analysis
   |          |          |             |           |           |          |
   v          |          v             v           v           v          v
Retrieve   Faculty    Show Another  Trend Search Collaboration  Gap Analysis
Faculty    Detail     Node          Node(Tavily)  Node          Node
Node(RAG)  Node
   |          |          |             |           |           |
   +----------+----------+------+------+-----------+-----------+
                                 |
                        final_action shown to user
                                 |
                    suggest_project (from any mode)
                                 |
                                 v
                     Project Suggestion Node
                                 |
                    pending_action set, ask "save? (yes/no)"
                                 |
                                 v
                        Confirmation Node
                    (yes)-> write logs/recommendations.json
                    (no) -> discard

              clarify -> Clarify Node -> show example commands
              "exit"/"quit" -> End
```

---

## Folder Structure

```
research-agent/
├── data/
│   ├── faculty/            10 faculty profile .txt files
│   └── vectorstore/         ChromaDB persistent store (auto-created)
├── graph/
│   ├── state.py             GraphState TypedDict
│   ├── edges.py              Conditional routing logic
│   ├── build_graph.py        LangGraph StateGraph wiring
│   └── nodes/                One file per node
├── utils/
│   ├── chroma_loader.py      Chunk + embed + query faculty profiles
│   ├── tavily_client.py       Trend search (Tavily) — never faculty lookup
│   └── logger.py              JSON confirmation log
├── prompts/
│   └── prompts.py             Prompt templates
├── logs/
│   └── recommendations.json   Created on first confirmed save
├── main.py                    Terminal entry point
├── requirements.txt
├── .env.example
└── README.md
```

---

## Installation

```bash
cd research-agent
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Environment Variables

```bash
cp .env.example .env
```

Then edit `.env`:

```
TAVILY_API_KEY=your_tavily_api_key_here
EMBEDDING_MODEL=all-MiniLM-L6-v2
CHROMA_PERSIST_DIR=./data/vectorstore
FACULTY_DATA_DIR=./data/faculty
LOG_FILE=./logs/recommendations.json
```

Get a free Tavily key at https://tavily.com. Everything else runs locally —
embeddings via Sentence-Transformers, storage via ChromaDB, no other external
services.

## How to Run

```bash
python main.py
```

On first run it chunks and embeds the 10 faculty profiles into a persistent
ChromaDB collection (subsequent runs reuse the stored collection).

## Sample Commands

**Student mode**
```
Who works on NLP?
Find professors working on Deep Learning.
Who researches cybersecurity?
Tell me about Dr. Rao.
Show another.
Suggest a project.
```

**Professor mode**
```
What's trending in NLP?
Who in our department works on LLMs?
Can Dr. Rao collaborate with Dr. Sharma?
What research areas are missing?
Suggest collaborations.
```

## Example Conversation

```
Select mode:
  [1] Student
  [2] Professor
> 1

(student) You: Who works on NLP?
Bot: Top matches:
  1. Dr. Ananya Rao  (similarity: 0.8123)
  2. Dr. Karthik Iyer  (similarity: 0.4110)

Say 'show another' to see more, or 'tell me about <name>' for details.

(student) You: Tell me about Dr. Rao
Bot: Name: Dr. Ananya Rao
Designation: Associate Professor
Department: Computer Science and Engineering
Research Areas: Natural Language Processing, Large Language Models, ...
...

(student) You: Suggest a project
Bot: Project Suggestion:
Title: RAG-Enhanced Natural Language Processing System
Description: Combine Dr. Ananya Rao's expertise in Natural Language Processing
with the emerging trend of RAG to build a novel research prototype...

Do you want to save this recommendation? (yes/no)

(student) You: yes
Bot: Saved: project_suggestion recommendation logged to logs/recommendations.json.
```

```
Select mode:
  [1] Student
  [2] Professor
> 2

(professor) You: Can Dr. Rao collaborate with Dr. Sharma?
Bot: Dr. Ananya Rao (Natural Language Processing, Large Language Models, ...)
+
Dr. Vikram Sharma (Computer Vision, Knowledge Graphs, ...)

Possible collaboration: Natural Language Processing-informed Computer Vision research initiative

Why: Dr. Ananya Rao's work in Natural Language Processing complements
Dr. Vikram Sharma's work in Computer Vision, enabling a joint research direction.

Do you want to save this recommendation? (yes/no)
```

## Design Notes / Constraints Followed

- Faculty data: 10 local `.txt` profiles only (no scraping, no external DB).
- ChromaDB (local, persistent) — not Pinecone/Weaviate/Supabase.
- Sentence-Transformers embeddings — fully local, no OpenAI Assistants API.
- Tavily used **only** for trend/emerging-topic queries, never faculty search.
- All routing logic centralized in `graph/edges.py` — no scattered if/else.
- Nothing is written to disk until the Confirmation Node receives an explicit "yes".
