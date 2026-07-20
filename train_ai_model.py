"""
train_ai_model.py
Phase 3 - Machine Learning Training Pipeline
House Price Prediction v2 - Sindh, Pakistan

Trains LinearRegression, RandomForestRegressor, and GradientBoostingRegressor
on the cleaned Sindh dataset, selects the best model by R2 score, and saves
a complete sklearn Pipeline to model/house_price_model.pkl.

The saved pipeline accepts a DataFrame whose columns match app.py's
FEATURE_COLUMNS exactly, so app.py requires no modification.

app.py sends:
  City, Property_Type  -> strings  (handled by OneHotEncoder)
  all other columns    -> numeric  (Garage/Furnished/etc as 0/1 integers)
"""
from __future__ import annotations

import json
import math
import pickle
from datetime import datetime
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

# ======================================================================
# Paths
# ======================================================================
BASE_DIR     = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "dataset" / "cleaned_data" / "Real_House_Data_Sindh_cleaned.csv"
MODEL_PATH   = BASE_DIR / "model" / "house_price_model.pkl"
RESULTS_DIR  = BASE_DIR / "results"
METRICS_PATH = RESULTS_DIR / "model_metrics.json"
SAMPLES_PATH = RESULTS_DIR / "prediction_samples.csv"

# ======================================================================
# Feature definitions - must match app.py FEATURE_COLUMNS exactly
#
# app.py FEATURE_COLUMNS:
#   City, Area_sqft, Bedrooms, Bathrooms, Floors, Garage, Age,
#   Furnished, Solar_System, Electricity_Backup, Road_Width,
#   Distance_City, Nearby_School, Nearby_Hospital, Nearby_Market,
#   Property_Type
#
# app.py sends Garage/Furnished/Solar_System/Electricity_Backup as 0/1
# app.py sends Nearby_School/Hospital/Market as float
# app.py sends City and Property_Type as strings
# ======================================================================
CATEGORICAL_FEATURES = [
    "City",
    "Property_Type",
]

NUMERICAL_FEATURES = [
    "Area_sqft",
    "Bedrooms",
    "Bathrooms",
    "Floors",
    "Garage",
    "Age",
    "Furnished",
    "Solar_System",
    "Electricity_Backup",
    "Road_Width",
    "Distance_City",
    "Nearby_School",
    "Nearby_Hospital",
    "Nearby_Market",
]

TARGET = "House_Price"

ALL_FEATURES = CATEGORICAL_FEATURES + NUMERICAL_FEATURES

# ======================================================================
# Column rename: cleaned CSV lowercase -> title-case matching app.py
# ======================================================================
_RENAME = {
    "city":               "City",
    "property_type":      "Property_Type",
    "area_sqft":          "Area_sqft",
    "bedrooms":           "Bedrooms",
    "bathrooms":          "Bathrooms",
    "floors":             "Floors",
    "garage":             "Garage",
    "age":                "Age",
    "furnished":          "Furnished",
    "solar_system":       "Solar_System",
    "electricity_backup": "Electricity_Backup",
    "road_width":         "Road_Width",
    "distance_city":      "Distance_City",
    "nearby_school":      "Nearby_School",
    "nearby_hospital":    "Nearby_Hospital",
    "nearby_market":      "Nearby_Market",
    "house_price":        "House_Price",
}

# Yes/No string columns in the CSV that must be converted to 0/1
# to match what app.py sends at prediction time
_YES_NO_COLS = [
    "Garage", "Furnished", "Solar_System", "Electricity_Backup",
    "Nearby_School", "Nearby_Hospital", "Nearby_Market",
]


# ======================================================================
# Helpers
# ======================================================================
def _banner(text: str, width: int = 60) -> None:
    print("=" * width)
    print(f"  {text}")
    print("=" * width)


def _section(text: str) -> None:
    print(f"\n{'-' * 50}")
    print(f"  {text}")
    print("-" * 50)


def _yn_to_int(val) -> int:
    """Convert Yes/No/1/0 to integer 1 or 0."""
    if pd.isna(val):
        return 0
    s = str(val).strip().lower()
    return 1 if s in {"yes", "y", "true", "1"} else 0


