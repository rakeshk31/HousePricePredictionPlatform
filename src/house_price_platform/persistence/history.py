
import json
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[3]
EVENT_LOG_PATH = PROJECT_ROOT / "logs" / "pipeline_events.jsonl"


def read_pipeline_events() -> list[dict[str, Any]]:
    """
    Read structured pipeline events from the JSONL log.
    """

    if not EVENT_LOG_PATH.exists():
        return []

    events = []

    with EVENT_LOG_PATH.open("r", encoding="utf-8") as log_file:
        for line_number, line in enumerate(log_file, start=1):
            if not line.strip():
                continue

            try:
                event = json.loads(line)

                if isinstance(event, dict):
                    events.append(event)

            except json.JSONDecodeError:
                # Ignore malformed records but continue reading history.
                continue

    return events


def build_pipeline_history(limit: int = 20) -> dict[str, Any]:
    """
    Group events by Prefect flow-run ID and build execution summaries.
    """

    if limit < 1:
        raise ValueError("limit must be greater than zero.")

    events = read_pipeline_events()

    grouped_runs: dict[str, list[dict[str, Any]]] = {}

    for event in events:
        flow_run_id = event.get("flow_run_id")

        # Ignore standalone logger tests or unrelated events.
        if not flow_run_id:
            continue

        grouped_runs.setdefault(flow_run_id, []).append(event)

    runs = []

    for flow_run_id, run_events in grouped_runs.items():

        # Order events by their recorded timestamp.
        run_events.sort(
            key=lambda event: event.get("recorded_at", "")
        )

        flow_started = next(
            (
                event for event in run_events
                if event.get("event_type") == "flow_started"
            ),
            {},
        )

        flow_finished = next(
            (
                event for event in reversed(run_events)
                if event.get("event_type") in {
                    "flow_completed",
                    "flow_failed",
                }
            ),
            {},
        )

        stages = {}
        metrics = {}

        for event in run_events:

            event_type = event.get("event_type")
            stage_name = event.get("stage")

            if stage_name and event_type in {
                "stage_started",
                "stage_completed",
                "stage_failed",
            }:
                stages[stage_name] = {
                    "status": event.get("status"),
                    "duration_seconds": event.get("duration_seconds"),
                    "details": event.get("details"),
                    "error": event.get("error"),
                }

                if event_type == "stage_completed":
                    details = event.get("details", {})

                    if stage_name == "ingestion":
                        metrics.update({
                            "raw_rows": details.get("rows"),
                            "columns": details.get("columns"),
                            "duplicates": details.get("duplicates"),
                            "missing_values": details.get("missing_values"),
                        })

                    elif stage_name == "preprocessing":
                        metrics.update({
                            "processed_rows": details.get("final_rows"),
                            "rows_removed": details.get("rows_removed"),
                        })

                    elif stage_name == "eda":
                        metrics["eda_files_modified"] = details.get(
                            "file_count"
                        )

        if flow_finished:
            run_status = flow_finished.get("status")
        elif any(
            event.get("event_type") == "flow_started"
            for event in run_events
        ):
            run_status = "running"
        else:
            run_status = "unknown"

        runs.append({
            "flow_run_id": flow_run_id,
            "flow_name": flow_started.get("flow_name"),
            "status": run_status,
            "started_at": flow_started.get("recorded_at"),
            "finished_at": flow_finished.get("recorded_at"),
            "duration_seconds": flow_finished.get("duration_seconds"),
            "stages": stages,
            "metrics": metrics,
        })

    # Newest execution first.
    runs.sort(
        key=lambda run: run.get("started_at") or "",
        reverse=True,
    )

    return {
        "total_runs": len(runs),
        "returned_runs": min(len(runs), limit),
        "runs": runs[:limit],
    }
