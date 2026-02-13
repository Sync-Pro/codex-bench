# LLM Browser Testing Platform

Production-oriented full-stack benchmark platform that evaluates LLMs **without official APIs** using browser automation.

## Highlights
- Browser-driven testing for ChatGPT, Claude, Gemini (plus manual fallback).
- 8 evaluation dimensions with weighted aggregate scoring.
- 120 preloaded tests across difficulty levels.
- Concurrent orchestration, retries, evidence screenshots, and export APIs.
- React + Tailwind dashboard with live run monitoring and historical charts.

## Architecture
```mermaid
flowchart LR
  UI[React Dashboard] --> API[FastAPI Backend]
  API --> ORCH[Test Orchestrator]
  ORCH --> BROWSER[Playwright Browser Engine]
  ORCH --> SCORE[Scoring Engine]
  API --> DB[(SQLite)]
  BROWSER --> WEB[ChatGPT / Claude / Gemini]
```

## Quick Start (Local)

### 0) Prerequisites
- Python 3.10+
- Node.js 20+
- npm 10+

### 1) Backend setup
From repo root:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
python -m playwright install chromium
```

### 2) Start backend API
From repo root:
```bash
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
```

Health check:
```bash
curl http://localhost:8000/health
```
Expected response:
```json
{"ok": true}
```

### 3) Frontend setup + run
In another terminal:
```bash
cd frontend
npm install
npm run dev -- --host 0.0.0.0 --port 5173
```

Open: `http://localhost:5173`

### 4) Run a benchmark
- Click **Start Benchmark Run** in the UI.
- Or create a run via API:
```bash
curl -X POST http://localhost:8000/api/runs \
  -H "Content-Type: application/json" \
  -d '{
    "model_targets": [
      {"name":"ChatGPT-Web","platform":"manual","url":"https://chat.openai.com"},
      {"name":"Claude-Web","platform":"manual","url":"https://claude.ai"},
      {"name":"Gemini-Web","platform":"manual","url":"https://gemini.google.com"}
    ],
    "config": {"limit": 24, "parallelism": 3, "randomize": true, "categories": [], "difficulties": []}
  }'
```

### 5) Inspect results
```bash
curl http://localhost:8000/api/runs
curl http://localhost:8000/api/leaderboard
curl http://localhost:8000/api/runs/1/export/json
curl http://localhost:8000/api/runs/1/export/csv
```

## Docker
```bash
docker compose up --build
```
Then open `http://localhost:5173` and `http://localhost:8000/health`.

## Core APIs
- `POST /api/runs` create test run
- `GET /api/runs` list archive/history
- `GET /api/runs/{id}` detailed run + per-test results
- `GET /api/runs/{id}/export/json`
- `GET /api/runs/{id}/export/csv`
- `GET /api/leaderboard`

See `docs/API.md` and `docs/USER_GUIDE.md`.