# ======================================================================
# Dataset loading
# ======================================================================
def load_dataset() -> tuple[pd.DataFrame, pd.Series]:
    """Load and prepare features and target from the cleaned Sindh CSV."""
    _section("Loading Dataset")

    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATASET_PATH}")

    raw = pd.read_csv(str(DATASET_PATH))
    print(f"  File          : {DATASET_PATH.name}")
    print(f"  Raw shape     : {raw.shape}")

    # Rename columns to title-case matching app.py
    raw = raw.rename(columns=_RENAME)

    # Convert Yes/No string columns to 0/1 integers (matches app.py output)
    for col in _YES_NO_COLS:
        if col in raw.columns:
            raw[col] = raw[col].apply(_yn_to_int)

    # Drop non-feature columns
    keep = ALL_FEATURES + [TARGET]
    drop_cols = [c for c in raw.columns if c not in keep]
    raw = raw.drop(columns=drop_cols)

    # Drop rows with missing target or numerical features
    raw = raw.dropna(subset=[TARGET] + NUMERICAL_FEATURES)
    raw = raw[raw[TARGET] > 0]

    X = raw[ALL_FEATURES].copy()
    y = raw[TARGET].astype(float)

    # Fill any remaining NaN in categoricals with "Unknown"
    X[CATEGORICAL_FEATURES] = X[CATEGORICAL_FEATURES].fillna("Unknown")

    print(f"  Clean shape   : {raw.shape}")
    print(f"  Features      : {len(ALL_FEATURES)}  "
          f"(cat={len(CATEGORICAL_FEATURES)}, num={len(NUMERICAL_FEATURES)})")
    print(f"  Target        : {TARGET}")
    print(f"  Price range   : PKR {y.min():,.0f}  -  PKR {y.max():,.0f}")
    return X, y


# ======================================================================
# Pipeline building
# ======================================================================
def build_preprocessor() -> ColumnTransformer:
    """ColumnTransformer: OHE for City/Property_Type, passthrough for numerics."""
    return ColumnTransformer(
        transformers=[
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                CATEGORICAL_FEATURES,
            ),
            (
                "num",
                "passthrough",
                NUMERICAL_FEATURES,
            ),
        ],
        remainder="drop",
    )


def build_candidates() -> dict[str, object]:
    """Return the three candidate estimators."""
    return {
        "LinearRegression": LinearRegression(),
        "RandomForestRegressor": RandomForestRegressor(
            n_estimators=200,
            max_depth=None,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,
        ),
        "GradientBoostingRegressor": GradientBoostingRegressor(
            n_estimators=200,
            learning_rate=0.1,
            max_depth=5,
            subsample=0.8,
            random_state=42,
        ),
    }


# ======================================================================
# Evaluation
# ======================================================================
def evaluate(
    name: str,
    pipeline: Pipeline,
    X_train: pd.DataFrame,
    X_test: pd.DataFrame,
    y_train: pd.Series,
    y_test: pd.Series,
) -> dict:
    """Fit pipeline, predict, and return metrics dict."""
    pipeline.fit(X_train, y_train)
    preds = pipeline.predict(X_test)

    mae  = mean_absolute_error(y_test, preds)
    rmse = math.sqrt(mean_squared_error(y_test, preds))
    r2   = r2_score(y_test, preds)

    return {
        "model_name": name,
        "mae":        round(mae, 2),
        "rmse":       round(rmse, 2),
        "r2_score":   round(r2, 6),
        "_pipeline":  pipeline,
        "_preds":     preds,
    }


def print_comparison_table(results: list[dict]) -> None:
    """Print a formatted comparison table of all model results."""
    _section("Model Comparison")
    print(f"  {'Model':<35} {'MAE':>15} {'RMSE':>18} {'R2 Score':>10}")
    print(f"  {'-'*35} {'-'*15} {'-'*18} {'-'*10}")
    for r in results:
        print(
            f"  {r['model_name']:<35} "
            f"{r['mae']:>15,.0f} "
            f"{r['rmse']:>18,.0f} "
            f"{r['r2_score']:>10.4f}"
        )


