# 🎙️ People Operations AI Agent Suite

Welcome to the **People Operations AI Agent Suite**! This repository is a production-grade, state-of-the-art enterprise solution for automated candidate screen verification, real-time rubric-guided voice screening, comparative talent matching, and secure interview analytics.

The suite utilizes **Google Antigravity SDK**, **google-genai**, **Vertex AI Reasoning Engines**, and a standalone **Model Model Context Protocol (MCP)** server to connect cloud-based LLM agents natively to secure relational CSV databases and enterprise rubrics.

---

## 🏗️ System Architecture

The suite is engineered using an **Isolated Dual-Engine Architecture** to guarantee absolute security boundaries, preventing credential/prompt crossovers or greeting leaks between candidate screening sessions and recruiter coordination rooms.

```mermaid
graph TD
    subgraph "Client Portals (Web Frontend)"
        A[index.html - Portal Entry] -->|Select Candidate| B[candidate.html - Screener Room]
        A -->|Select Recruiter| C[invigilator.html - Command Center]
    end

    subgraph "FastAPI Multi-Engine Proxy (server.py)"
        B -->|POST /api/chat| D[server.py]
        C -->|POST /api/chat| D
        C -->|POST /api/session/.../end| D
        
        D -->|Lookup session_id| E{Is Candidate Session?}
        E -->|Yes| F[candidate_agent_engine client]
        E -->|No| G[recruiter_agent_engine client]
    end

    subgraph "Vertex AI Reasoning Engines (us-east1)"
        F -->|Queries| H[Candidate Screening Engine]
        G -->|Queries| I[Recruiter Orchestrator Engine]
    end

    subgraph "GEAP Agent Registry (global)"
        H & I -->|Secure JSON-RPC stdio| J[People Operations MCP Server]
    end

    subgraph "Relational Enterprise Databases (data/)"
        J --> K[(candidates.csv)]
        J --> L[(benchmarks.csv)]
        J --> M[(jobs.csv)]
        J --> N[data/resumes/*]
        J --> O[data/profiles/*]
        J --> P[data/rubrics/*]
    end
```

---

## 🌟 Key Features

### 1. 🎙️ AI-Led Voice Screener Room (Avery)
*   **Stateful Context Routing**: Managed by the **Candidate Screening Engine**. It sequentially poses questions, evaluates responses across multiple turns, and dynamically updates scoring metrics.
*   **Conversational Polish**: Employs human-like listening cues (*"got it"*, *"makes sense"*, *"I'm listening"*) and guarantees answers are highly concise (<45 seconds).
*   **Zero Greeting Re-runs**: Avery welcomes candidates and introduces herself exactly **once** at session startup, maintaining absolute professional continuity on all subsequent turns.
*   **Secure Profile Verification**: Candidates authenticate securely using their first and last name (`POST /api/candidate/verify`), dynamically binding their records from `candidates.csv` and matching role descriptions on the backend without revealing any details in the browser.

### 2. 🎛️ Recruiter Command Center
*   **Real-Time Analytics**: Polls active candidate screening transcripts, real-time rubric-based capability progress (Skills, Experience, Communication, Fit), and active candidate sentiment analysis (Positive, Apprehensive, Neutral).
*   **Unified Scorecard Synthesis**: Clicking **End Session** triggers the **Recruiter Orchestration Engine** to synthesize a comprehensive candidate scorecard matching live answers against role-specific rubrics and high-performing employee benchmarks.
*   **Role-Enriched Talent Matching**: Selecting high-performing internal profiles displays their specific role title alongside their employee code (e.g. `emp_503 (DevOps Engineer)`) for intuitive comparisons.

### 3. 🔍 RAG-Grounded Side-by-Side Comparison
*   **Semantic Alignments**: Select any candidate resume and internal top-performer profile on the **Resume Matcher** tab. The agent generates a comprehensive comparison report complete with:
    *   **Match Score / Similarity Index** (1-100)
    *   **Structured Capability Table** outlining core skill overlaps
    *   **Identified Growth Areas / Gaps**
    *   **Custom Questions** to drill into these gaps during the onsite technical loops.

### 4. 🔌 Standalone Model Context Protocol (MCP) Server
*   A zero-dependency, standard-compliant Python JSON-RPC 2.0 stdio MCP server (`scripts/people_ops_mcp.py`) that acts as the exclusive authority for local data access. It exposes structured tools for querying candidate files, resume texts, rubrics, benchmarks, and current openings.

---

## 📁 Repository Structure

