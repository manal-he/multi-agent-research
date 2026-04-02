"""FastAPI Backend — Endpoints REST + SSE Streaming.

Endpoints :
  GET  /health              -> Statut du service
  POST /research             -> Lance une recherche (async)
  GET  /research/{id}        -> SSE streaming de la progression
  GET  /research/{id}/report -> Recupere le rapport final
  GET  /research/{id}/status -> Statut de la tache
  DELETE /research/{id}      -> Annule une tache
"""

import asyncio
import json
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.config import settings
from app.graph import research_graph


# ---- Storage des taches (en memoire pour dev, Redis en prod) ----
tasks_store: dict[str, dict] = {}


# ---- Lifespan ----
@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    tasks_store.clear()


# ---- App FastAPI ----
app = FastAPI(
    title="Multi-Agent Research Assistant",
    description="Systeme multi-agents qui recherche, analyse et synthetise automatiquement.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---- Schemas ----
class ResearchRequest(BaseModel):
    query: str


class ResearchResponse(BaseModel):
    task_id: str


# ---- Pipeline runner ----
async def run_research_pipeline(task_id: str, query: str):
    """Execute le pipeline LangGraph et emet des evenements SSE."""
    queue: asyncio.Queue = tasks_store[task_id]["events"]

    try:
        # Etat initial
        initial_state = {
            "query": query,
            "research_plan": [],
            "sources": [],
            "analysis": {},
            "report": "",
            "messages": [],
            "iteration_count": 0,
            "status": "researching",
            "error": None,
        }

        tasks_store[task_id]["status"] = "running"

        # Stream le graphe noeud par noeud
        async for event in research_graph.astream(initial_state):
            for node_name, node_output in event.items():
                # Emettre un evenement de progression
                status = node_output.get("status", tasks_store[task_id].get("current_step", ""))
                messages = node_output.get("messages", [])
                num_sources = len(node_output.get("sources", []))

                progress_event = {
                    "type": "progress",
                    "step": node_name,
                    "status": status,
                    "detail": messages[-1]["content"] if messages else f"Etape: {node_name}",
                    "sources_count": num_sources,
                }
                await queue.put(progress_event)
                tasks_store[task_id]["current_step"] = node_name

                # Si le rapport est genere
                if node_output.get("report"):
                    tasks_store[task_id]["report"] = node_output["report"]
                    tasks_store[task_id]["sources"] = node_output.get("sources", [])

        # Evenement de completion
        tasks_store[task_id]["status"] = "completed"
        await queue.put({
            "type": "complete",
            "report": tasks_store[task_id].get("report", ""),
        })

    except Exception as e:
        tasks_store[task_id]["status"] = "error"
        tasks_store[task_id]["error"] = str(e)
        await queue.put({"type": "error", "detail": str(e)})


# ---- Endpoints ----
@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/research", response_model=ResearchResponse)
async def start_research(request: ResearchRequest, background_tasks: BackgroundTasks):
    """Lance une nouvelle recherche en arriere-plan."""
    task_id = str(uuid.uuid4())
    tasks_store[task_id] = {
        "status": "pending",
        "events": asyncio.Queue(),
        "query": request.query,
        "report": None,
        "sources": [],
        "error": None,
        "current_step": "",
    }
    background_tasks.add_task(run_research_pipeline, task_id, request.query)
    return {"task_id": task_id}


@app.get("/research/{task_id}")
async def stream_research(task_id: str):
    """SSE streaming de la progression de la recherche."""
    if task_id not in tasks_store:
        raise HTTPException(status_code=404, detail="Tache non trouvee")

    async def event_generator():
        queue = tasks_store[task_id]["events"]
        while True:
            try:
                event = await asyncio.wait_for(queue.get(), timeout=settings.research_timeout)
                yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
                if event.get("type") in ("complete", "error"):
                    break
            except asyncio.TimeoutError:
                yield f"data: {json.dumps({'type': 'error', 'detail': 'Timeout depasse'})}\n\n"
                break

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.get("/research/{task_id}/report")
async def get_report(task_id: str):
    """Recupere le rapport final."""
    if task_id not in tasks_store:
        raise HTTPException(status_code=404, detail="Tache non trouvee")

    task = tasks_store[task_id]
    if task["status"] != "completed":
        raise HTTPException(status_code=202, detail="Recherche en cours")

    return {
        "report": task.get("report", ""),
        "sources": task.get("sources", []),
    }


@app.get("/research/{task_id}/status")
async def get_status(task_id: str):
    """Statut de la tache."""
    if task_id not in tasks_store:
        raise HTTPException(status_code=404, detail="Tache non trouvee")

    task = tasks_store[task_id]
    return {
        "status": task["status"],
        "step": task.get("current_step", ""),
        "error": task.get("error"),
    }


@app.delete("/research/{task_id}")
async def cancel_research(task_id: str):
    """Annule une tache."""
    if task_id not in tasks_store:
        raise HTTPException(status_code=404, detail="Tache non trouvee")

    tasks_store[task_id]["status"] = "cancelled"
    return {"cancelled": True}
