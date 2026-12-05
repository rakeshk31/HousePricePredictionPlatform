
from pathlib import Path
import json

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATA_PATH = (
    PROJECT_ROOT / "data" / "processed" / "house_data_cleaned.csv"
)

EDA_OUTPUT_DIR = PROJECT_ROOT / "artifacts" / "eda"


def load_processed_data():
    """Load the validated processed dataset."""

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Processed dataset not found: {DATA_PATH}"
        )

    df = pd.read_csv(DATA_PATH)

    if df.empty:
        raise ValueError("Processed dataset is empty.")

    if "price" not in df.columns:
        raise ValueError("Target column 'price' is missing.")

    return df


def generate_descriptive_statistics(df):
    """Generate descriptive statistics for numerical columns."""

    numeric_df = df.select_dtypes(include="number")

    statistics = numeric_df.describe().T

    statistics["median"] = numeric_df.median()
    statistics["skewness"] = numeric_df.skew()
    statistics["kurtosis"] = numeric_df.kurtosis()

    statistics.to_csv(
        EDA_OUTPUT_DIR / "descriptive_statistics.csv"
    )

    return statistics


def generate_univariate_plots(df):
    """Generate distributions and boxplots for key numerical features."""

    features = [
        "price",
        "bedrooms",
        "bathrooms",
        "sqft_living",
        "sqft_lot",
        "property_age",
    ]

    for column in features:

        # Histogram with density curve
        plt.figure(figsize=(9, 5))

        sns.histplot(
            data=df,
            x=column,
            kde=True,
            bins=30
        )

        plt.title(f"Distribution of {column}")
        plt.xlabel(column)
        plt.ylabel("Frequency")
        plt.tight_layout()

        plt.savefig(
            EDA_OUTPUT_DIR / f"{column}_distribution.png",
            dpi=150
        )

        plt.close()

        # Boxplot
        plt.figure(figsize=(9, 4))

        sns.boxplot(x=df[column])

        plt.title(f"Boxplot of {column}")
        plt.xlabel(column)
        plt.tight_layout()

        plt.savefig(
            EDA_OUTPUT_DIR / f"{column}_boxplot.png",
            dpi=150
        )

        plt.close()


def generate_bivariate_plots(df):
    """Study relationships between numerical features and price."""

    features = [
        "sqft_living",
        "sqft_lot",
        "bedrooms",
        "bathrooms",
        "property_age",
    ]

    for column in features:

        plt.figure(figsize=(8, 5))

        sns.scatterplot(
            data=df,
            x=column,
            y="price",
            alpha=0.5
        )

        plt.title(f"House Price vs {column}")
        plt.xlabel(column)
        plt.ylabel("Price")
        plt.tight_layout()

        plt.savefig(
            EDA_OUTPUT_DIR / f"price_vs_{column}.png",
            dpi=150
        )

        plt.close()


def generate_correlation_analysis(df):
    """Calculate Pearson correlations and generate a heatmap."""

    numeric_df = df.select_dtypes(include="number")

    correlation_matrix = numeric_df.corr(method="pearson")

    correlation_matrix.to_csv(
        EDA_OUTPUT_DIR / "correlation_matrix.csv"
    )

    # Rank features by correlation with target price
    price_correlation = (
        correlation_matrix["price"]
        .drop("price")
        .sort_values(key=abs, ascending=False)
    )

    price_correlation.to_csv(
        EDA_OUTPUT_DIR / "price_correlations.csv",
        header=["pearson_correlation"]
    )

    plt.figure(figsize=(13, 10))

    sns.heatmap(
        correlation_matrix,
        annot=True,
        cmap="coolwarm",
        fmt=".2f",
        center=0,
        linewidths=0.5
    )

    plt.title("Pearson Correlation Heatmap")
    plt.tight_layout()

    plt.savefig(
        EDA_OUTPUT_DIR / "correlation_heatmap.png",
        dpi=150
    )

    plt.close()

    return price_correlation


def run_eda():

    print("\nStarting Exploratory Data Analysis...")

    EDA_OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    df = load_processed_data()

    print("\nDataset shape:", df.shape)

    # 1. Descriptive statistics
    statistics = generate_descriptive_statistics(df)

    print("\n========== DESCRIPTIVE STATISTICS ==========")
    print(statistics.round(2).to_string())

    # 2. Univariate analysis
    generate_univariate_plots(df)

    print("\nUnivariate plots generated.")

    # 3. Bivariate analysis
    generate_bivariate_plots(df)

    print("Bivariate plots generated.")

    # 4. Correlation analysis
    price_correlation = generate_correlation_analysis(df)

    print("\n========== CORRELATION WITH PRICE ==========")
    print(price_correlation.round(4).to_string())

    print("\nEDA output directory:", EDA_OUTPUT_DIR)
    print("\nInitial EDA completed successfully.")


if __name__ == "__main__":
    run_eda()
