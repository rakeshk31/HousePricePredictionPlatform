
from functools import lru_cache
from pathlib import Path
from typing import Any, Mapping

import joblib
import numpy as np
import pandas as pd

from house_price_platform.ml.preprocessing import (
    NUMERIC_FEATURES,
    CATEGORICAL_FEATURES,
)


PROJECT_ROOT = Path(__file__).resolve().parents[3]

MODEL_PATH = (
    PROJECT_ROOT
    / "artifacts"
    / "models"
    / "linear_regression_pipeline.joblib"
)

FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES


@lru_cache(maxsize=1)
def load_prediction_bundle() -> dict:
    """
    Load the selected model and its fitted preprocessor once.

    The cache avoids loading the model from disk for every prediction.
    """

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Trained model not found: {MODEL_PATH}. "
            "Run the model training module first."
        )

    bundle = joblib.load(MODEL_PATH)

    required_keys = {"model", "preprocessor", "feature_names"}

    if not isinstance(bundle, dict):
        raise ValueError("Invalid model bundle format.")

    missing_keys = required_keys - bundle.keys()

    if missing_keys:
        raise ValueError(
            f"Model bundle is missing keys: {sorted(missing_keys)}"
        )

    return bundle


def validate_features(features: Mapping[str, Any]) -> None:
    """Validate incoming house features."""

    if not isinstance(features, Mapping):
        raise TypeError("Features must be provided as a dictionary.")

    missing_features = set(FEATURES) - set(features.keys())
    unexpected_features = set(features.keys()) - set(FEATURES)

    if missing_features:
        raise ValueError(
            f"Missing features: {sorted(missing_features)}"
        )

    if unexpected_features:
        raise ValueError(
            f"Unexpected features: {sorted(unexpected_features)}"
        )

    for feature in NUMERIC_FEATURES:
        try:
            value = float(features[feature])
        except (TypeError, ValueError):
            raise ValueError(
                f"{feature} must be a valid number."
            ) from None

        if not np.isfinite(value):
            raise ValueError(
                f"{feature} must be finite."
            )

    for feature in CATEGORICAL_FEATURES:
        value = features[feature]

        if not isinstance(value, str) or not value.strip():
            raise ValueError(
                f"{feature} must be a non-empty string."
            )


def predict_house_price(features: Mapping[str, Any]) -> dict:
    """
    Predict house price using the selected Linear Regression model.
    """

    # Step 1: Validate input
    validate_features(features)

    # Step 2: Create a one-row DataFrame with training feature names
    input_data = pd.DataFrame(
        [{
            feature: features[feature]
            for feature in FEATURES
        }],
        columns=FEATURES,
    )

    # Step 3: Load model bundle
    bundle = load_prediction_bundle()

    model = bundle["model"]
    preprocessor = bundle["preprocessor"]

    # Step 4: Apply the same preprocessing used during training
    transformed_data = preprocessor.transform(input_data)

    # Step 5: Generate prediction
    predicted_price = float(
        model.predict(transformed_data)[0]
    )

    return {
        "predicted_price": round(predicted_price, 2),
        "currency": "USD",
        "model": "Linear Regression",
    }
