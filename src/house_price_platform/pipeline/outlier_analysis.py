
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATA_PATH = (
    PROJECT_ROOT / "data" / "processed" / "house_data_cleaned.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "artifacts" / "eda" / "outliers"


NUMERIC_FEATURES = [
    "price",
    "sqft_living",
    "sqft_lot",
    "sqft_basement",
    "bedrooms",
    "bathrooms",
]


def load_data():
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Processed dataset not found: {DATA_PATH}"
        )

    return pd.read_csv(DATA_PATH)


def calculate_iqr_bounds(series):

    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)

    iqr = q3 - q1

    lower_bound = q1 - (1.5 * iqr)
    upper_bound = q3 + (1.5 * iqr)

    return q1, q3, iqr, lower_bound, upper_bound


def analyse_outliers(df):

    results = []

    for column in NUMERIC_FEATURES:

        series = df[column].dropna()

        q1, q3, iqr, lower, upper = calculate_iqr_bounds(series)

        outlier_mask = (
            (series < lower) |
            (series > upper)
        )

        results.append({
            "feature": column,
            "q1": q1,
            "q3": q3,
            "iqr": iqr,
            "lower_bound": lower,
            "upper_bound": upper,
            "minimum": series.min(),
            "maximum": series.max(),
            "outlier_count": int(outlier_mask.sum()),
            "outlier_percentage": (
                float(outlier_mask.mean() * 100)
            ),
            "p95": series.quantile(0.95),
            "p99": series.quantile(0.99),
            "p995": series.quantile(0.995),
        })

    return pd.DataFrame(results)


def generate_boxplots(df):

    for column in NUMERIC_FEATURES:

        plt.figure(figsize=(9, 4))

        sns.boxplot(x=df[column])

        plt.title(f"Outlier Assessment: {column}")
        plt.xlabel(column)
        plt.tight_layout()

        plt.savefig(
            OUTPUT_DIR / f"{column}_outlier_boxplot.png",
            dpi=150
        )

        plt.close()


def inspect_extreme_records(df):

    print("\n========== EXTREME PRICE RECORDS ==========")

    extreme_prices = df.nlargest(
        10, "price"
    )

    columns = [
        "price",
        "bedrooms",
        "bathrooms",
        "sqft_living",
        "sqft_lot",
        "city",
        "statezip",
    ]

    print(
        extreme_prices[columns].to_string(index=False)
    )

    extreme_prices[columns].to_csv(
        OUTPUT_DIR / "top_10_expensive_properties.csv",
        index=False
    )


def run_outlier_analysis():

    print("\nStarting Outlier Assessment...")

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    df = load_data()

    results = analyse_outliers(df)

    results.to_csv(
        OUTPUT_DIR / "outlier_summary.csv",
        index=False
    )

    print("\n========== IQR OUTLIER SUMMARY ==========")

    display_columns = [
        "feature",
        "lower_bound",
        "upper_bound",
        "outlier_count",
        "outlier_percentage",
        "p99",
        "p995",
        "maximum",
    ]

    print(
        results[display_columns].round(2).to_string(index=False)
    )

    generate_boxplots(df)

    inspect_extreme_records(df)

    print("\nOutlier assessment completed.")
    print("Output directory:", OUTPUT_DIR)


if __name__ == "__main__":
    run_outlier_analysis()
