<div align="center">

<img src="https://img.shields.io/badge/Python-3.13+-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/Flask-3.x-000000?style=for-the-badge&logo=flask&logoColor=white"/>
<img src="https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white"/>
<img src="https://img.shields.io/badge/Scikit--Learn-ML-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white"/>
<img src="https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white"/>
<img src="https://img.shields.io/badge/Pandas-Data-150458?style=for-the-badge&logo=pandas&logoColor=white"/>

# HousePricePrediction_v2

**A full-stack AI-powered property valuation system for the Sindh, Pakistan real estate market.**

> Python · Flask · FastAPI · Scikit-Learn · SQLite · Pandas · Chart.js

[Project Overview](#1-project-overview) · [Features](#3-key-features) · [Architecture](#4-system-architecture) · [Setup](#7-installation-guide) · [API Docs](#11-api-documentation) · [Screenshots](#14-screenshots)

</div>

---

## 1. Project Overview

HousePricePrediction_v2 is a production-quality machine learning web application that estimates residential property prices across major cities in Sindh, Pakistan. The system addresses a practical problem in the Pakistani real estate market: the absence of transparent, data-driven property valuations. Buyers, sellers, and agents currently rely on informal estimates that vary widely and lack consistency.

The application solves this by combining a trained Gradient Boosting regression model with a complete data management pipeline. A user submits property details through a web form — city, area in square feet, number of bedrooms and bathrooms, amenities, and property type — and the system returns an instant price prediction in PKR.

Beyond prediction, the project implements a full data engineering pipeline: raw Excel data is ingested, validated, cleaned, and stored in a structured SQLite database. A separate analytics dashboard visualises market trends, city-level price comparisons, and model performance metrics. A FastAPI backend exposes all data operations as a documented REST API.

The project covers the complete software development lifecycle: data collection and cleaning, model training and evaluation, backend API development, frontend interface design, analytics, automated testing, containerisation, and deployment configuration.

---

## 2. Project Objectives

| # | Objective | Status |
|---|-----------|--------|
| 1 | Predict residential property prices in PKR using a trained ML model | Completed |
| 2 | Provide a user-friendly web interface for property input and result display | Completed |
| 3 | Expose all data operations through a documented REST API | Completed |
| 4 | Implement a data pipeline: ingest → validate → clean → store | Completed |
| 5 | Store and manage property records in a structured SQLite database | Completed |
| 6 | Generate city-level analytics and market statistics | Completed |
| 7 | Automate testing across all system components | Completed |
| 8 | Support containerised and cloud deployment | Completed |

---

## 3. Key Features

### Machine Learning

The prediction engine is a complete scikit-learn `Pipeline` object saved to `model/house_price_model.pkl`. It was trained on 1,200 property records from eight Sindh cities.

- **Algorithm:** `GradientBoostingRegressor` (selected from three candidates by R² score)
- **Preprocessing:** `ColumnTransformer` with `OneHotEncoder` for categorical features (`City`, `Property_Type`) and passthrough for 14 numerical features
- **Training script:** `train_ai_model.py` — loads cleaned CSV, renames columns, converts Yes/No fields to 0/1, splits 80/20, trains all candidates, selects best, saves pipeline and metrics
- **Evaluation metrics** (from `results/model_metrics.json`):

| Model | R² Score | MAE (PKR) | RMSE (PKR) |
|-------|----------|-----------|------------|
| LinearRegression | 0.8665 | 2,051,087 | 3,356,038 |
| RandomForestRegressor | 0.9364 | 1,565,963 | 2,316,239 |
| **GradientBoostingRegressor** | **0.9614** | **1,199,339** | **1,804,108** |

- **Input features (16):** `City`, `Area_sqft`, `Bedrooms`, `Bathrooms`, `Floors`, `Garage`, `Age`, `Furnished`, `Solar_System`, `Electricity_Backup`, `Road_Width`, `Distance_City`, `Nearby_School`, `Nearby_Hospital`, `Nearby_Market`, `Property_Type`
- **Output:** Predicted house price in PKR

### Flask Web Application

The Flask application (`app.py`) serves the user-facing interface and prediction endpoint.

- Responsive HTML form (`templates/index.html`) for entering all 16 property features
- Dropdown selectors for city and property type; Yes/No toggles for amenity fields
- AJAX-based prediction call — no page reload required
- Prediction result displayed inline with PKR formatting
- `/analytics` route renders the full analytics dashboard
- Shared navigation bar across all pages

### FastAPI Backend

The FastAPI application (`collector/api.py`) provides a fully documented REST API for property data management and analytics.

- Auto-generated Swagger UI at `http://127.0.0.1:8000/docs`
- Full CRUD operations on the `properties` table
- Search endpoints by city, area, property type, and price range
- Six analytics endpoints returning JSON data for all dashboard metrics
- Pydantic request/response models with automatic validation
- Runs independently of the Flask application

### Data Pipeline

The `collector/` package implements a multi-stage data pipeline:

```
Raw Excel / CSV Files
        ↓
  collector/importer.py     — file ingestion
        ↓
  collector/cleaner.py      — normalisation, deduplication, column alignment
        ↓
  collector/validator.py    — field-level validation, duplicate detection
        ↓
  collector/database.py     — SQLite persistence (INSERT OR IGNORE)
        ↓
  collector/exporter.py     — CSV / XLSX export
        ↓
  analytics/                — statistics, city analysis, visualisation
        ↓
  app.py /predict           — ML prediction
```

Key pipeline components:

- `DataCleaner` — reads all sheets from multi-sheet Excel workbooks, normalises column names to `lowercase_underscore`, fills city from sheet name when empty, enforces 22-column canonical output
- `PropertyValidator` — validates required fields, numeric constraints, coordinate ranges, Yes/No field values, and session-level duplicate detection
- `PropertyCleaner` — lightweight cleaner for individual API request payloads
- `DatabaseManager` — SQLite CRUD with WAL mode, indexed on `city`, `area`, and `house_price`
- `PropertyService` — orchestrates clean → validate → persist workflow

### Analytics System

The `analytics/` package provides four modules that query the SQLite database directly:

- `statistics.py` (`PropertyStatistics`) — total count, average price, min/max price, average area, average price per sqft
- `city_analysis.py` (`CityAnalysis`) — per-city count, average price, highest/lowest price city, full city stats table
- `reports.py` (`AnalyticsReporter`) — property type distribution, price range buckets (6 ranges from Under 5M to Above 40M), ML model performance from `results/model_metrics.json`
- `visualization.py` (`ChartData`) — Chart.js-compatible data for four charts: average price by city (bar), property type distribution (doughnut), price range distribution (bar), property count by city (horizontal bar)

---

## 4. System Architecture

```
User (Browser)
      │
      ▼
Flask Frontend (app.py)
  ├── GET  /              → templates/index.html  (prediction form)
  ├── GET  /analytics     → templates/analytics.html (dashboard)
  └── POST /predict       → ML Pipeline → PKR prediction
      │
      ▼
FastAPI Backend (collector/api.py)
  ├── CRUD  /properties
  ├── GET   /search
  ├── GET   /statistics
  └── GET   /analytics/*
      │
      ▼
PropertyService (collector/service.py)
  ├── PropertyCleaner  (collector/cleaner.py)
  ├── PropertyValidator (collector/validator.py)
  └── DatabaseManager  (collector/database.py)
      │
      ▼
SQLite Database (database/properties.db)
      │
      ▼
Analytics Module (analytics/)
  ├── PropertyStatistics
  ├── CityAnalysis
  ├── AnalyticsReporter
  └── ChartData
```

Architecture documentation is located in `docs/Architecture/`.

---

## 5. Technologies Used

| Category | Technology | Version |
|----------|-----------|---------|
| Web Framework (Frontend) | Flask | >=3.0 |
| Web Framework (API) | FastAPI | >=0.115 |
| ASGI Server | Uvicorn | >=0.30 |
| Production Server | Gunicorn | >=21.2 |
| Machine Learning | Scikit-Learn | >=1.4 |
| Data Processing | Pandas | >=2.0 |
| Numerical Computing | NumPy | >=1.26 |
| Excel Support | OpenPyXL | >=3.1 |
| Template Engine | Jinja2 | >=3.1 |
| API Validation | Pydantic (via FastAPI) | — |
| Database | SQLite (stdlib) | — |
| Frontend Charts | Chart.js | 4.4.3 (CDN) |
| Testing | Pytest | >=8.0 |
| Containerisation | Docker | — |
| CI/CD | GitHub Actions | — |
| Language | Python | 3.13+ |

---

## 6. Project Folder Structure

```
HousePricePrediction_v2/
│
├── app.py                        # Flask application — routes, prediction logic
├── train_ai_model.py             # Phase 3 ML training pipeline (GBR, RF, LR)
├── train_model.py                # Phase 1 baseline training script
├── main.py                       # FastAPI entry point (alternative runner)
├── requirements.txt              # Production dependencies
├── requirements-dev.txt          # Development/testing dependencies
├── pytest.ini                    # Pytest configuration (pythonpath = .)
├── Dockerfile                    # Container image definition
├── docker-compose.yml            # Multi-service container orchestration
│
├── collector/                    # Data pipeline and API package
│   ├── api.py                    # FastAPI application with CRUD + analytics endpoints
│   ├── config.py                 # Central configuration (paths, supported cities/types)
│   ├── models.py                 # Property dataclass (28 fields, to_dict/from_dict)
│   ├── database.py               # DatabaseManager — SQLite CRUD operations
│   ├── service.py                # PropertyService — business logic orchestration
│   ├── cleaner.py                # DataCleaner (CSV/XLSX) + PropertyCleaner (API)
│   ├── validator.py              # PropertyValidator — field and duplicate validation
│   ├── importer.py               # Raw data file importer
│   ├── exporter.py               # CSV/XLSX data exporter
│   ├── reporter.py               # PropertyReporter — summary reports
│   ├── logger.py                 # Rotating file + stream logger (Vercel-aware)
│   └── init_database.py          # Database initialisation script
│
├── analytics/                    # Analytics platform package
│   ├── __init__.py               # Package exports
│   ├── statistics.py             # PropertyStatistics — 6 KPI queries
│   ├── city_analysis.py          # CityAnalysis — per-city statistics
│   ├── reports.py                # AnalyticsReporter — distributions + model metrics
│   └── visualization.py         # ChartData — Chart.js-ready data structures
│
├── model/
│   └── house_price_model.pkl     # Trained sklearn Pipeline (GradientBoostingRegressor)
│
├── dataset/
│   ├── raw_data/                 # Source Excel files (Real_House_Data_Sindh.xlsx)
│   ├── cleaned_data/             # Cleaned CSV output (1,200 rows, 22 columns)
│   ├── final_data/               # Final export files (CSV + XLSX)
│   └── house_data_pakistan.csv   # Legacy dataset (Phase 1)
│
├── database/
│   └── properties.db             # SQLite database (1,200 property records)
│
├── results/
│   ├── model_metrics.json        # Training results for all 3 models
│   ├── prediction_samples.csv    # Sample actual vs predicted values
│   ├── evaluation_metrics.txt    # Phase 1 evaluation output
│   └── charts/                   # Residual plots, error distribution charts
│
├── templates/
│   ├── index.html                # Prediction form UI
│   └── analytics.html           # Analytics dashboard UI
│
├── static/
│   ├── css/style.css             # Prediction page styles
│   ├── css/analytics.css         # Dashboard styles (responsive)
│   └── js/script.js              # AJAX prediction calls
│
├── tests/
│   ├── test_api.py               # FastAPI endpoint tests
│   ├── test_cleaner.py           # PropertyCleaner unit tests
│   ├── test_database.py          # DatabaseManager integration tests
│   ├── test_service.py           # PropertyService integration tests
│   └── test_validator.py         # PropertyValidator unit tests
│
├── docs/
│   ├── Screenshots/              # Evidence screenshots (8 images)
│   ├── Architecture/             # System architecture diagrams
│   ├── API/                      # API documentation
│   ├── Database/                 # Database schema documentation
│   ├── Deployment/               # Deployment guides
│   ├── Testing/                  # Test documentation
│   ├── Report/                   # Project report
│   ├── Presentation/             # Presentation materials
│   └── User_Manual/              # End-user documentation
│
├── documents/
│   └── Dataset_Description.md    # Feature descriptions and dataset overview
│
├── notebook/
│   └── House_Price_Prediction.ipynb  # EDA and experimentation notebook
│
├── exports/
│   ├── sample_properties.csv     # Sample export output
│   └── sample_properties.xlsx    # Sample export output (Excel)
│
├── logs/
│   └── application.log           # Runtime application log
│
└── .github/
    └── workflows/ci.yml          # GitHub Actions CI pipeline
```

---

## 7. Installation Guide

### Prerequisites

- Python 3.13 or higher
- pip (bundled with Python)
- Git

### Steps

**1. Clone the repository**
```bash
git clone https://github.com/JawadRaza5292/HousePricePrediction_v2.git
cd HousePricePrediction_v2
```

**2. Create and activate a virtual environment**

Windows:
```bash
python -m venv .venv
.venv\Scripts\activate
```

macOS / Linux:
```bash
python -m venv .venv
source .venv/bin/activate
```

**3. Install production dependencies**
```bash
pip install -r requirements.txt
```

**4. Install development/testing dependencies** (optional)
```bash
pip install -r requirements-dev.txt
```

The pre-trained model (`model/house_price_model.pkl`) and the populated database (`database/properties.db`) are included in the repository. No additional setup is required to run the application.

---

## 8. Running the Application

### Flask Application (Prediction + Analytics)

```bash
python app.py
```

Open in browser:
```
http://127.0.0.1:5000        — Prediction form
http://127.0.0.1:5000/analytics  — Analytics dashboard
```

### FastAPI Application (REST API)

```bash
uvicorn collector.api:app --reload
```

Open in browser:
```
http://127.0.0.1:8000/docs   — Swagger UI (interactive API documentation)
http://127.0.0.1:8000        — API root
```

### Docker (optional)

```bash
docker build -t housepriceprediction .
docker run -p 8000:8000 housepriceprediction
```

Or using Docker Compose:
```bash
docker-compose up
```

### Retrain the Model (optional)

```bash
python train_ai_model.py
```

This retrains all three candidate models on `dataset/cleaned_data/Real_House_Data_Sindh_cleaned.csv`, selects the best by R² score, and overwrites `model/house_price_model.pkl` and `results/model_metrics.json`.

---

## 9. Machine Learning Workflow

```
dataset/cleaned_data/Real_House_Data_Sindh_cleaned.csv
                    ↓
        Load & rename columns to title-case
        (matching app.py FEATURE_COLUMNS)
                    ↓
        Convert Yes/No CSV strings → 0/1 integers
        (matching runtime values from app.py)
                    ↓
        80/20 train/test split (random_state=42)
                    ↓
        ColumnTransformer
          ├── OneHotEncoder → City, Property_Type
          └── Passthrough   → 14 numerical features
                    ↓
        Train 3 candidate models:
          ├── LinearRegression
          ├── RandomForestRegressor (200 estimators)
          └── GradientBoostingRegressor (200 estimators, lr=0.1, depth=5)
                    ↓
        Evaluate: R², MAE, RMSE on test set
                    ↓
        Select best model by R² score
        → GradientBoostingRegressor (R² = 0.9614)
                    ↓
        Save complete sklearn Pipeline
        → model/house_price_model.pkl
                    ↓
        Save metrics → results/model_metrics.json
        Save samples → results/prediction_samples.csv
```

At prediction time, `app.py` constructs a single-row DataFrame with the same 16 column names and passes it directly to `model.predict()`. The pipeline handles all preprocessing internally.

---

## 10. Database Design

The application uses SQLite (`database/properties.db`) with a single `properties` table.

**Table: `properties`**

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PK AUTOINCREMENT | Internal row identifier |
| `house_id` | TEXT UNIQUE | Property listing identifier |
| `source` | TEXT | Data source (e.g. Zameen) |
| `listing_url` | TEXT UNIQUE | Original listing URL |
| `collection_date` | TEXT | Date record was collected |
| `city` | TEXT | City name (indexed) |
| `area` | TEXT | Locality/neighbourhood (indexed) |
| `area_sqft` | REAL | Property area in square feet |
| `bedrooms` | INTEGER | Number of bedrooms |
| `bathrooms` | INTEGER | Number of bathrooms |
| `floors` | INTEGER | Number of floors |
| `garage` | TEXT | Garage availability (Yes/No) |
| `age` | INTEGER | Property age in years |
| `furnished` | TEXT | Furnished status (Yes/No) |
| `solar_system` | TEXT | Solar panel availability (Yes/No) |
| `electricity_backup` | TEXT | UPS/Generator availability (Yes/No) |
| `road_width` | REAL | Road width in feet |
| `distance_city` | REAL | Distance from city centre (km) |
| `nearby_school` | TEXT | Nearby school availability |
| `nearby_hospital` | TEXT | Nearby hospital availability |
| `nearby_market` | TEXT | Nearby market availability |
| `property_type` | TEXT | Property type (House, Flat, etc.) |
| `house_price` | REAL | Listed price in PKR (indexed) |
| `latitude` | REAL | GPS latitude (optional) |
| `longitude` | REAL | GPS longitude (optional) |
| `description` | TEXT | Free-text description |
| `created_at` | TEXT | Record creation timestamp |
| `updated_at` | TEXT | Last update timestamp |

Indexes are created on `city`, `area`, and `house_price` for query performance. The database operates in WAL (Write-Ahead Logging) mode.

Database schema documentation is located in `docs/Database/`.

---

## 11. API Documentation

The FastAPI application exposes the following endpoints. Full interactive documentation is available at `http://127.0.0.1:8000/docs`.

### Property CRUD

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | API health check — returns status message |
| `GET` | `/properties` | Retrieve all property records |
| `GET` | `/properties/{property_id}` | Retrieve a single property by ID |
| `POST` | `/properties` | Create a new property record |
| `PUT` | `/properties/{property_id}` | Update an existing property record |
| `DELETE` | `/properties/{property_id}` | Delete a property record |

### Search

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/search` | Search by `city`, `area`, `property_type`, `min_price`, `max_price` (query params) |
| `GET` | `/statistics` | Return aggregate property statistics |

### Analytics

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/analytics/summary` | Core KPIs: total count, avg/min/max price, avg area |
| `GET` | `/analytics/cities` | Per-city count, average price, highest/lowest city |
| `GET` | `/analytics/property-types` | Property type distribution counts |
| `GET` | `/analytics/prices` | Price statistics and range bucket distribution |
| `GET` | `/analytics/charts` | All Chart.js-ready chart data for the dashboard |
| `GET` | `/analytics/model` | ML model performance metrics from `results/model_metrics.json` |

### Flask Prediction Endpoint

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/predict` | Accept form data or JSON, return predicted price in PKR |

**Example request:**
```json
POST /predict
{
  "city": "Karachi",
  "area_sqft": 1200,
  "bedrooms": 3,
  "bathrooms": 2,
  "floors": 2,
  "garage": "Yes",
  "age": 5,
  "furnished": "Yes",
  "solar_system": "No",
  "electricity_backup": "Yes",
  "road_width": 30,
  "distance_city": 5,
  "nearby_school": 1,
  "nearby_hospital": 1,
  "nearby_market": 1,
  "property_type": "House"
}
```

**Example response:**
```json
{
  "predicted_price": 12500000.00,
  "formatted_price": "PKR 12,500,000"
}
```

API documentation is located in `docs/API/`.

---

## 12. Analytics Dashboard

The analytics dashboard is accessible at `http://127.0.0.1:5000/analytics` and is powered by four modules in the `analytics/` package.

### Modules

| Module | Class | Responsibility |
|--------|-------|---------------|
| `statistics.py` | `PropertyStatistics` | 6 KPI queries: total count, avg/min/max price, avg area, avg price/sqft |
| `city_analysis.py` | `CityAnalysis` | Per-city count, average price, highest/lowest city, full city stats table |
| `reports.py` | `AnalyticsReporter` | Property type distribution, 6 price range buckets, ML model metrics |
| `visualization.py` | `ChartData` | Chart.js-compatible data for 4 chart types |

### Dashboard Sections

- **KPI Cards (6):** Total Properties, Average Price, Minimum Price, Maximum Price, Average Area, Average Price/sqft
- **Average Price by City** — bar chart comparing PKR values across all 8 Sindh cities
- **Property Type Distribution** — doughnut chart for 6 property types (House, Flat, Upper Portion, Lower Portion, Farm House, Penthouse)
- **Price Range Distribution** — bar chart bucketed into 6 ranges (Under 5M to Above 40M PKR)
- **Property Count by City** — horizontal bar chart
- **Model Performance Panel** — R² progress bars for all 3 trained models
- **City Details Table** — count, average, minimum, and maximum price per city

Chart data is injected server-side via Jinja2 `tojson` filter and rendered client-side using Chart.js v4.4.3 (CDN).

![Analytics Dashboard](docs/Screenshots/analytics_dashboard.png)

---

## 13. Testing

The project uses `pytest` for automated testing across all major components.

### Test Suite

| Test File | Component Tested | Tests |
|-----------|-----------------|-------|
| `tests/test_api.py` | FastAPI endpoints (`/`, `/properties`, `/statistics`) | 3 |
| `tests/test_cleaner.py` | `PropertyCleaner.clean_text()`, `clean_price()` | 2 |
| `tests/test_database.py` | `DatabaseManager` connection, table creation, insert, fetch | 4 |
| `tests/test_service.py` | `PropertyService` create and list operations | 2 |
| `tests/test_validator.py` | `PropertyValidator` valid and invalid property cases | 2 |

**Total: 13 tests**

### Running Tests

```bash
python -m pytest -v
```

### Coverage Report

Coverage is measured using `coverage.py v7.15.2`. The HTML report is available in `htmlcov/index.html`.

| Module | Coverage |
|--------|----------|
| `analytics/__init__.py` | 100% |
| `collector/models.py` | 84% |
| `collector/logger.py` | 72% |
| `collector/validator.py` | 72% |
| `collector/config.py` | 65% |
| `collector/reporter.py` | 64% |
| `collector/api.py` | 55% |
| `collector/database.py` | 50% |
| `collector/service.py` | 38% |
| `analytics/reports.py` | 37% |
| `collector/cleaner.py` | 24% |
| **Total** | **40%** |

### Continuous Integration

GitHub Actions runs the full test suite automatically on every push and pull request. The workflow is defined in `.github/workflows/ci.yml` and targets Python 3.13 on Ubuntu.

![Test Results](docs/Screenshots/test_results.png)
![Coverage Report](docs/Screenshots/coverage_report.png)

---

## 14. Screenshots

### Flask Prediction Form

![Flask Home](docs/Screenshots/flask_home.png)

### Prediction Result

![Prediction Result](docs/Screenshots/prediction_result.png)

### FastAPI Swagger UI

![Swagger API](docs/Screenshots/swagger_api.png)

### Database Schema

![Database Schema](docs/Screenshots/database_schema.png)

### Analytics Dashboard

![Analytics Dashboard](docs/Screenshots/analytics_dashboard.png)

### Project Structure

![Project Structure](docs/Screenshots/project_structure.png)

### Test Results

![Test Results](docs/Screenshots/test_results.png)

### Coverage Report

![Coverage Report](docs/Screenshots/coverage_report.png)

---

## 15. Deployment

### Local Deployment

Follow the [Installation Guide](#7-installation-guide) to run the application locally. Both the Flask application and the FastAPI backend can run simultaneously on different ports.

### Docker Deployment

The repository includes a `Dockerfile` and `docker-compose.yml` for containerised deployment.

```bash
docker-compose up --build
```

The FastAPI service is exposed on port `8000`.

### Cloud Deployment Options

The following platforms are compatible with this project's configuration:

| Platform | Notes |
|----------|-------|
| **Render** | Use `gunicorn app:app` as the start command. Build command: `pip install -r requirements.txt`. |
| **Railway** | Connect GitHub repository. Set start command to `gunicorn app:app`. |
| **PythonAnywhere** | Upload project files, configure WSGI to point to `app:app`. |
| **Vercel** | Supported with Vercel-aware configuration in `collector/config.py` and `collector/logger.py` (filesystem write operations are skipped when `VERCEL=1` is set). |

> Note: Cloud deployment has been configured and tested for compatibility. Refer to `docs/Deployment/` for platform-specific guides.

---

## 16. Future Work

| Enhancement | Description |
|-------------|-------------|
| Real-time property scraping | Integrate a live scraper targeting Zameen.com and OLX Pakistan to continuously update the database with current listings |
| Larger and more diverse datasets | Expand coverage beyond Sindh to include Punjab, KPK, and Balochistan provinces |
| Advanced ML models | Experiment with XGBoost, LightGBM, and neural network regressors for improved accuracy |
| Hyperparameter optimisation | Apply `GridSearchCV` or `Optuna` to tune the GradientBoostingRegressor |
| User authentication | Add login/registration to allow users to save predictions and manage property listings |
| Mobile application | Develop a React Native or Flutter frontend consuming the FastAPI backend |
| Expanded test coverage | Increase coverage from the current 40% to above 80% with additional unit and integration tests |
| Price trend analysis | Add time-series visualisation of price changes across cities and property types |

---

## 17. Project Status

| Component | Status |
|-----------|--------|
| ML Prediction System (GradientBoostingRegressor, R²=0.9614) | Completed |
| Flask Web Interface (prediction form + analytics dashboard) | Completed |
| FastAPI Backend (CRUD + search + 6 analytics endpoints) | Completed |
| Data Collector Pipeline (ingest → clean → validate → store) | Completed |
| SQLite Database (1,200 records, 8 Sindh cities) | Completed |
| Analytics Module (statistics, city analysis, charts) | Completed |
| Automated Testing (13 tests, pytest + GitHub Actions CI) | Completed |
| Docker / Containerisation | Completed |
| Vercel Deployment Compatibility | Completed |
| Documentation | In Progress |

---

## 18. Author

**Jawad Raza**

- GitHub: [@JawadRaza5292](https://github.com/JawadRaza5292)
- Repository: [HousePricePrediction_v2](https://github.com/JawadRaza5292/HousePricePrediction_v2)

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

<div align="center">

⭐ If you find this project useful, please give it a star on GitHub.

</div>
