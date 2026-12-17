"""
CreatorLens AI — Shared Contract & Timestamp Validator (Task P11)

Validates JSON payloads against shared/contracts/*.schema.json and verifies
all mandatory timestamp rules (seconds, start >= 0, end > start, end <= duration,
no overlapping highlights).

Usage:
    python tests/contract_checks.py
"""
import json
import sys
from pathlib import Path

try:
    import jsonschema
except ImportError:
    print("Missing dependency: install with `pip install jsonschema`")
    sys.exit(1)

ROOT = Path(__file__).resolve().parent.parent
CONTRACTS = ROOT / "shared" / "contracts"
EXAMPLES = CONTRACTS / "examples"


def check_interval(start: float, end: float, duration: float, label: str) -> list[str]:
    errors = []
    if start < 0:
        errors.append(f"{label}: start_seconds ({start}) < 0")
    if end <= start:
        errors.append(f"{label}: end_seconds ({end}) <= start_seconds ({start})")
    if end > duration:
        errors.append(f"{label}: end_seconds ({end}) > source_duration_seconds ({duration})")
    return errors


def check_analysis(data: dict, schema: dict) -> list[str]:
    errors = []
    try:
        jsonschema.validate(instance=data, schema=schema)
    except jsonschema.ValidationError as exc:
        errors.append(f"Schema validation error: {exc.message}")
        return errors

    duration = data["source_duration_seconds"]
    for i, seg in enumerate(data.get("transcript", [])):
        errors.extend(check_interval(seg["start_seconds"], seg["end_seconds"], duration, f"transcript[{i}]"))

    highlights = data.get("highlights", [])
    for i, hl in enumerate(highlights):
        errors.extend(check_interval(hl["start_seconds"], hl["end_seconds"], duration, f"highlights[{i}]"))

    # Check non-overlapping highlights (tolerance 1.0s)
    sorted_hl = sorted(highlights, key=lambda h: h["start_seconds"])
    for i in range(len(sorted_hl) - 1):
        curr, nxt = sorted_hl[i], sorted_hl[i + 1]
        if nxt["start_seconds"] < curr["end_seconds"] - 1.0:
            errors.append(
                f"Overlapping highlights: {curr.get('highlight_id', i)} "
                f"({curr['start_seconds']}-{curr['end_seconds']}) and "
                f"{nxt.get('highlight_id', i + 1)} ({nxt['start_seconds']}-{nxt['end_seconds']})"
            )
    return errors


def check_video_job(data: dict, schema: dict) -> list[str]:
    errors = []
    try:
        jsonschema.validate(instance=data, schema=schema)
    except jsonschema.ValidationError as exc:
        errors.append(f"Schema validation error: {exc.message}")
        return errors

    # If it's a job request (has source_duration_seconds and clips)
    if "source_duration_seconds" in data:
        duration = data["source_duration_seconds"]
        for i, clip in enumerate(data.get("clips", [])):
            errors.extend(check_interval(clip["start_seconds"], clip["end_seconds"], duration, f"clips[{i}]"))
            for j, sub in enumerate(clip.get("subtitle_segments", [])):
                errors.extend(
                    check_interval(sub["start_seconds"], sub["end_seconds"], duration, f"clips[{i}].subtitle[{j}]")
                )
    return errors


def main() -> int:
    analysis_schema = json.loads((CONTRACTS / "analysis.schema.json").read_text(encoding="utf-8"))
    video_job_schema = json.loads((CONTRACTS / "video-job.schema.json").read_text(encoding="utf-8"))

    checks = [
        ("examples/analysis.example.json", EXAMPLES / "analysis.example.json", analysis_schema, check_analysis),
        ("examples/video-job-request.example.json", EXAMPLES / "video-job-request.example.json", video_job_schema, check_video_job),
        ("examples/video-job-result.example.json", EXAMPLES / "video-job-result.example.json", video_job_schema, check_video_job),
    ]

    all_ok = True
    for name, path, schema, fn in checks:
        payload = json.loads(path.read_text(encoding="utf-8"))
        errs = fn(payload, schema)
        if errs:
            all_ok = False
            print(f"[FAIL] {name}")
            for e in errs:
                print(f"  - {e}")
        else:
            print(f"[PASS] {name}")

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
