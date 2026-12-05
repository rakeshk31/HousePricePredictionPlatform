
from pathlib import Path
import json

import joblib
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from house_price_platform.ml.preprocessing import prepare_ml_data


PROJECT_ROOT = Path(__file__).resolve().parents[3]
MODEL_DIR = PROJECT_ROOT / "artifacts" / "models"
METRICS_PATH = PROJECT_ROOT / "artifacts" / "model_metrics.json"


def evaluate_model(model_name, y_actual, y_predicted):
    """Calculate regression evaluation metrics."""

    return {
        "model": model_name,
        "mae": round(float(mean_absolute_error(y_actual, y_predicted)), 2),
        "rmse": round(float(np.sqrt(mean_squared_error(y_actual, y_predicted))), 2),
        "r2": round(float(r2_score(y_actual, y_predicted)), 4),
    }


def train_and_evaluate_models():

    print("\nStarting model training...")

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    # Step 1: Prepare training and testing data
    data = prepare_ml_data()

    X_train_linear = data["X_train_linear"]
    X_test_linear = data["X_test_linear"]
    X_train_rf = data["X_train_rf"]
    X_test_rf = data["X_test_rf"]
    y_train = data["y_train"]
    y_test = data["y_test"]

    # Step 2: Train Linear Regression
    print("\nTraining Linear Regression...")

    linear_model = LinearRegression()
    linear_model.fit(X_train_linear, y_train)

    linear_predictions = linear_model.predict(X_test_linear)

    linear_metrics = evaluate_model(
        "Linear Regression",
        y_test,
        linear_predictions
    )

    # Step 3: Train Random Forest
    print("\nTraining Random Forest...")

    rf_model = RandomForestRegressor(
        n_estimators=200,
        max_depth=None,
        min_samples_split=2,
        min_samples_leaf=1,
        random_state=42,
        n_jobs=-1
    )

    rf_model.fit(X_train_rf, y_train)

    rf_predictions = rf_model.predict(X_test_rf)

    rf_metrics = evaluate_model(
        "Random Forest",
        y_test,
        rf_predictions
    )

    # Step 4: Compare models
    results = [linear_metrics, rf_metrics]

    best_model_metrics = min(
        results,
        key=lambda result: result["rmse"]
    )

    # Step 5: Save trained models and their preprocessors together
    joblib.dump(
        {
            "model": linear_model,
            "preprocessor": data["linear_preprocessor"],
            "feature_names": data["linear_feature_names"],
        },
        MODEL_DIR / "linear_regression_pipeline.joblib"
    )

    joblib.dump(
        {
            "model": rf_model,
            "preprocessor": data["rf_preprocessor"],
            "feature_names": data["rf_feature_names"],
        },
        MODEL_DIR / "random_forest_pipeline.joblib"
    )

    # Step 6: Save evaluation report
    evaluation_report = {
        "dataset_rows": 4547,
        "training_rows": len(y_train),
        "testing_rows": len(y_test),
        "evaluation_metric": "RMSE",
        "models": results,
        "best_model": best_model_metrics["model"],
    }

    with open(METRICS_PATH, "w", encoding="utf-8") as file:
        json.dump(evaluation_report, file, indent=4)

    # Step 7: Display results
    print("\n========== MODEL EVALUATION ==========")

    for result in results:
        print(f"\n{result['model']}")
        print(f"MAE : ${result['mae']:,.2f}")
        print(f"RMSE: ${result['rmse']:,.2f}")
        print(f"R²  : {result['r2']:.4f}")

    print("\n======================================")
    print(f"Best model by RMSE: {best_model_metrics['model']}")
    print(f"\nModels saved to: {MODEL_DIR}")
    print(f"Metrics saved to: {METRICS_PATH}")

    return evaluation_report


if __name__ == "__main__":
    train_and_evaluate_models()
