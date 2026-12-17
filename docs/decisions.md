# CreatorLens AI — Technical Decisions Log

Maintained by: Lalit (Project Head) — Task P8.  
Record every team agreement here so nobody gets blocked or builds conflicting assumptions.

---

## Pending Day-1 Decisions (Discuss & Lock in First Team Meeting)

| # | Question | Options | Proposed Default | Status |
|---|---|---|---|---|
| D1 | Is user Login/Register in scope for Demo 1? | `No login` vs `Simple email+password JWT` | No login for Demo 1; add later if ahead of schedule | **Pending team sign-off** |
| D2 | Should video processing start automatically after upload? | `Auto-start on POST /videos` vs `Manual POST /videos/{id}/process` | Auto-start on upload | **Pending team sign-off** |
| D3 | Maximum upload file size & allowed extensions? | `500 MB` vs `1 GB` vs `2 GB` | `500 MB` (`MAX_UPLOAD_MB=500`), `.mp4, .mov, .mkv, .webm` | **Pending team sign-off** |
| D4 | Confirm extended fields in `analysis.schema.json` | Include `hook.breakdown`, `hook.window_seconds`, `suggestions: [{type, text}]` | Include all (matches Appendix 1.5 & Tasks L2/N10) | **Pending team sign-off** |
| D5 | How should partial Video Worker failures (`status="partial"`) be treated? | Mark video `completed` with available Shorts vs `failed` | Mark `completed` if ≥ 1 Short succeeded, store per-clip errors | **Pending team sign-off** |
| D6 | Which LLM provider will `ai_service/` use? | `OpenAI API` vs `Groq` vs `Local Ollama / LM Studio` | OpenAI-compatible env config (`LLM_BASE_URL`, `LLM_MODEL`) | **Pending team sign-off** |
