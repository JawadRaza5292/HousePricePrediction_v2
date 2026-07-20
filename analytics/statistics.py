"""
analytics/statistics.py
Core property statistics for Phase 4 Analytics Platform.
Queries the SQLite database directly for performance.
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

logger = get_logger("analytics.statistics")


class PropertyStatistics:
    """Compute aggregate statistics over all property records."""

    def __init__(self, db_path: Path | None = None) -> None:
        self._db_path = db_path or CONFIG.database_path

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self._db_path))
        conn.row_factory = sqlite3.Row
        return conn

    # ------------------------------------------------------------------
    def total_property_count(self) -> int:
        """Return total number of property records."""
        try:
            with self._connect() as conn:
                return conn.execute("SELECT COUNT(*) FROM properties").fetchone()[0]
        except Exception as exc:
            logger.error("total_property_count failed: %s", exc)
            return 0

    def average_property_price(self) -> float:
        """Return average house price across all properties."""
        try:
            with self._connect() as conn:
                row = conn.execute(
                    "SELECT AVG(house_price) FROM properties WHERE house_price > 0"
                ).fetchone()
                return round(row[0] or 0.0, 2)
        except Exception as exc:
            logger.error("average_property_price failed: %s", exc)
            return 0.0

    def minimum_price(self) -> float:
        """Return the lowest recorded house price."""
        try:
            with self._connect() as conn:
                row = conn.execute(
                    "SELECT MIN(house_price) FROM properties WHERE house_price > 0"
                ).fetchone()
                return round(row[0] or 0.0, 2)
        except Exception as exc:
            logger.error("minimum_price failed: %s", exc)
            return 0.0

    def maximum_price(self) -> float:
        """Return the highest recorded house price."""
        try:
            with self._connect() as conn:
                row = conn.execute(
                    "SELECT MAX(house_price) FROM properties WHERE house_price > 0"
                ).fetchone()
                return round(row[0] or 0.0, 2)
        except Exception as exc:
            logger.error("maximum_price failed: %s", exc)
            return 0.0

    def average_area(self) -> float:
        """Return average property area in sqft."""
        try:
            with self._connect() as conn:
                row = conn.execute(
                    "SELECT AVG(area_sqft) FROM properties WHERE area_sqft > 0"
                ).fetchone()
                return round(row[0] or 0.0, 2)
        except Exception as exc:
            logger.error("average_area failed: %s", exc)
            return 0.0

    def average_price_per_sqft(self) -> float:
        """Return average price per square foot."""
        try:
            with self._connect() as conn:
                row = conn.execute(
                    """
                    SELECT AVG(house_price / area_sqft)
                    FROM properties
                    WHERE house_price > 0 AND area_sqft > 0
                    """
                ).fetchone()
                return round(row[0] or 0.0, 2)
        except Exception as exc:
            logger.error("average_price_per_sqft failed: %s", exc)
            return 0.0

    def get_summary(self) -> dict[str, Any]:
        """Return all core statistics in a single dict."""
        return {
            "total_properties":      self.total_property_count(),
            "average_price":         self.average_property_price(),
            "minimum_price":         self.minimum_price(),
            "maximum_price":         self.maximum_price(),
            "average_area":          self.average_area(),
            "average_price_per_sqft": self.average_price_per_sqft(),
        }


# ======================================================================
if __name__ == "__main__":
    stats = PropertyStatistics()
    summary = stats.get_summary()
    print("=" * 50)
    print("  PropertyStatistics Self-Test")
    print("=" * 50)
    for k, v in summary.items():
        print(f"  {k:<28}: {v:,.2f}" if isinstance(v, float) else f"  {k:<28}: {v}")
    print("=" * 50)
