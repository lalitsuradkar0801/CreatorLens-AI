# CreatorLens AI — Setup Guide

Follow the instructions for **your** module only, inside your own Git branch.

---

## 0. First-Time Git Setup (All 4 Members)

```bash
git clone <GITHUB_REPOSITORY_URL>
cd creatorlens-ai
```

Switch to your assigned branch before making any edits:
- **Neha (Frontend)**: `git switch -c neha/frontend`
- **Sanjog (Backend)**: `git switch -c sanjog/backend`
- **Mahesh (Video Processing)**: `git switch -c mahesh/video-processing`
- **Lalit (AI/ML + Project Head)**: `git switch -c lalit/ai-ml`

---

## 1. Frontend (`frontend/` — Neha)
- **Prerequisites**: Node.js LTS (20+) & npm
- **Setup**:
  ```bash
  cd frontend
  npm install
  # Copy VITE_API_BASE_URL and VITE_USE_MOCK=true into frontend/.env
  npm run dev
  ```
- **Runs on**: `http://localhost:5173`

---

## 2. Backend (`backend/` — Sanjog)
- **Prerequisites**: Python 3.11+, PostgreSQL (running locally or via Docker)
- **Setup**:
  ```bash
  cd backend
  python -m venv .venv
  .venv\Scripts\activate      # Windows
  pip install -r requirements.txt
  # Create PostgreSQL DB: creatorlens
  # Copy DATABASE_URL and backend vars into backend/.env
  alembic upgrade head
  uvicorn app.main:app --reload --port 8000
  ```
- **Runs on**: `http://localhost:8000` (Swagger UI: `http://localhost:8000/docs`)

---

## 3. AI Service (`ai_service/` — Lalit)
- **Prerequisites**: Python 3.11+, FFmpeg on PATH (optional audio extraction), LLM API key OR local Ollama/LM Studio
- **Setup**:
  ```bash
  cd ai_service
  python -m venv .venv
  .venv\Scripts\activate      # Windows
  pip install -r requirements.txt
  # Copy AI_SERVICE vars into ai_service/.env
  uvicorn app.main:app --port 8001
  ```
- **Runs on**: `http://localhost:8001` (Swagger UI: `http://localhost:8001/docs`)

---

## 4. Video Worker (`video_worker/` — Mahesh)
- **Prerequisites**: Python 3.11+, FFmpeg + FFprobe (full build with `libx264` and `libass`) on PATH
- **Verify FFmpeg**:
  ```bash
  ffmpeg -version
  ffprobe -version
  ```
- **Setup**:
  ```bash
  cd video_worker
  python -m venv .venv
  .venv\Scripts\activate      # Windows
  pip install -r requirements.txt
  ```
- **Runs via**: `python -m worker.cli samples/sample_job.json` or HTTP wrapper on `http://localhost:8002`

---

## 5. Contract Validation (Any Member)
```bash
pip install jsonschema
python tests/contract_checks.py
```
