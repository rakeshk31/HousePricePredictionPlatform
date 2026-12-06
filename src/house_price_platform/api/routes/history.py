
from typing import Any

from fastapi import APIRouter, Query

from house_price_platform.persistence.history import (
    build_pipeline_history,
)

router = APIRouter(
    prefix="/api",
    tags=["Pipeline Monitoring"],
)


@router.get(
    "/pipeline/history",
    summary="Get pipeline execution history",
    description=(
        "Returns recent DataOps executions, "
        "including stage status, duration and dataset metrics."
    ),
)
def get_pipeline_history(
    limit: int = Query(default=20, ge=1, le=100),
) -> dict[str, Any]:

    return build_pipeline_history(limit=limit)
