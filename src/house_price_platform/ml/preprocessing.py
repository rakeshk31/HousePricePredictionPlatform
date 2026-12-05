
from pathlib import Path
import json

import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATA_PATH = (
    PROJECT_ROOT / "data" / "processed" / "house_data_modeling.csv"
)

ARTIFACT_DIR = PROJECT_ROOT / "artifacts" / "preprocessing"


TARGET = "price"

# Deliberately selected numerical features.
NUMERIC_FEATURES = [
    "bedrooms",
    "bathrooms",
    "sqft_living",
    "sqft_lot",
    "floors",
    "waterfront",
    "view",
    "condition",
    "sqft_basement",
    "property_age",
    "is_renovated",
    "basement_ratio",
]

# Location features.
CATEGORICAL_FEATURES = [
    "city",
    "statezip",
]


def load_modelling_data():

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Modelling dataset not found: {DATA_PATH}"
        )

    df = pd.read_csv(DATA_PATH)

    if df.empty:
        raise ValueError("Modelling dataset is empty.")

    if TARGET not in df.columns:
        raise ValueError(f"Target column '{TARGET}' not found.")

    expected_features = NUMERIC_FEATURES + CATEGORICAL_FEATURES

    missing_columns = [
        column for column in expected_features
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required feature columns: {missing_columns}"
        )

    if df[TARGET].isna().any():
        raise ValueError("Target variable contains missing values.")

    if (df[TARGET] <= 0).any():
        raise ValueError(
            "Target variable contains zero or negative prices."
        )

    return df


def build_linear_regression_preprocessor():

    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore")),
    ])

    return ColumnTransformer([
        ("numeric", numeric_pipeline, NUMERIC_FEATURES),
        ("categorical", categorical_pipeline, CATEGORICAL_FEATURES),
    ])


def build_random_forest_preprocessor():

    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore")),
    ])

    return ColumnTransformer([
        ("numeric", numeric_pipeline, NUMERIC_FEATURES),
        ("categorical", categorical_pipeline, CATEGORICAL_FEATURES),
    ])


def prepare_ml_data():

    print("\nStarting ML preprocessing...")

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

    df = load_modelling_data()

    X = df[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y = df[TARGET]

    # Split before fitting any preprocessing transformations.
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
    )

    # Linear Regression preprocessing.
    linear_preprocessor = build_linear_regression_preprocessor()

    X_train_linear = linear_preprocessor.fit_transform(X_train)
    X_test_linear = linear_preprocessor.transform(X_test)

    # Random Forest preprocessing.
    rf_preprocessor = build_random_forest_preprocessor()

    X_train_rf = rf_preprocessor.fit_transform(X_train)
    X_test_rf = rf_preprocessor.transform(X_test)

    # Obtain transformed feature names.
    linear_feature_names = (
        linear_preprocessor.get_feature_names_out().tolist()
    )

    rf_feature_names = (
        rf_preprocessor.get_feature_names_out().tolist()
    )

    # Persist fitted preprocessing configurations.
    joblib.dump(
        linear_preprocessor,
        ARTIFACT_DIR / "linear_preprocessor.joblib",
    )

    joblib.dump(
        rf_preprocessor,
        ARTIFACT_DIR / "random_forest_preprocessor.joblib",
    )

    # Save the train/test row identifiers for reproducibility.
    split_manifest = pd.DataFrame({
        "row_index": list(X_train.index) + list(X_test.index),
        "split": (
            ["train"] * len(X_train) +
            ["test"] * len(X_test)
        ),
    })

    split_manifest.to_csv(
        ARTIFACT_DIR / "train_test_split_manifest.csv",
        index=False,
    )

    summary = {
        "dataset_rows": int(len(df)),
        "training_rows": int(len(X_train)),
        "testing_rows": int(len(X_test)),
        "test_size": 0.20,
        "random_state": 42,
        "target": TARGET,
        "numeric_features": NUMERIC_FEATURES,
        "categorical_features": CATEGORICAL_FEATURES,
        "linear_regression": {
            "train_shape": list(X_train_linear.shape),
            "test_shape": list(X_test_linear.shape),
            "transformed_feature_count": len(linear_feature_names),
        },
        "random_forest": {
            "train_shape": list(X_train_rf.shape),
            "test_shape": list(X_test_rf.shape),
            "transformed_feature_count": len(rf_feature_names),
        },
        "leakage_prevention": (
            "Preprocessors were fitted only on training data."
        ),
    }

    with open(
        ARTIFACT_DIR / "preprocessing_summary.json",
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(summary, file, indent=4)

    print("\n========== PREPROCESSING SUMMARY ==========")

    print("Dataset rows:", len(df))
    print("Training rows:", len(X_train))
    print("Testing rows:", len(X_test))

    print("\nNumerical features:", len(NUMERIC_FEATURES))
    print("Categorical features:", len(CATEGORICAL_FEATURES))

    print("\nLinear Regression:")
    print("Training matrix:", X_train_linear.shape)
    print("Testing matrix:", X_test_linear.shape)

    print("\nRandom Forest:")
    print("Training matrix:", X_train_rf.shape)
    print("Testing matrix:", X_test_rf.shape)

    print("\nPreprocessing artifacts saved to:", ARTIFACT_DIR)

    print("\nML preprocessing completed successfully.")

    return {
        "X_train_linear": X_train_linear,
        "X_test_linear": X_test_linear,
        "X_train_rf": X_train_rf,
        "X_test_rf": X_test_rf,
        "y_train": y_train,
        "y_test": y_test,
        "linear_preprocessor": linear_preprocessor,
        "rf_preprocessor": rf_preprocessor,
        "linear_feature_names": linear_feature_names,
        "rf_feature_names": rf_feature_names,
    }


if __name__ == "__main__":
    prepare_ml_data()
