# CreatorLens AI — Pairwise Integration Guide

Integration happens **pair by pair** — never all four modules at once.

---

## Integration Order

1. **Pair 1: Frontend + Backend (Neha + Sanjog)**
   - Backend uses `AI_ADAPTER=mock` and `VIDEO_ADAPTER=mock`.
   - Frontend sets `VITE_USE_MOCK=false` and `VITE_API_BASE_URL=http://localhost:8000`.
   - Verify: upload, status polling (`queued -> processing -> completed`), analysis render, mock Shorts playback, error states.

2. **Pair 2: Backend + AI Service (Sanjog + Lalit)**
   - Start `ai_service/` on port `8001`: `uvicorn app.main:app --port 8001`.
   - Backend sets `AI_ADAPTER=http`, `AI_SERVICE_URL=http://localhost:8001`.
   - Verify: real `POST /v1/analyze` call on a short 1–2 min sample video; response validates against `shared/contracts/analysis.schema.json`.

3. **Pair 3: Backend + Video Worker (Sanjog + Mahesh)**
   - Start `video_worker/` on port `8002` (or agreed Python function/CLI).
   - Backend sets `VIDEO_ADAPTER=http`, `VIDEO_WORKER_URL=http://localhost:8002`.
   - Verify: single clip, multi-clip batch, `center_crop` & `fit_pad`, burned-in subtitles, playable `/media/short_*.mp4`.

4. **Full Pipeline & End-to-End Tests (`T1–T9`)**
   - Enable both `AI_ADAPTER=http` and `VIDEO_ADAPTER=http`.
   - Run all 9 test cases in `tests/e2e/README.md` and `python tests/contract_checks.py`.

---

## Demo Machine Startup Order

1. Start PostgreSQL service
2. Start AI Service (`uvicorn app.main:app --port 8001` inside `ai_service/`)
3. Start Video Worker (`uvicorn worker.api:app --port 8002` inside `video_worker/`)
4. Start Backend (`uvicorn app.main:app --port 8000` inside `backend/`)
5. Start Frontend (`npm run dev` inside `frontend/`)