# ======================================================================
# Artifact saving
# ======================================================================
def save_model(pipeline: Pipeline) -> None:
    """Pickle the complete pipeline to model/house_price_model.pkl."""
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    with MODEL_PATH.open("wb") as fh:
        pickle.dump(pipeline, fh)
    print(f"\n  Model saved   : {MODEL_PATH.resolve()}")
    print(f"  File size     : {MODEL_PATH.stat().st_size / 1024:.1f} KB")


def save_metrics(best: dict, all_results: list[dict]) -> None:
    """Write model_metrics.json with best model and all candidates."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "training_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "dataset":       DATASET_PATH.name,
        "best_model": {
            "model_name": best["model_name"],
            "mae":        best["mae"],
            "rmse":       best["rmse"],
            "r2_score":   best["r2_score"],
        },
        "all_models": [
            {
                "model_name": r["model_name"],
                "mae":        r["mae"],
                "rmse":       r["rmse"],
                "r2_score":   r["r2_score"],
            }
            for r in all_results
        ],
    }
    with METRICS_PATH.open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
    print(f"  Metrics saved : {METRICS_PATH.resolve()}")


def save_prediction_samples(best: dict, y_test: pd.Series, n: int = 20) -> None:
    """Write prediction_samples.csv with actual, predicted, and error columns."""
    preds  = best["_preds"]
    actual = y_test.values
    idx    = range(min(n, len(actual)))
    df = pd.DataFrame({
        "actual_price":    [actual[i] for i in idx],
        "predicted_price": [round(preds[i], 2) for i in idx],
        "error":           [round(preds[i] - actual[i], 2) for i in idx],
    })
    df.to_csv(str(SAMPLES_PATH), index=False)
    print(f"  Samples saved : {SAMPLES_PATH.resolve()}")


# ======================================================================
# Main
# ======================================================================
def main() -> None:
    _banner("House Price Prediction v2 - Phase 3 Training Pipeline")
    print(f"  Started       : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # 1. Load data
    X, y = load_dataset()

    # 2. Split
    _section("Train / Test Split")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42
    )
    print(f"  Training rows : {len(X_train)}")
    print(f"  Testing rows  : {len(X_test)}")

    # 3. Build preprocessor (shared across all pipelines)
    preprocessor = build_preprocessor()

    # 4. Train and evaluate all candidates
    _section("Training Models")
    candidates  = build_candidates()
    all_results: list[dict] = []

    for name, estimator in candidates.items():
        print(f"\n  Training: {name} ...", end=" ", flush=True)
        pipeline = Pipeline([
            ("preprocessor", preprocessor),
            ("model", estimator),
        ])
        result = evaluate(name, pipeline, X_train, X_test, y_train, y_test)
        all_results.append(result)
        print(f"done  |  R2={result['r2_score']:.4f}  MAE={result['mae']:,.0f}")

    # 5. Select best by R2
    best = max(all_results, key=lambda r: r["r2_score"])

    # 6. Print comparison table
    print_comparison_table(all_results)

    # 7. Report best model
    _section("Best Model Selected")
    print(f"  Model         : {best['model_name']}")
    print(f"  R2 Score      : {best['r2_score']:.4f}")
    print(f"  MAE           : PKR {best['mae']:,.0f}")
    print(f"  RMSE          : PKR {best['rmse']:,.0f}")

    # 8. Save all artifacts
    _section("Saving Artifacts")
    save_model(best["_pipeline"])
    save_metrics(best, all_results)
    save_prediction_samples(best, y_test)

    # 9. Final banner
    _banner("Phase 3 Training Complete")
    print(f"  Finished      : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Model         : {best['model_name']}")
    print(f"  R2 Score      : {best['r2_score']:.4f}")
    print(f"  Saved to      : model/house_price_model.pkl")
    print(f"  Metrics       : results/model_metrics.json")
    print(f"  Samples       : results/prediction_samples.csv")
    print("=" * 60)


if __name__ == "__main__":
    main()
