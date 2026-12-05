
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATA_PATH = (
    PROJECT_ROOT / "data" / "processed" / "house_data_cleaned.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "artifacts" / "eda"


def load_data():
    df = pd.read_csv(DATA_PATH)

    if df.empty:
        raise ValueError("Processed dataset is empty.")

    return df


def categorical_analysis(df):
    """Analyse categorical features and their relationship with price."""

    print("\n========== CATEGORICAL ANALYSIS ==========")

    for column in ["city", "statezip"]:
        summary = (
            df.groupby(column)["price"]
            .agg(["count", "mean", "median"])
            .sort_values("count", ascending=False)
        )

        summary.to_csv(
            OUTPUT_DIR / f"{column}_price_summary.csv"
        )

        top_categories = summary.head(10)

        print(f"\nTop 10 categories by record count: {column}")
        print(top_categories.round(2).to_string())

        plt.figure(figsize=(11, 6))

        sns.barplot(
            data=top_categories.reset_index(),
            x="mean",
            y=column
        )

        plt.title(f"Average House Price - Top 10 {column} Categories")
        plt.xlabel("Average Price")
        plt.ylabel(column)
        plt.tight_layout()

        plt.savefig(
            OUTPUT_DIR / f"{column}_average_price.png",
            dpi=150
        )

        plt.close()


def binning_analysis(df):
    """Group continuous features into meaningful intervals."""

    print("\n========== BINNING ANALYSIS ==========")

    # Property age groups
    df["property_age_group"] = pd.cut(
        df["property_age"],
        bins=[-1, 10, 25, 50, 75, 200],
        labels=[
            "0-10 years",
            "11-25 years",
            "26-50 years",
            "51-75 years",
            "Above 75 years"
        ]
    )

    # Living area groups based on quantiles
    df["living_area_group"] = pd.qcut(
        df["sqft_living"],
        q=4,
        labels=[
            "Small",
            "Medium",
            "Large",
            "Very Large"
        ],
        duplicates="drop"
    )

    for column in ["property_age_group", "living_area_group"]:
        summary = (
            df.groupby(column, observed=False)["price"]
            .agg(["count", "mean", "median"])
        )

        summary.to_csv(
            OUTPUT_DIR / f"{column}_price_summary.csv"
        )

        print(f"\n{column}")
        print(summary.round(2).to_string())

    # Visualise price across property age groups
    plt.figure(figsize=(10, 5))

    sns.boxplot(
        data=df,
        x="property_age_group",
        y="price"
    )

    plt.title("House Price by Property Age Group")
    plt.xlabel("Property Age Group")
    plt.ylabel("Price")
    plt.xticks(rotation=20)
    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "price_by_property_age_group.png",
        dpi=150
    )

    plt.close()


def feature_importance_analysis(df):
    """Train a Random Forest baseline to estimate feature importance."""

    print("\n========== FEATURE IMPORTANCE ==========")

    # Exclude target, transaction date and high-cardinality street field
    X = df.drop(
        columns=["price", "date", "street"]
    )

    y = df["price"]

    numeric_features = X.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_features = X.select_dtypes(
        exclude="number"
    ).columns.tolist()

    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median"))
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    preprocessor = ColumnTransformer([
        ("numeric", numeric_pipeline, numeric_features),
        ("categorical", categorical_pipeline, categorical_features)
    ])

    model_pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("model", RandomForestRegressor(
            n_estimators=200,
            random_state=42,
            n_jobs=-1
        ))
    ])

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42
    )

    model_pipeline.fit(X_train, y_train)

    # Extract transformed feature names
    transformed_names = (
        model_pipeline
        .named_steps["preprocessor"]
        .get_feature_names_out()
    )

    importances = (
        model_pipeline
        .named_steps["model"]
        .feature_importances_
    )

    importance_df = pd.DataFrame({
        "feature": transformed_names,
        "importance": importances
    })

    importance_df = importance_df.sort_values(
        "importance",
        ascending=False
    )

    importance_df.to_csv(
        OUTPUT_DIR / "feature_importance.csv",
        index=False
    )

    top_features = importance_df.head(15)

    print("\nTop 15 important features:")
    print(top_features.to_string(index=False))

    plt.figure(figsize=(11, 7))

    sns.barplot(
        data=top_features,
        x="importance",
        y="feature"
    )

    plt.title("Random Forest Feature Importance")
    plt.xlabel("Importance")
    plt.ylabel("Feature")
    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "feature_importance.png",
        dpi=150
    )

    plt.close()


def run_advanced_eda():

    print("\nStarting Advanced EDA...")

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    df = load_data()

    categorical_analysis(df)
    binning_analysis(df)
    feature_importance_analysis(df)

    print("\nAdvanced EDA completed successfully.")
    print("Output directory:", OUTPUT_DIR)


if __name__ == "__main__":
    run_advanced_eda()
