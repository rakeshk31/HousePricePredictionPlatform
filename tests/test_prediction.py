
import pandas as pd
import pytest

from house_price_platform.ml.prediction import (
    predict_house_price,
)
from house_price_platform.ml.preprocessing import (
    NUMERIC_FEATURES,
    CATEGORICAL_FEATURES,
)


@pytest.fixture
def valid_features():
    df = pd.read_csv(
        "data/processed/house_data_modeling.csv"
    )

    row = df.iloc[0]

    return {
        feature: row[feature]
        for feature in NUMERIC_FEATURES + CATEGORICAL_FEATURES
    }


def test_prediction_returns_valid_price(valid_features):
    result = predict_house_price(valid_features)

    assert isinstance(result["predicted_price"], float)
    assert result["predicted_price"] > 0
    assert result["currency"] == "USD"
    assert result["model"] == "Linear Regression"


def test_missing_feature_is_rejected(valid_features):
    features = valid_features.copy()
    features.pop("bedrooms")

    with pytest.raises(ValueError, match="Missing features"):
        predict_house_price(features)


def test_unexpected_feature_is_rejected(valid_features):
    features = valid_features.copy()
    features["unknown_feature"] = 100

    with pytest.raises(ValueError, match="Unexpected features"):
        predict_house_price(features)


def test_invalid_numeric_value_is_rejected(valid_features):
    features = valid_features.copy()
    features["bedrooms"] = "invalid"

    with pytest.raises(ValueError, match="bedrooms"):
        predict_house_price(features)


def test_empty_categorical_value_is_rejected(valid_features):
    features = valid_features.copy()
    features["city"] = ""

    with pytest.raises(ValueError, match="city"):
        predict_house_price(features)
