
from pydantic import BaseModel, ConfigDict, Field


class HousePredictionRequest(BaseModel):
    """Input schema for house price prediction."""

    model_config = ConfigDict(extra="forbid")

    bedrooms: float = Field(ge=0)
    bathrooms: float = Field(ge=0)
    sqft_living: float = Field(gt=0)
    sqft_lot: float = Field(ge=0)
    floors: float = Field(ge=0)
    waterfront: int = Field(ge=0, le=1)
    view: int = Field(ge=0, le=4)
    condition: int = Field(ge=1, le=5)
    sqft_basement: float = Field(ge=0)
    property_age: float = Field(ge=0)
    is_renovated: int = Field(ge=0, le=1)
    basement_ratio: float = Field(ge=0)
    city: str = Field(min_length=1)
    statezip: str = Field(min_length=1)


class HousePredictionResponse(BaseModel):
    """Output schema for house price prediction."""

    predicted_price: float
    currency: str
    model: str
