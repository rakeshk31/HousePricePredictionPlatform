
from typing import Any

from fastapi import APIRouter, Query

from house_price_platform.persistence.history import read_pipeline_events

router = APIRouter(
    prefix="/api",
    tags=["Pipeline Monitoring"],
)


@router.get(
    "/pipeline/events",
    summary="Get pipeline execution events",
    description="Returns individual DataOps execution events.",
)
def get_pipeline_events(
    limit: int = Query(default=100, ge=1, le=500),
) -> dict[str, Any]:

    events = read_pipeline_events()

    # Exclude standalone logger tests and unrelated events.
    events = [
        event for event in events
        if event.get("flow_run_id")
    ]

    # Newest events first.
    events.sort(
        key=lambda event: event.get("recorded_at", ""),
        reverse=True,
    )

    return {
        "total_events": len(events),
        "returned_events": min(len(events), limit),
        "events": events[:limit],
    }
