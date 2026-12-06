from fastapi import APIRouter, HTTPException

from house_price_platform.api.services import (
    get_application_details,
    get_dataset_summary,
    get_model_metrics,
    get_pipeline_status,
)

router = APIRouter(prefix="/api", tags=["Application Monitoring"])


@router.get("/application")
def application_details():
    return get_application_details()


@router.get("/dataset/summary")
def dataset_summary():
    try:
        return get_dataset_summary()
    except (FileNotFoundError, KeyError, ValueError) as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/model/metrics")
def model_metrics():
    try:
        return get_model_metrics()
    except (FileNotFoundError, ValueError) as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/pipeline/status")
def pipeline_status():
    try:
        return get_pipeline_status()
    except (FileNotFoundError, ValueError) as error:
        raise HTTPException(status_code=500, detail=str(error))