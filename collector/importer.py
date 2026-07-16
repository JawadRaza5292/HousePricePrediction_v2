"""
collector/importer.py
DataImporter for the House Price Prediction Pipeline.
Reads cleaned CSV/XLSX files and inserts records into SQLite.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from collector.config import CONFIG
from collector.database import DatabaseManager
from collector.logger import get_logger
from collector.models import Property
from collector.validator import PropertyValidator

logger = get_logger("importer")


class DataImporter:
    """Imports cleaned property records from CSV/XLSX into SQLite."""

    def __init__(self) -> None:
        self._cleaned_dir = CONFIG.cleaned_data_dir
        self._db           = DatabaseManager()
        self._validator    = PropertyValidator()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _read_file(self, path: Path) -> Optional[pd.DataFrame]:
        try:
            if path.suffix.lower() == ".csv":
                return pd.read_csv(path, dtype=str)
            if path.suffix.lower() in {".xlsx", ".xls"}:
                return pd.read_excel(path, dtype=str)
            logger.warning("Unsupported file type: %s", path.name)
            return None
        except Exception as exc:
            logger.error("Failed to read %s: %s", path.name, exc)
            return None

    def _row_to_property(self, row: dict) -> Property:
        """Convert a DataFrame row (dict) to a Property object."""
        return Property.from_dict(row)

    # ------------------------------------------------------------------
    # Import a single file
    # ------------------------------------------------------------------
    def import_file(self, path: Path) -> dict:
        """
        Import all records from a single cleaned file.

        Returns:
            dict with keys: imported, skipped, errors, total
        """
        df = self._read_file(path)
        if df is None:
            return {"imported": 0, "skipped": 0, "errors": 0, "total": 0}

        # Normalize column names to lowercase
        df.columns = [c.strip().lower() for c in df.columns]

        imported = skipped = errors = 0

        self._db.create_connection()
        self._db.create_tables()

        for _, row in df.iterrows():
            row_dict = {k: (None if pd.isna(v) else v) for k, v in row.items()}
            try:
                prop = self._row_to_property(row_dict)
                is_valid, errs, _ = self._validator.validate_property(prop)
                if not is_valid:
                    logger.warning("Skipping invalid record %s: %s", prop.house_id, errs)
                    skipped += 1
                    continue
                inserted = self._db.insert_property(prop)
                if inserted:
                    imported += 1
                else:
                    skipped += 1
            except Exception as exc:
                logger.error("Error processing row: %s", exc)
                errors += 1

        self._db.close()
        return {
            "imported": imported,
            "skipped": skipped,
            "errors": errors,
            "total": len(df),
        }

    # ------------------------------------------------------------------
    # Import all cleaned files
    # ------------------------------------------------------------------
    def import_all(self) -> None:
        """Import every CSV/XLSX file found in cleaned_data/."""
        files = (
            list(self._cleaned_dir.glob("*.csv"))
            + list(self._cleaned_dir.glob("*.xlsx"))
        )
        if not files:
            logger.warning("No cleaned files found in %s", self._cleaned_dir)
            print(f"No cleaned files found in {self._cleaned_dir}")
            return

        total_imported = total_skipped = total_errors = 0

        for f in files:
            print(f"\nImporting: {f.name}")
            result = self.import_file(f)
            total_imported += result["imported"]
            total_skipped  += result["skipped"]
            total_errors   += result["errors"]
            self._print_summary(f.name, result)

        print("\n" + "=" * 50)
        print("  Import Complete — All Files")
        print("=" * 50)
        print(f"  Total Imported : {total_imported}")
        print(f"  Total Skipped  : {total_skipped}")
        print(f"  Total Errors   : {total_errors}")
        print("=" * 50)

    @staticmethod
    def _print_summary(filename: str, result: dict) -> None:
        print(f"  File     : {filename}")
        print(f"  Total    : {result['total']}")
        print(f"  Imported : {result['imported']}")
        print(f"  Skipped  : {result['skipped']}")
        print(f"  Errors   : {result['errors']}")


# ======================================================================
# Self-test
# ======================================================================
if __name__ == "__main__":
    importer = DataImporter()
    importer.import_all()
    print("DataImporter module loaded successfully.")
