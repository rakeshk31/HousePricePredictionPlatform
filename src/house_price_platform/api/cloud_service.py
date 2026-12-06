
from typing import Any

from prefect.client.orchestration import get_client


DEPLOYMENT_ID = "369e6064-0435-4b03-89c8-8a552f59f65b"


def get_prefect_cloud_deployment() -> dict[str, Any]:
    """
    Retrieve live flow and deployment information
    from the authenticated Prefect Cloud workspace.
    """

    try:
        with get_client(sync_client=True) as client:

            deployment = client.read_deployment(DEPLOYMENT_ID)
            flow = client.read_flow(deployment.flow_id)

            schedules = []

            for schedule_entry in deployment.schedules:
                schedule = schedule_entry.schedule

                schedule_details = {
                    "schedule_id": str(schedule_entry.id),
                    "active": schedule_entry.active,
                    "interval_seconds": (
                        schedule.interval
                        if hasattr(schedule, "interval")
                        else None
                    ),
                    "timezone": (
                        schedule.timezone
                        if hasattr(schedule, "timezone")
                        else None
                    ),
                }

                schedules.append(schedule_details)

            return {
                "source": "Prefect Cloud API",
                "connection_status": "connected",
                "flow": {
                    "name": flow.name,
                    "id": str(flow.id),
                },
                "deployment": {
                    "name": deployment.name,
                    "id": str(deployment.id),
                    "paused": deployment.paused,
                    "tags": deployment.tags,
                },
                "schedules": schedules,
            }

    except Exception as exc:
        raise RuntimeError(
            f"Unable to retrieve Prefect Cloud deployment: {exc}"
        ) from exc
