
import json
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]

LOG_DIRECTORY = PROJECT_ROOT / "logs"
EVENT_LOG_PATH = LOG_DIRECTORY / "pipeline_events.jsonl"


def append_pipeline_event(event: dict) -> None:
    """
    Append one structured pipeline event to the JSONL event log.
    """

    if not isinstance(event, dict):
        raise TypeError("Pipeline event must be a dictionary.")

    LOG_DIRECTORY.mkdir(parents=True, exist_ok=True)

    event_record = {
        **event,
        "recorded_at": datetime.now(timezone.utc).isoformat(),
    }

    with EVENT_LOG_PATH.open("a", encoding="utf-8") as log_file:
        log_file.write(
            json.dumps(event_record, ensure_ascii=False, default=str) + "\n"
        )
