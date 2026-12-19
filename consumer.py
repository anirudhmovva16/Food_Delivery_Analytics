"""Consume JSONL events as a simple local stream consumer."""
import json
from pathlib import Path

def consume_stream(stream_path, store):
    applied = duplicates = 0
    with Path(stream_path).open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON at line {line_number}: {exc}") from exc
            was_applied, reason = store.process_event(event)
            if was_applied:
                applied += 1
            elif reason == "duplicate":
                duplicates += 1
    return {"records_read": applied + duplicates, "events_applied": applied, "duplicates_ignored": duplicates}
