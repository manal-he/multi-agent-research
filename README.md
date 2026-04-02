# Multi-Agent AI Research Assistant

A multi-agent system that automatically researches, analyzes, and synthesizes information into structured reports.

Built with **LangGraph**, **CrewAI**, **Gemini 2.0 Flash**, **FastAPI**, and **Streamlit**.

## Architecture

```
                    ┌──────────────┐
                    │ ORCHESTRATOR │
                    │  (planning)  │
                    └──────┬───────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
        ┌───────────┐ ┌──────────┐ ┌────────┐
        │ RESEARCHER│ │ ANALYST  │ │ WRITER │
        │           │ │          │ │        │
        │• Web search│ │• Compare │ │• Report│
        │• Scraping  │ │• Score   │ │• Cite  │
        └───────────┘ └──────────┘ └────────┘
```

The **Orchestrator** decides what to do next based on the current state. After each agent runs, control returns to the Orchestrator until the report is complete.

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Agent Orchestration | LangGraph (StateGraph) |
| LLM | Google Gemini 2.0 Flash |
| Web Search | Tavily API |
| Web Scraping | BeautifulSoup + aiohttp |
| Backend API | FastAPI + SSE Streaming |
| Frontend | Streamlit |
| Containerization | Docker |

## Project Structure

```
multi-agent-research/
├── app/
│   ├── config.py              # Pydantic settings (.env)
│   ├── state.py               # ResearchState (shared TypedDict)
│   ├── graph.py               # LangGraph workflow definition
│   ├── api.py                 # FastAPI backend + SSE endpoints
│   ├── ui.py                  # Streamlit frontend
│   ├── agents/
│   │   ├── orchestrator.py    # Plans and routes to next agent
│   │   ├── researcher.py      # Web search + parallel scraping
│   │   ├── analyst.py         # Source analysis + contradiction detection
│   │   └── writer.py          # Markdown report generation
│   └── tools/
│       ├── web_search.py      # Tavily search tool
│       ├── scraper.py         # Sync + async scraper with semaphore
│       └── document.py        # Report saving + formatting
├── tests/
│   ├── conftest.py            # Shared fixtures
│   ├── test_state.py          # State creation tests
│   ├── test_tools.py          # Document tools tests
│   ├── test_graph.py          # Routing logic tests
│   └── test_api.py            # FastAPI endpoint tests
├── Dockerfile                 # Multi-stage build
├── docker-compose.yml         # Single-service setup
├── requirements.txt           # Python dependencies
└── .env.example               # Environment variables template
```

## Setup

### 1. Clone and install

```bash
git clone <repo-url>
cd multi-agent-research
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

| Variable | Where to get it | Free tier |
|----------|----------------|-----------|
| `GEMINI_API_KEY` | [Google AI Studio](https://aistudio.google.com/apikey) | 15 RPM / 1M tokens/day |
| `TAVILY_API_KEY` | [Tavily](https://tavily.com) | 100 requests/month |

### 3. Run the application

**Option A — Local (two terminals):**

```bash
# Terminal 1: Backend
uvicorn app.api:app --reload --port 8000

# Terminal 2: Frontend
streamlit run app/ui.py
```

**Option B — Docker:**

```bash
docker-compose up --build
```

Then open:
- Frontend: http://localhost:8501
- API docs: http://localhost:8000/docs

### 4. Run tests

```bash
pytest tests/ -v
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Service health check |
| `POST` | `/research` | Start a new research task |
| `GET` | `/research/{id}` | SSE stream of progress events |
| `GET` | `/research/{id}/report` | Get the final report |
| `GET` | `/research/{id}/status` | Get task status |
| `DELETE` | `/research/{id}` | Cancel a task |

### Example usage

```bash
# Start a research
curl -X POST http://localhost:8000/research \
  -H "Content-Type: application/json" \
  -d '{"query": "Recent advances in quantum computing"}'

# Response: {"task_id": "abc-123-..."}

# Stream progress (SSE)
curl http://localhost:8000/research/abc-123-.../

# Get final report
curl http://localhost:8000/research/abc-123-.../report
```

## How It Works

1. **User submits a query** via Streamlit UI or API
2. **Orchestrator** analyzes the state and creates a research plan
3. **Researcher** searches the web (Tavily) and scrapes pages in parallel
4. **Orchestrator** checks: enough sources? Routes to Analyst
5. **Analyst** compares sources, detects contradictions, scores reliability
6. **Orchestrator** checks: analysis done? Routes to Writer
7. **Writer** generates a Markdown report with citations
8. **Report** is saved and streamed back to the user via SSE

The LangGraph state machine ensures agents can loop back if more research is needed, with a safety limit of 10 iterations.

## Key Concepts

### LangGraph StateGraph

The workflow is a directed graph where each node is an agent function and edges define transitions. The shared `ResearchState` (TypedDict) is passed between all nodes.

### Async Parallel Scraping

The Researcher uses `asyncio.gather()` with a semaphore to scrape multiple URLs concurrently while respecting rate limits.

### SSE Streaming

FastAPI streams progress events to the frontend using Server-Sent Events, so the user sees real-time updates as each agent completes.

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_MODEL` | `gemini-2.0-flash` | LLM model to use |
| `MAX_ITERATIONS` | `10` | Safety limit for agent loops |
| `MAX_SOURCES` | `15` | Maximum sources to collect |
| `RESEARCH_TIMEOUT` | `120` | Global timeout in seconds |
| `MAX_CONCURRENT_REQUESTS` | `5` | Async scraping concurrency |

## License

MIT