```text
├── .gitignore                   # Excludes environments, caches, and API secrets (.env)
├── README.md                    # This developer guide
├── pyproject.toml               # Python packaging metadata (builds via hatchling/uv)
├── uv.lock                      # Hardpinned dependency locks
├── deploy_custom.py             # Vertex AI dual reasoning engine deployment script
├── deployment_metadata.json     # Deployed Vertex ID references and pending operations
├── app/                         # Core Reasoning Engine Bundle
│   ├── agent.py                 # Multi-agent tools registration and persona prompts
│   ├── candidate_runtime_app.py # Candidate Screener entrypoint
│   ├── recruiter_runtime_app.py # Recruiter Orchestrator entrypoint
│   └── data/                    # Packaged cloud data directory (Wheel archive)
├── data/                        # Local Development Data Directory
│   ├── candidates.csv           # Candidate assessment registrations
│   ├── benchmarks.csv           # Internal employee benchmarks
│   ├── jobs.csv                 # Open roles & profiles
│   ├── toolspec.json            # 10 KB compact schema tools spec
│   ├── profiles/                # Top performer detail blocks
│   ├── resumes/                 # Raw candidate resume text files
│   └── rubrics/                 # Highly descriptive grading schemas (Markdown)
├── frontend/                    # Python FastAPI server proxy and Frontend Portal
│   ├── server.py                # Session router, score grading, and proxy server
│   └── static/                  # Vanilla CSS & JS Web Frontend assets
├── scripts/                     # Standalone helper scripts
│   ├── people_ops_mcp.py        # Standalone stdio JSON-RPC MCP Server
│   └── register_mcp_registry.py # Programmatic global MCP server registrar
└── tests/                       # Highly thorough pytest unit and integration suites
```

---

## 🚀 Local Quickstart Guide

### 1. Prerequisites
*   **Python**: `3.10` or `3.11`
*   **GCP Credentials**: Set up Application Default Credentials (ADC):
    ```bash
    gcloud auth application-default login
    ```
*   **Environment Variables**: Create a `.env` file in the project root:
    ```bash
    GOOGLE_CLOUD_PROJECT="ce-testing-465204"
    GOOGLE_CLOUD_LOCATION="us-east1"
    GEMINI_API_KEY="AIzaSy..." # Your Google Gemini API Key
    ```

### 2. Setup Virtual Environment
We highly recommend using `uv` for lightning-fast environment setups, although standard `venv` works perfectly:

```bash
# Using uv (Recommended)
uv venv
source .venv/bin/activate
uv pip install -e .

# Using standard python
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Run Standalone MCP Server locally
You can verify and test JSON-RPC handshakes with the standalone MCP server:
```bash
python scripts/people_ops_mcp.py
```

### 4. Start the Frontend Proxy Server
Launch the FastAPI server proxy locally to host the web interface:
```bash
python frontend/server.py
```
*   Access the **Persona Portal** at: **`http://127.0.0.1:8000`**
*   Access the **Candidate Screening Room** at: **`http://127.0.0.1:8000/candidate.html`**
*   Access the **Recruiter Command Center** at: **`http://127.0.0.1:8000/invigilator.html`**

---

## ☁️ Cloud Deployment Workflows

If you wish to build, package, and redeploy the suite's AI engines onto the Vertex AI Agent Runtime:

### 1. Re-packaging Assets
To ensure the remote serverless containers can execute MCP tools locally on the cloud without throwing missing-file exceptions, run the following sync script (copies root `data/` assets inside python's wheel-packaging target `app/data/`):
```bash
# Clean copy
rm -rf app/data
cp -r data app/data
```

### 2. Vertex AI Dual Engine Deployment
Deploy both Candidate and Recruiter engines sequentially by executing the monkeypatched, robust custom deployment script:
```bash
python deploy_custom.py
```
This automatically:
1.  Bypasses standard `agents-cli` dependencies inspection using a forced `.requirements.txt` mapping.
2.  Forces standard Python `3.11` workspace environments.
3.  Uploads and registers both engines on Vertex AI.
4.  Compiles the newly created Resource IDs into a unified `deployment_metadata.json` for server.py to pick up.

Restart `frontend/server.py` to reload the new Reasoning Engine ID references instantly.

---

## 🧪 Verification & Testing

### 1. Automated Test Suite
The repository includes a comprehensive, high-coverage unit and integration test suite written using `pytest`. Run all assertions to verify that tool bindings, database loaders, and multi-agent pipelines work perfectly:
```bash
pytest
```
*To run tests with stdout print statements:*
```bash
pytest -s
```

### 2. Manual Verification Script
We have included a programmatic verification script `test_resume_matcher.py` that hits the live API proxy to execute a side-by-side RAG-grounded match:
```python
import requests
import json

url = "http://127.0.0.1:8000/api/chat"
payload = {
    "message": "Compare candidate resume elena_rostova with top performer emp_112",
    "session_id": "resume_matcher_ops_session"
}
response = requests.post(url, json=payload, timeout=120)
print(json.dumps(response.json(), indent=2))
```
Run this script to confirm your cloud-deployed reasoning engine is successfully executing comparison tools:
```bash
python test_resume_matcher.py
```

---

## 🔒 Security Best Practices
*   **Never commit `.env` or credentials**: Ensure `.env` is listed under `.gitignore` at all times.
*   **Secure API access boundaries**: Candidate interactions (managed by Candidate Screening App) are strictly prevented from executing recruiter-specific actions (managed by Recruiter Orchestrator App).
*   **Database sanitization**: Server handles all lookups against `.csv` internally, avoiding exposing database files or lookup lists directly on the client frontend.

---
*Developed by Advanced Agentic Coding Team.*
