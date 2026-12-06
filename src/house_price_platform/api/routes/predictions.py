
from fastapi import APIRouter

from house_price_platform.ml.prediction import predict_house_price
from house_price_platform.schemas.prediction import (
    HousePredictionRequest,
    HousePredictionResponse,
)


router = APIRouter(
    prefix="/api",
    tags=["Predictions"],
)


@router.post(
    "/predict",
    response_model=HousePredictionResponse,
    summary="Predict house price",
    description="Predict a house price using the trained Linear Regression model.",
)
def predict_price(request: HousePredictionRequest):
    features = request.model_dump()

    result = predict_house_price(features)

    return result
