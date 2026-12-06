# House Price Prediction Platform
### Cloud DataOps & Machine Learning Platform

A cloud-oriented data science application that combines automated data ingestion, preprocessing, exploratory data analysis, machine learning, REST APIs, workflow orchestration and an interactive monitoring dashboard.

## 1. Project Overview

The House Price Prediction Platform demonstrates an end-to-end machine learning workflow for estimating residential property prices using property characteristics.

The application uses a public house sales dataset and implements an automated data pipeline, compares machine learning models, exposes application functionality through REST APIs and provides a dashboard for monitoring and prediction.

**Business objective:** Estimate residential property prices using property attributes such as living area, lot area, bedrooms, bathrooms, property age and location.

## 2. Key Features

- Dataset ingestion and validation.
- Data quality checks and preprocessing.
- Missing-value and duplicate analysis.
- Outlier investigation and treatment.
- Exploratory Data Analysis (EDA).
- Correlation analysis and feature importance.
- Feature engineering, encoding and scaling.
- Linear Regression and Random Forest model comparison.
- Model evaluation using MAE, RMSE and R².
- House price prediction through a REST API.
- Automated DataOps workflow using Prefect Cloud.
- Two-minute scheduled pipeline execution.
- Structured pipeline event logging and execution history.
- Live Prefect Cloud deployment information through its API.
- Interactive dashboard with EDA visualizations and prediction functionality.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| API framework | FastAPI |
| API server | Uvicorn |
| Data processing | Pandas, NumPy |
| Machine learning | Scikit-learn |
| Model persistence | Joblib |
| Visualization | Matplotlib, Seaborn |
| Workflow orchestration | Prefect Cloud |
| API documentation | Swagger / OpenAPI |
| Frontend | HTML, CSS, JavaScript |
| Testing | Pytest, HTTPX |
| Version control | Git |

## 4. Dataset

The project uses the House Sales dataset referenced in the course assignment.

- Initial records: 4,600
- Initial features: 18
- Target variable: `price`
- Prediction currency: USD

The dataset includes property characteristics, location information and sale details.
Dataset licensing notice: The Kaggle dataset page currently identifies its licence as Unknown. Therefore, this repository does not redistribute the original or processed dataset files. Users must obtain the dataset directly from Kaggle and review the applicable usage permissions before using or redistributing it.

## 5. Data Pipeline

The pipeline consists of the following stages:

1. **Ingestion:** Load and profile the original dataset.
2. **Preprocessing:** Validate records, remove invalid prices and property records, and derive additional features.
3. **Outlier treatment:** Investigate extreme observations and exclude two suspected price anomalies from the modelling dataset while retaining the original records for review.
4. **EDA:** Generate descriptive statistics, distributions, correlation analysis, bivariate visualizations, categorical summaries and feature importance.
5. **ML preprocessing:** Split the data into training and testing sets, impute values, encode categorical variables and scale numerical features where required.
6. **Model training:** Train and compare Linear Regression and Random Forest models.

### Dataset processing summary

| Stage | Records |
|---|---:|
| Original dataset | 4,600 |
| After preprocessing | 4,549 |
| After outlier treatment | 4,547 |
| Training records | 3,637 |
| Testing records | 910 |

## 6. Machine Learning Results

Two regression algorithms were evaluated using the same train/test split.

| Model | MAE (USD) | RMSE (USD) | R² |
|---|---:|---:|---:|
| Linear Regression | 113,809.35 | 205,863.47 | 0.7157 |
| Random Forest | 112,153.44 | 226,827.19 | 0.6549 |

**Selected model:** Linear Regression, based on the lower RMSE.

The selected model and its preprocessing pipeline are persisted for prediction.

## 7. DataOps Automation

Prefect Cloud is used to orchestrate the data pipeline.

The deployment is configured with:
- Deployment: `house-price-dataops-deployment`
- Flow: `house-price-dataops`
- Schedule: Every 120 seconds (2 minutes)
- Concurrency limit: 1
- Structured event logging
- Pipeline execution history and status tracking

The local serving process must remain running for the scheduled deployment to execute.

## 8. REST API

FastAPI exposes application details, dataset information, model metrics, pipeline monitoring, EDA charts, cloud deployment details and prediction functionality.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Application health |
| GET | `/api/application` | Application metadata |
| GET | `/api/dataset/summary` | Dataset summary |
| GET | `/api/model/metrics` | Model evaluation metrics |
| GET | `/api/pipeline/status` | Pipeline artifact availability |
| GET | `/api/pipeline/history` | Pipeline execution history |
| GET | `/api/pipeline/events` | Structured pipeline events |
| GET | `/api/eda/charts` | EDA chart catalogue |
| GET | `/api/cloud/deployment` | Live Prefect Cloud deployment details |
| POST | `/api/predict` | Predict house price |

Interactive API documentation is available at:

`http://127.0.0.1:8000/docs`

## 9. Interactive Dashboard

The dashboard provides:
- Platform overview and application information.
- Dataset and model performance indicators.
- Pipeline status and execution history.
- EDA visualization gallery.
- House price prediction interface.
- Prefect Cloud deployment schedule information.

## 10. Project Structure

```text
HousePricePredictionPlatform/
├── src/
│   └── house_price_platform/
│       ├── api/
│       │   └── routes/
│       ├── core/
│       ├── ml/
│       ├── orchestration/
│       ├── persistence/
│       ├── pipeline/
│       ├── schemas/
│       └── main.py
├── frontend/
│   ├── css/
│   ├── js/
│   └── index.html
├── data/
│   ├── raw/
│   └── processed/
├── artifacts/
├── logs/
├── tests/
├── docs/
├── requirements.txt
├── requirements-lock.txt
├── pyproject.toml
└── .gitignore
```

## 11. Setup and Execution

### Prerequisites

- Python 3.14 or compatible installed dependencies.
- Git.
- Prefect Cloud account for cloud orchestration.

### Create and activate virtual environment

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
python -m pip install -r requirements-lock.txt
python -m pip install -e .
```

### Start the API

```powershell
python -m uvicorn house_price_platform.main:app --reload
```

Open the following URLs:

- Dashboard: `http://127.0.0.1:8000/`
- API documentation: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

### Start Prefect scheduled deployment

Authenticate with Prefect Cloud if not already authenticated, then run:

```powershell
python -m house_price_platform.orchestration.flows
```

Keep this process running to serve the scheduled deployment.

## 12. Testing

The project includes automated tests for prediction functionality, API validation and pipeline monitoring.

Run the test suite:

```powershell
python -m pytest -v
```

Latest reported test result: **15 passed**.

## 13. Team Contributions

To be completed with group member names, responsibilities and individual contributions.

## 14. Academic Context

Course: API-Driven Cloud Native Solutions  
Course Code: AIMLCZG549  
Programme: M.Tech in Artificial Intelligence and Machine Learning

---

**Project:** House Price Prediction Platform – Cloud DataOps & Machine Learning Application.
