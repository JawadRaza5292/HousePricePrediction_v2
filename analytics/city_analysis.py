"""
analytics/city_analysis.py
City-level property analysis for Phase 4 Analytics Platform.
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from collector.config import CONFIG
from collector.logger import get_logger

logger = get_logger("analytics.city_analysis")


class CityAnalysis:
    """Compute per-city property statistics."""

    def __init__(self, db_path: Path | None = None) -> None:
        self._db_path = db_path or CONFIG.database_path

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self._db_path))
        conn.row_factory = sqlite3.Row
        return conn

    # ------------------------------------------------------------------
    def property_count_by_city(self) -> dict[str, int]:
        """Return number of properties per city, sorted alphabetically."""
        try:
            with self._connect() as conn:
                rows = conn.execute(
                    "SELECT city, COUNT(*) AS cnt FROM properties GROUP BY city ORDER BY city"
                ).fetchall()
                return {r["city"]: r["cnt"] for r in rows}
        except Exception as exc:
            logger.error("property_count_by_city failed: %s", exc)
            return {}

    def average_price_by_city(self) -> dict[str, float]:
        """Return average house price per city, sorted alphabetically."""
        try:
            with self._connect() as conn:
                rows = conn.execute(
                    """
                    SELECT city, ROUND(AVG(house_price), 2) AS avg_price
                    FROM properties
                    WHERE house_price > 0
                    GROUP BY city
                    ORDER BY city
                    """
                ).fetchall()
                return {r["city"]: r["avg_price"] for r in rows}
        except Exception as exc:
            logger.error("average_price_by_city failed: %s", exc)
            return {}

    def highest_price_city(self) -> dict[str, Any]:
        """Return the city with the highest average property price."""
        try:
            with self._connect() as conn:
                row = conn.execute(
                    """
                    SELECT city, ROUND(AVG(house_price), 2) AS avg_price
                    FROM properties
                    WHERE house_price > 0
                    GROUP BY city
                    ORDER BY avg_price DESC
                    LIMIT 1
                    """
                ).fetchone()
                return {"city": row["city"], "average_price": row["avg_price"]} if row else {}
        except Exception as exc:
            logger.error("highest_price_city failed: %s", exc)
            return {}

    def lowest_price_city(self) -> dict[str, Any]:
        """Return the city with the lowest average property price."""
        try:
            with self._connect() as conn:
                row = conn.execute(
                    """
                    SELECT city, ROUND(AVG(house_price), 2) AS avg_price
                    FROM properties
                    WHERE house_price > 0
                    GROUP BY city
                    ORDER BY avg_price ASC
                    LIMIT 1
                    """
                ).fetchone()
                return {"city": row["city"], "average_price": row["avg_price"]} if row else {}
        except Exception as exc:
            logger.error("lowest_price_city failed: %s", exc)
            return {}

    def full_city_stats(self) -> list[dict[str, Any]]:
        """Return count, avg, min, max price for every city."""
        try:
            with self._connect() as conn:
                rows = conn.execute(
                    """
                    SELECT
                        city,
                        COUNT(*)                    AS property_count,
                        ROUND(AVG(house_price), 2)  AS average_price,
                        ROUND(MIN(house_price), 2)  AS minimum_price,
                        ROUND(MAX(house_price), 2)  AS maximum_price
                    FROM properties
                    WHERE house_price > 0
                    GROUP BY city
                    ORDER BY city
                    """
                ).fetchall()
                return [dict(r) for r in rows]
        except Exception as exc:
            logger.error("full_city_stats failed: %s", exc)
            return []

    def get_summary(self) -> dict[str, Any]:
        """Return all city analytics in a single dict."""
        return {
            "property_count_by_city": self.property_count_by_city(),
            "average_price_by_city":  self.average_price_by_city(),
            "highest_price_city":     self.highest_price_city(),
            "lowest_price_city":      self.lowest_price_city(),
            "city_details":           self.full_city_stats(),
        }


# ======================================================================
if __name__ == "__main__":
    ca = CityAnalysis()
    print("=" * 50)
    print("  CityAnalysis Self-Test")
    print("=" * 50)
    print("  Count by city  :", ca.property_count_by_city())
    print("  Highest city   :", ca.highest_price_city())
    print("  Lowest city    :", ca.lowest_price_city())
    print("=" * 50)
