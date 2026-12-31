import json
import pickle
import sqlite3
from pathlib import Path

import pandas as pd
from flask import Flask, jsonify, render_template, request

# Initialize Flask application
app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model" / "house_price_model.pkl"
METRICS_PATH = BASE_DIR / "results" / "model_metrics.json"

# Load the pre-trained pipeline (preprocessing + model)
with MODEL_PATH.open("rb") as file:
    model = pickle.load(file)

FEATURE_COLUMNS = [
    "City",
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
    "Property_Type",
]


def parse_numeric_value(label, value):
    """Convert incoming form values to numeric values with helpful validation."""
    if value is None or str(value).strip() == "":
        raise ValueError(f"{label} is required.")

    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be a valid number.") from exc


def parse_yes_no(label, value):
    """Convert Yes/No values to binary values for the model."""
    if value is None:
        raise ValueError(f"{label} is required.")

    normalized = str(value).strip().lower()
    if normalized in {"yes", "1", "true", "y"}:
        return 1
    if normalized in {"no", "0", "false", "n"}:
        return 0

    raise ValueError(f"{label} must be Yes or No.")


def prepare_feature_frame(payload):
    """Convert the incoming request into a DataFrame matching the training columns."""
    city_value = str(payload.get("city", "")).strip().title()
    property_value = str(payload.get("property_type", "")).strip().title()

    if not city_value:
        raise ValueError("Please choose a valid city.")
    if not property_value:
        raise ValueError("Please choose a valid property type.")

    feature_values = {
        "City": city_value,
        "Area_sqft": parse_numeric_value("Area_sqft", payload.get("area_sqft")),
        "Bedrooms": parse_numeric_value("Bedrooms", payload.get("bedrooms")),
        "Bathrooms": parse_numeric_value("Bathrooms", payload.get("bathrooms")),
        "Floors": parse_numeric_value("Floors", payload.get("floors")),
        "Garage": parse_yes_no("Garage", payload.get("garage")),
        "Age": parse_numeric_value("Age", payload.get("age")),
        "Furnished": parse_yes_no("Furnished", payload.get("furnished")),
        "Solar_System": parse_yes_no("Solar_System", payload.get("solar_system")),
        "Electricity_Backup": parse_yes_no("Electricity_Backup", payload.get("electricity_backup")),
        "Road_Width": parse_numeric_value("Road_Width", payload.get("road_width")),
        "Distance_City": parse_numeric_value("Distance_City", payload.get("distance_city")),
        "Nearby_School": parse_numeric_value("Nearby_School", payload.get("nearby_school")),
        "Nearby_Hospital": parse_numeric_value("Nearby_Hospital", payload.get("nearby_hospital")),
        "Nearby_Market": parse_numeric_value("Nearby_Market", payload.get("nearby_market")),
        "Property_Type": property_value,
    }

    return pd.DataFrame([feature_values], columns=FEATURE_COLUMNS)


@app.route("/")
def index():
    """Render the main prediction page."""
    return render_template("index.html")


@app.route("/analytics")
def analytics():
    """Render the Phase 4 analytics dashboard."""
    from analytics.reports import AnalyticsReporter
    from analytics.connection import analytics_connection
    from collector.config import CONFIG

    # Verify that the snapshot is available before calculating aggregates.
    # Missing data is an availability error, not a zero-property market.
    try:
        with analytics_connection(CONFIG.database_path) as conn:
            conn.execute("SELECT COUNT(*) FROM properties").fetchone()
    except sqlite3.Error:
        app.logger.exception("Analytics snapshot is unavailable")
        return render_template("analytics_unavailable.html"), 503

    reporter = AnalyticsReporter()
    model_metrics = {}
    try:
        model_metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        app.logger.warning("Model metrics are unavailable")

    return render_template(
        "analytics.html",
        stats=reporter._stats.get_summary(),
        city_analysis=reporter._cities.get_summary(),
        property_types=reporter.property_type_distribution(),
        price_ranges=reporter.price_range_distribution(),
        model_metrics=model_metrics,
    )


@app.route("/predict", methods=["POST"])
def predict():
    """Accept form data and return a predicted house price."""
    payload = request.get_json(silent=True)
    if not payload:
        payload = request.form.to_dict()

    if not payload:
        return jsonify({"error": "No input data was received."}), 400

    try:
        feature_frame = prepare_feature_frame(payload)
        prediction = model.predict(feature_frame)[0]
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception:
        return jsonify({"error": "Prediction failed. Please review your entries."}), 400

    formatted_price = f"PKR {prediction:,.0f}"
    return jsonify({"predicted_price": round(float(prediction), 2), "formatted_price": formatted_price})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
