
# Sovereign Browser Automation Agent — Final Build (Azure Cloud Shell Ready)

This repository contains a production-ready backend (FastAPI + Playwright + SQLite) and a frontend (Next.js) implementing anti-hallucination and persistent memory. It also includes **Dockerfiles** and an **Azure Cloud Shell deploy script** for Azure Container Apps.

## Components
- **backend/**: FastAPI API + Playwright controller + SQLite memory.
- **frontend/**: Next.js UI (Sovereign theme) with StatusBar, ReasoningLog, InputBar.
- **Dockerfiles**: `backend/Dockerfile`, `frontend/Dockerfile`.
- **scripts/**: `deploy_aca.sh` — one-shot deployment to Azure using Azure Container Registry builds (works from Cloud Shell).

## Quick Local Run
```bash
# Backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
python -m playwright install
uvicorn backend.app:app --host 0.0.0.0 --port 8080

# Frontend
cd frontend
npm install
npm run dev
```

## Azure Cloud Shell Deploy (Container Apps)
1. Upload this zip to **Azure Cloud Shell** and extract it.
2. Edit environment vars at the top of `scripts/deploy_aca.sh` if needed.
3. Run:
```bash
bash scripts/deploy_aca.sh
```

The script will:
- Create resource group, ACR, and Container Apps environment.
- Build images via `az acr build` (no local Docker needed).
- Deploy **sovereign-backend** (port 8080) and **sovereign-frontend** (port 3000).
- Print public FQDNs and configure the frontend to call the backend.

## Notes
- Backend exposes: `POST /command` and `GET /status`.
- Env: `HEADLESS=true` in container. Frontend will use `API_BASE` set by deploy script.
- DOM Distillation (Accessibility Tree) + Verify-before-act + State-change validation.
- SQLite file is inside container; for persistence use external storage later.

