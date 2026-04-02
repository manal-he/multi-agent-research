"""Streamlit Frontend — Interface utilisateur du Research Assistant."""

import streamlit as st
import requests
import json
import sseclient

API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Multi-Agent Research Assistant",
    page_icon="🔍",
    layout="wide",
)

st.title("Multi-Agent Research Assistant")
st.markdown("*Systeme multi-agents : recherche, analyse et synthese automatique*")

# ---- Sidebar ----
with st.sidebar:
    st.header("Configuration")
    st.markdown("**Stack :** LangGraph + CrewAI + Gemini + FastAPI")
    st.markdown("---")
    st.markdown(
        "**Agents :**\n"
        "1. Orchestrator — Planification\n"
        "2. Researcher — Recherche web\n"
        "3. Analyst — Analyse & contradictions\n"
        "4. Writer — Rapport final"
    )

# ---- Zone de recherche ----
query = st.text_input(
    "Votre question de recherche :",
    placeholder="Ex: Quelles sont les avancees recentes en informatique quantique ?",
)

if st.button("Lancer la recherche", type="primary", disabled=not query):
    # Lancer la recherche via l'API
    try:
        response = requests.post(f"{API_URL}/research", json={"query": query})
        response.raise_for_status()
        task_id = response.json()["task_id"]
    except requests.exceptions.ConnectionError:
        st.error("Impossible de se connecter a l'API. Verifiez que le backend est lance.")
        st.stop()
    except Exception as e:
        st.error(f"Erreur: {e}")
        st.stop()

    st.markdown(f"**Task ID:** `{task_id}`")

    # ---- Progression en temps reel via SSE ----
    progress_container = st.container()
    status_placeholder = st.empty()
    report_container = st.container()

    with progress_container:
        st.subheader("Progression")
        progress_bar = st.progress(0)
        log_area = st.empty()
        logs = []

    step_weights = {
        "orchestrate": 0.1,
        "research": 0.4,
        "analyze": 0.7,
        "write": 0.9,
    }

    try:
        # Stream SSE
        sse_response = requests.get(
            f"{API_URL}/research/{task_id}",
            stream=True,
            headers={"Accept": "text/event-stream"},
        )

        for line in sse_response.iter_lines(decode_unicode=True):
            if not line or not line.startswith("data: "):
                continue

            data = json.loads(line[6:])  # Enlever "data: "
            event_type = data.get("type")

            if event_type == "progress":
                step = data.get("step", "")
                detail = data.get("detail", "")
                logs.append(f"**[{step}]** {detail}")
                log_area.markdown("\n\n".join(logs[-5:]))  # Derniers 5 logs
                progress_bar.progress(step_weights.get(step, 0.5))
                status_placeholder.info(f"Etape en cours : {step}")

            elif event_type == "complete":
                progress_bar.progress(1.0)
                status_placeholder.success("Recherche terminee !")
                report = data.get("report", "")
                if report:
                    with report_container:
                        st.subheader("Rapport")
                        st.markdown(report)
                        st.download_button(
                            "Telecharger le rapport (Markdown)",
                            data=report,
                            file_name="rapport_recherche.md",
                            mime="text/markdown",
                        )
                break

            elif event_type == "error":
                status_placeholder.error(f"Erreur: {data.get('detail', 'Inconnue')}")
                break

    except Exception as e:
        st.error(f"Erreur de streaming: {e}")

# ---- Footer ----
st.markdown("---")
st.markdown(
    "*Propulse par LangGraph, CrewAI, Gemini 2.0 Flash, FastAPI*",
)
