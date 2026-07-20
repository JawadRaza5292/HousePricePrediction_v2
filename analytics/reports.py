"""
analytics/reports.py
Analytics report generator for Phase 4 Analytics Platform.
Combines database statistics, city analysis, and ML model metrics.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from collector.config import CONFIG
from collector.logger import get_logger
from analytics.statistics import PropertyStatistics
from analytics.city_analysis import CityAnalysis

logger = get_logger("analytics.reports")

_METRICS_PATH = PROJECT_ROOT / "results" / "model_metrics.json"


class AnalyticsReporter:
    """Assemble complete analytics reports from database and model artifacts."""

    def __init__(self, db_path: Path | None = None) -> None:
        self._stats  = PropertyStatistics(db_path)
        self._cities = CityAnalysis(db_path)
        self._db_path = db_path or CONFIG.database_path

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self._db_path))
        conn.row_factory = sqlite3.Row
        return conn

    # ------------------------------------------------------------------
    def property_type_distribution(self) -> dict[str, int]:
        """Return property count grouped by property_type."""
        try:
            with self._connect() as conn:
                rows = conn.execute(
                    """
                    SELECT property_type, COUNT(*) AS cnt
                    FROM properties
                    GROUP BY property_type
                    ORDER BY cnt DESC
                    """
                ).fetchall()
                return {r["property_type"]: r["cnt"] for r in rows}
        except Exception as exc:
            logger.error("property_type_distribution failed: %s", exc)
            return {}

    def price_range_distribution(self) -> list[dict[str, Any]]:
        """Return property counts bucketed into price ranges (PKR)."""
        buckets = [
            ("Under 5M",    0,          5_000_000),
            ("5M - 10M",    5_000_000,  10_000_000),
            ("10M - 20M",   10_000_000, 20_000_000),
            ("20M - 30M",   20_000_000, 30_000_000),
            ("30M - 40M",   30_000_000, 40_000_000),
            ("Above 40M",   40_000_000, 999_999_999),
        ]
        try:
            with self._connect() as conn:
                result = []
                for label, lo, hi in buckets:
                    cnt = conn.execute(
                        "SELECT COUNT(*) FROM properties WHERE house_price >= ? AND house_price < ?",
                        (lo, hi),
                    ).fetchone()[0]
                    result.append({"range": label, "count": cnt})
                return result
        except Exception as exc:
            logger.error("price_range_distribution failed: %s", exc)
            return []

    def model_performance(self) -> dict[str, Any]:
        """Load and return ML model metrics from results/model_metrics.json."""
        try:
            if not _METRICS_PATH.exists():
                return {}
            data = json.loads(_METRICS_PATH.read_text(encoding="utf-8"))
            best = data.get("best_model", {})
            return {
                "model_name":    best.get("model_name", ""),
                "r2_score":      best.get("r2_score", 0.0),
                "r2_percent":    round(best.get("r2_score", 0.0) * 100, 2),
                "mae":           best.get("mae", 0.0),
                "rmse":          best.get("rmse", 0.0),
                "training_date": data.get("training_date", ""),
                "dataset":       data.get("dataset", ""),
                "all_models":    data.get("all_models", []),
            }
        except Exception as exc:
            logger.error("model_performance failed: %s", exc)
            return {}

    def full_summary(self) -> dict[str, Any]:
        """Return the complete analytics report."""
        return {
            "statistics":               self._stats.get_summary(),
            "city_analysis":            self._cities.get_summary(),
            "property_type_distribution": self.property_type_distribution(),
            "price_range_distribution": self.price_range_distribution(),
            "model_performance":        self.model_performance(),
        }


# ======================================================================
if __name__ == "__main__":
    reporter = AnalyticsReporter()
    print("=" * 50)
    print("  AnalyticsReporter Self-Test")
    print("=" * 50)
    summary = reporter.full_summary()
    print("  Statistics     :", summary["statistics"])
    print("  Highest city   :", summary["city_analysis"]["highest_price_city"])
    print("  Property types :", summary["property_type_distribution"])
    print("  Model          :", summary["model_performance"].get("model_name"))
    print("  R2             :", summary["model_performance"].get("r2_percent"), "%")
    print("=" * 50)
