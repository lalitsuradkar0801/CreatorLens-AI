# CreatorLens AI — Shared API and Data Contracts

**Contract version**: `1.0 (Proposed — pending Day-1 team approval)`  
**Maintained by**: Lalit (Project Head)  
**Rule**: No member may change a contract alone. Changes require: GitHub Issue → Team Discussion → Pull Request updating this file → Notify all 4 members.

---

## 1. Mandatory Timestamp Rules (All 4 Modules)

All timestamps in every shared JSON (`transcript`, `highlights`, `subtitle_segments`, `clips`) MUST be:
- **Unit**: Decimal **SECONDS** (`float`), measured from the beginning of the **ORIGINAL uploaded video** (e.g., `130.5`).
- **Field names**: `start_seconds` and `end_seconds` (never `ms`, `milliseconds`, `frame`, or `"HH:MM:SS"` in shared JSON).
- **Validity constraints**:
  - `start_seconds >= 0`
  - `end_seconds > start_seconds`
  - `end_seconds <= source_duration_seconds`
- **Triple validation**:
  1. **Lalit (`ai_service/`)**: enforces rules and clip duration limits (`15–60s` default) before returning JSON.
  2. **Sanjog (`backend/`)**: re-validates intervals before sending jobs to `video_worker/`.
  3. **Mahesh (`video_worker/`)**: validates a third time and rejects invalid clips with `INVALID_TIMESTAMP`.
- **Display & Subtitles**:
  - **Neha (`frontend/`)** converts seconds to `mm:ss` for UI display only.
  - **Mahesh (`video_worker/`)** converts `subtitle_segments` to clip-relative time (`subtitle_time - clip.start_seconds`) when writing `.ass`/`.srt` files.

---

## 2. Public REST API (`Frontend <-> Backend`, Port `8000`)

Field names in all JSON payloads use `snake_case`.

| Purpose | Method & Path | Request | Success Response |
|---|---|---|---|
| Upload video | `POST /api/v1/videos` | `multipart/form-data` (`video` file) | `201 Created` `{video_id, status, filename}` |
| Check status | `GET /api/v1/videos/{video_id}/status` | None | `200 OK` `{video_id, status, stage, progress}` |
| Get analysis | `GET /api/v1/videos/{video_id}/analysis` | None | `200 OK` `{video_id, source_duration_seconds, transcript, hook, highlights, suggestions}` |
| Get Shorts | `GET /api/v1/videos/{video_id}/shorts` | None | `200 OK` `{shorts: [...]}` |
| List videos (extra) | `GET /api/v1/videos` | None | `200 OK` list of video summaries |
| Video detail (extra) | `GET /api/v1/videos/{video_id}` | None | `200 OK` video metadata |
| Health check | `GET /health` | None | `200 OK` `{"status": "ok"}` |

### Example: `POST /api/v1/videos` → `201`
```json
{
  "video_id": "vid_123",
  "status": "uploaded",
  "filename": "sample.mp4"
}
```

### Example: `GET /api/v1/videos/{video_id}/status` → `200`
```json
{
  "video_id": "vid_123",
  "status": "processing",
  "stage": "transcription",
  "progress": 35
}
```

### Example: `GET /api/v1/videos/{video_id}/analysis` → `200`
Matches `shared/contracts/analysis.schema.json` (see `shared/contracts/examples/analysis.example.json`).

### Example: `GET /api/v1/videos/{video_id}/shorts` → `200`
```json
{
  "shorts": [
    {
      "short_id": "short_1",
      "status": "completed",
      "asset_url": "/media/short_1.mp4",
      "duration_seconds": 25.0,
      "aspect_ratio": "9:16"
    }
  ]
}
```

---

## 3. Status & Stage Lifecycle

### Allowed `status` values
- `uploaded`: File received and stored; processing not started yet.
- `queued`: Processing job created and waiting.
- `processing`: Job is running; check `stage` for current step.
- `completed`: All stages finished successfully.
- `failed`: A stage failed and retries are exhausted; `error` is stored.

**Progression**: `uploaded -> queued -> processing -> completed | failed` (failed jobs may retry back to `queued`).

### Allowed `stage` values & suggested `progress` (0–100)
- `uploading`
- `transcription` (`0–40`)
- `analysis` (`40–60`)
- `generating_shorts` (`60–85`)
- `exporting` (`85–100`)

---

## 4. Standard Error Format (All Modules)

```json
{
  "error": {
    "code": "INVALID_VIDEO",
    "message": "The uploaded video format is not supported."
  }
}
```

| Code | HTTP Status | Meaning |
|---|---|---|
| `INVALID_VIDEO` | `400` / `415` | Unsupported or unreadable video file |
| `FILE_TOO_LARGE` | `413` | File exceeds allowed upload limit |
| `VIDEO_NOT_FOUND` | `404` | Unknown `video_id` |
| `NOT_READY` | `409` | Analysis or Shorts requested before completion |
| `INVALID_TIMESTAMP` | `422` | Clip violates timestamp rules |
| `AI_SERVICE_ERROR` | `502` | AI service failed or returned invalid output |
| `VIDEO_WORKER_ERROR` | `502` | Video worker failed |
| `INTERNAL_ERROR` | `500` | Unexpected server error |

---

## 5. Internal Service Contracts

### 5.1 Backend → AI Service (`POST http://localhost:8001/v1/analyze`)
- **Timeout**: `900s` (15 minutes, configurable). Retry up to 2 times on timeout/5xx only.
- **Request**:
```json
{
  "video_id": "vid_123",
  "source_path": "storage/videos/vid_123/original.mp4",
  "options": {
    "hook_window_seconds": 30,
    "min_clip_seconds": 15,
    "max_clip_seconds": 60,
    "max_highlights": 5,
    "language": null
  }
}
```
- **Response (`200`)**: Must validate against `shared/contracts/analysis.schema.json`.
- **Health**: `GET http://localhost:8001/health` → `{"status": "ok"}`.

### 5.2 Backend → Video Worker (`POST http://localhost:8002/v1/jobs` or `process_job`)
- **Timeout**: `600s + 120s * num_clips` (configurable). Retry up to 2 times on timeout/5xx only.
- **Idempotency**: Re-sending the same `job_id` must overwrite `{output_dir}/{video_id}/{short_id}.mp4` cleanly without creating duplicates.
- **Reframe modes**: `center_crop` (fill 9:16 frame, crop sides) or `fit_pad` (fit full frame with black bars).
- **Job-level `status`**: `completed`, `partial` (some clips failed), or `failed`.
- **Request & Result**: Must validate against `shared/contracts/video-job.schema.json`.
- **Health**: `GET http://localhost:8002/health` → `{"status": "ok"}`.

---

## 6. Change Log

| Version | Date | Author | Summary |
|---|---|---|---|
| `1.0` | Initial | Lalit | Initial proposed contracts from Module Handbooks (Appendix 1) |
