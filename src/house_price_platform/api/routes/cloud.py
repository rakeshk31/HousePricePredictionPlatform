
from typing import Any

from fastapi import APIRouter, HTTPException

from house_price_platform.api.cloud_service import (
    get_prefect_cloud_deployment,
)


router = APIRouter(
    prefix="/api/cloud",
    tags=["Prefect Cloud"],
)


@router.get(
    "/deployment",
    summary="Get live Prefect Cloud deployment",
    description=(
        "Retrieves actual flow, deployment and schedule "
        "information from Prefect Cloud."
    ),
)
def get_cloud_deployment() -> dict[str, Any]:

    try:
        return get_prefect_cloud_deployment()

    except RuntimeError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc
