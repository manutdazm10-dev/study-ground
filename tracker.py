import json
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_LOG_FILE = Path("study_log.json")


def append_study_event(event: dict, log_file: Path = DEFAULT_LOG_FILE) -> dict:
    """Append a query/quiz event to study_log.json using atomic write."""
    records = []
    if log_file.exists():
        try:
            loaded = json.loads(log_file.read_text(encoding="utf-8"))
            if isinstance(loaded, list):
                records = loaded
        except json.JSONDecodeError:
            records = []

    record = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        **event,
    }
    records.append(record)

    tmp_file = log_file.with_suffix(".tmp")
    tmp_file.write_text(json.dumps(records, indent=2), encoding="utf-8")
    tmp_file.replace(log_file)
    return record
