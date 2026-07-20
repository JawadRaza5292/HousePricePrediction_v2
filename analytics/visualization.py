"""
analytics/visualization.py
Chart data preparation for Phase 4 Analytics Dashboard.
Returns Chart.js-compatible dicts — no matplotlib dependency required.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from collector.logger import get_logger
from analytics.city_analysis import CityAnalysis
from analytics.reports import AnalyticsReporter

logger = get_logger("analytics.visualization")

# Consistent colour palette
_CITY_COLORS = [
    "#3B82F6", "#10B981", "#F59E0B", "#EF4444",
    "#8B5CF6", "#06B6D4", "#F97316", "#EC4899",
]
_TYPE_COLORS = [
    "#6366F1", "#22C55E", "#EAB308", "#F43F5E",
    "#14B8A6", "#A855F7",
]


class ChartData:
    """Prepare Chart.js-ready data for the analytics dashboard."""

    def __init__(self, db_path: Path | None = None) -> None:
        self._cities   = CityAnalysis(db_path)
        self._reporter = AnalyticsReporter(db_path)

    def avg_price_by_city_chart(self) -> dict[str, Any]:
        """Bar chart: average price per city."""
        data = self._cities.average_price_by_city()
        labels = list(data.keys())
        values = [round(v / 1_000_000, 2) for v in data.values()]  # in millions
        return {
            "type": "bar",
            "labels": labels,
            "datasets": [{
                "label": "Avg Price (PKR Millions)",
                "data": values,
                "backgroundColor": _CITY_COLORS[: len(labels)],
                "borderRadius": 6,
            }],
            "options": {
                "yAxisLabel": "PKR (Millions)",
                "title": "Average Property Price by City",
            },
        }

    def property_type_distribution_chart(self) -> dict[str, Any]:
        """Doughnut chart: property type distribution."""
        data = self._reporter.property_type_distribution()
        labels = list(data.keys())
        values = list(data.values())
        return {
            "type": "doughnut",
            "labels": labels,
            "datasets": [{
                "label": "Properties",
                "data": values,
                "backgroundColor": _TYPE_COLORS[: len(labels)],
            }],
            "options": {"title": "Property Type Distribution"},
        }

    def price_range_distribution_chart(self) -> dict[str, Any]:
        """Bar chart: property count by price range."""
        buckets = self._reporter.price_range_distribution()
        labels = [b["range"] for b in buckets]
        values = [b["count"] for b in buckets]
        return {
            "type": "bar",
            "labels": labels,
            "datasets": [{
                "label": "Number of Properties",
                "data": values,
                "backgroundColor": _CITY_COLORS[: len(labels)],
                "borderRadius": 6,
            }],
            "options": {
                "yAxisLabel": "Properties",
                "title": "Price Range Distribution",
            },
        }

    def city_property_count_chart(self) -> dict[str, Any]:
        """Horizontal bar chart: property count per city."""
        data = self._cities.property_count_by_city()
        labels = list(data.keys())
        values = list(data.values())
        return {
            "type": "horizontalBar",
            "labels": labels,
            "datasets": [{
                "label": "Properties",
                "data": values,
                "backgroundColor": _CITY_COLORS[: len(labels)],
                "borderRadius": 6,
            }],
            "options": {"title": "Property Count by City"},
        }

    def all_charts(self) -> dict[str, Any]:
        """Return all chart data in a single dict for the dashboard."""
        return {
            "avg_price_by_city":           self.avg_price_by_city_chart(),
            "property_type_distribution":  self.property_type_distribution_chart(),
            "price_range_distribution":    self.price_range_distribution_chart(),
            "city_property_count":         self.city_property_count_chart(),
        }


# ======================================================================
if __name__ == "__main__":
    charts = ChartData()
    all_data = charts.all_charts()
    print("=" * 50)
    print("  ChartData Self-Test")
    print("=" * 50)
    for name, chart in all_data.items():
        print(f"  {name}: {chart['type']} | labels={chart['labels']}")
    print("=" * 50)
