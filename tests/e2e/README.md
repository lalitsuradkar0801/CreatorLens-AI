# End-to-End Integration Test Plan (Appendix 3)

Run these 9 tests after pairwise integration is complete.

| # | Test | Steps | Expected Result |
|---|---|---|---|
| **T1** | Successful end-to-end | Upload a valid 3–5 min video with clear speech. | `queued -> processing -> completed`. Hook score + highlights shown. 9:16 MP4 Shorts play & download. |
| **T2** | Invalid video | Upload a `.txt` renamed to `.mp4` or a corrupt file. | `400/415 INVALID_VIDEO`. Friendly error in UI. Nothing sent to AI. |
| **T3** | Invalid timestamp | Feed a clip with `end_seconds > duration` or `end <= start`. | Rejected with `INVALID_TIMESTAMP` by backend & worker. Other valid clips continue. |
| **T4** | AI service failure | Stop `ai_service/` or force an error. | Backend retries, then marks job `failed` with `AI_SERVICE_ERROR`. UI shows error + retry. |
| **T5** | Video worker failure | Force failure on 1 clip (or stop worker). | Per-clip error stored; remaining clips complete (`partial`) or job `failed` if unreachable. |
| **T6** | Retry test | Make AI or worker fail once, then succeed. | Backend retries automatically and finishes `completed`; no duplicate Shorts. |
| **T7** | Empty analysis | Upload a silent video (0 highlights). | Analysis stored, job `completed` with `[]` Shorts. UI shows friendly empty state. |
| **T8** | Contract check | Run `python tests/contract_checks.py` on real AI & worker outputs. | All responses validate cleanly. |
| **T9** | Oversize upload | Upload a file larger than `MAX_UPLOAD_MB`. | `413 FILE_TOO_LARGE` and friendly UI message. |
