"""
collector/exporter.py
DataExporter for the House Price Prediction Pipeline.
Reads all records from SQLite and exports to CSV and XLSX.
"""
from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from collector.config import CONFIG
from collector.database import DatabaseManager
from collector.logger import get_logger

logger = get_logger("exporter")

_EXPORT_STEM = "house_data_sindh"


class DataExporter:
    """Exports property records from SQLite to CSV and XLSX."""

    def __init__(self) -> None:
        self._final_dir = CONFIG.final_data_dir
        self._db        = DatabaseManager()

    # ------------------------------------------------------------------
    # Export
    # ------------------------------------------------------------------
    def export(self) -> None:
        """Fetch all records and write house_data_sindh.csv and .xlsx."""
        self._final_dir.mkdir(parents=True, exist_ok=True)

        with self._db:
            self._db.create_tables()
            properties = self._db.get_all_properties()

        if not properties:
            logger.warning("No records found in the database to export.")
            print("No records found in the database to export.")
            return

        records = [p.to_dict() for p in properties]
        df = pd.DataFrame(records)

        csv_path  = self._final_dir / f"{_EXPORT_STEM}.csv"
        xlsx_path = self._final_dir / f"{_EXPORT_STEM}.xlsx"

        df.to_csv(csv_path, index=False)
        logger.info("Exported CSV : %s", csv_path)

        df.to_excel(xlsx_path, index=False, engine="openpyxl")
        logger.info("Exported XLSX: %s", xlsx_path)

        print("\n" + "=" * 50)
        print("  Export completed successfully")
        print("=" * 50)
        print(f"  Total records exported : {len(df)}")
        print(f"  CSV  : {csv_path.resolve()}")
        print(f"  XLSX : {xlsx_path.resolve()}")
        print("=" * 50)


# ======================================================================
# Self-test
# ======================================================================
if __name__ == "__main__":
    exporter = DataExporter()
    exporter.export()
    print("DataExporter module loaded successfully.")
