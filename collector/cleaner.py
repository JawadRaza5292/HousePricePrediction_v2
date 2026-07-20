"""
collector/cleaner.py
DataCleaner for the House Price Prediction Pipeline.
Reads raw CSV/XLSX files (including multi-sheet workbooks),
cleans them, and writes to cleaned_data/.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import List, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from collector.config import CONFIG
from collector.logger import get_logger

logger = get_logger("cleaner")

_CITY_MAP: dict[str, str] = {
    city.lower(): city for city in CONFIG.SUPPORTED_CITIES
}

_PROPERTY_TYPE_MAP: dict[str, str] = {
    pt.lower(): pt for pt in CONFIG.SUPPORTED_PROPERTY_TYPES
}

_YES_VALUES = {"yes", "y", "true", "1"}
_NO_VALUES  = {"no",  "n", "false", "0"}

# Canonical output column order (22 columns)
_OUTPUT_COLUMNS = [
    "house_id", "source", "listing_url", "collection_date",
    "city", "area", "area_sqft", "bedrooms", "bathrooms", "floors",
    "garage", "age", "furnished", "solar_system", "electricity_backup",
    "road_width", "distance_city", "nearby_school", "nearby_hospital",
    "nearby_market", "property_type", "house_price",
]


def _normalize_column_name(col: str) -> str:
    """Convert any column header to lowercase_underscore format."""
    return col.strip().lower().replace(" ", "_")


class DataCleaner:
    """Cleans raw property datasets and writes sanitized output."""

    def __init__(self) -> None:
        self._raw_dir     = CONFIG.raw_data_dir
        self._cleaned_dir = CONFIG.cleaned_data_dir

    # ------------------------------------------------------------------
    # Readers
    # ------------------------------------------------------------------
    def _read_excel_all_sheets(self, path: Path) -> tuple[Optional[pd.DataFrame], List[str]]:
        """
        Read every sheet from an Excel workbook, combine into one DataFrame.
        If a row's 'city' column is empty, the sheet name is used as the city.

        Returns:
            (combined_df, sheet_names) or (None, []) on failure.
        """
        try:
            xl = pd.ExcelFile(str(path))
            sheet_names = xl.sheet_names
            frames: List[pd.DataFrame] = []

            for sheet in sheet_names:
                df = xl.parse(sheet, dtype=str)
                if df.empty:
                    logger.warning("Sheet '%s' is empty, skipping.", sheet)
                    continue

                # Normalize column names to lowercase_underscore
                df.columns = [_normalize_column_name(c) for c in df.columns]

                # Fill missing city values with the sheet name
                if "city" in df.columns:
                    df["city"] = df["city"].apply(
                        lambda v: sheet if (pd.isna(v) or str(v).strip() == "") else v
                    )
                else:
                    df["city"] = sheet

                frames.append(df)
                logger.info("Sheet '%s': %d rows loaded.", sheet, len(df))

            if not frames:
                return None, sheet_names

            combined = pd.concat(frames, ignore_index=True)
            return combined, sheet_names

        except Exception as exc:
            logger.error("Failed to read Excel workbook %s: %s", path.name, exc)
            return None, []

    def _read_csv(self, path: Path) -> Optional[pd.DataFrame]:
        """Read a CSV file and normalize its column names."""
        try:
            df = pd.read_csv(path, dtype=str)
            df.columns = [_normalize_column_name(c) for c in df.columns]
            return df
        except Exception as exc:
            logger.error("Failed to read CSV %s: %s", path.name, exc)
            return None

    # ------------------------------------------------------------------
    # Cleaning steps
    # ------------------------------------------------------------------
    def remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Drop fully duplicate rows."""
        before = len(df)
        df = df.drop_duplicates()
        logger.info("remove_duplicates: %d -> %d", before, len(df))
        return df

    def remove_empty_rows(self, df: pd.DataFrame) -> pd.DataFrame:
        """Drop rows where all values are NaN."""
        before = len(df)
        df = df.dropna(how="all")
        logger.info("remove_empty_rows: %d -> %d", before, len(df))
        return df

    def trim_spaces(self, df: pd.DataFrame) -> pd.DataFrame:
        """Strip leading/trailing whitespace from all string columns."""
        str_cols = df.select_dtypes(include=["object", "string"]).columns
        df[str_cols] = df[str_cols].apply(lambda col: col.str.strip())
        return df

    def normalize_city_names(self, df: pd.DataFrame) -> pd.DataFrame:
        """Map city values to canonical names; unknown cities kept as title-case."""
        if "city" in df.columns:
            df["city"] = df["city"].apply(
                lambda v: _CITY_MAP.get(str(v).strip().lower(), str(v).strip().title())
                if pd.notna(v) else v
            )
        return df

    def normalize_property_types(self, df: pd.DataFrame) -> pd.DataFrame:
        """Map property_type values to canonical names."""
        if "property_type" in df.columns:
            df["property_type"] = df["property_type"].apply(
                lambda v: _PROPERTY_TYPE_MAP.get(
                    str(v).strip().lower(), str(v).strip().title()
                ) if pd.notna(v) else v
            )
        return df

    def normalize_yes_no_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize yes/no columns to 'Yes' / 'No'."""
        yes_no_cols = [
            "garage", "furnished", "solar_system", "electricity_backup",
            "nearby_school", "nearby_hospital", "nearby_market",
        ]
        for col in yes_no_cols:
            if col in df.columns:
                df[col] = df[col].apply(self._normalize_yn)
        return df

    @staticmethod
    def _normalize_yn(value) -> str:
        if pd.isna(value):
            return ""
        v = str(value).strip().lower()
        if v in _YES_VALUES:
            return "Yes"
        if v in _NO_VALUES:
            return "No"
        return str(value).strip()

    def convert_price_to_numeric(self, df: pd.DataFrame) -> pd.DataFrame:
        """Coerce house_price to float; non-numeric become NaN."""
        if "house_price" in df.columns:
            df["house_price"] = pd.to_numeric(df["house_price"], errors="coerce")
        return df

    def convert_area_to_numeric(self, df: pd.DataFrame) -> pd.DataFrame:
        """Coerce area_sqft to float; non-numeric become NaN."""
        if "area_sqft" in df.columns:
            df["area_sqft"] = pd.to_numeric(df["area_sqft"], errors="coerce")
        return df

    def remove_invalid_records(self, df: pd.DataFrame) -> pd.DataFrame:
        """Drop rows with missing/non-positive price, area, city, or property_type."""
        before = len(df)
        if "house_price" in df.columns:
            df = df[df["house_price"].notna() & (df["house_price"] > 0)]
        if "area_sqft" in df.columns:
            df = df[df["area_sqft"].notna() & (df["area_sqft"] > 0)]
        if "city" in df.columns:
            df = df[df["city"].notna() & (df["city"].str.strip() != "")]
        if "property_type" in df.columns:
            df = df[df["property_type"].notna() & (df["property_type"].str.strip() != "")]
        logger.info("remove_invalid_records: %d -> %d", before, len(df))
        return df

    # ------------------------------------------------------------------
    # Column alignment
    # ------------------------------------------------------------------
    def _align_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Reorder and select only the 22 canonical output columns.
        Missing columns are added as empty strings.
        """
        for col in _OUTPUT_COLUMNS:
            if col not in df.columns:
                df[col] = ""
        return df[_OUTPUT_COLUMNS].copy()

    # ------------------------------------------------------------------
    # Summary & save
    # ------------------------------------------------------------------
    def generate_cleaning_summary(
        self,
        filename: str,
        sheet_names: List[str],
        rows_before: int,
        rows_after: int,
        duplicates_removed: int,
        invalid_removed: int,
        out_path: Path,
    ) -> None:
        """Print and log the cleaning summary."""
        sheets_str = "\n".join(f"    {s}" for s in sheet_names)
        summary = (
            f"\n{'=' * 50}\n"
            f"  Cleaning Summary -- {filename}\n"
            f"{'=' * 50}\n"
            f"  Sheets Processed:\n{sheets_str}\n\n"
            f"  Rows Before        : {rows_before}\n"
            f"  Duplicates Removed : {duplicates_removed}\n"
            f"  Invalid Removed    : {invalid_removed}\n"
            f"  Rows After         : {rows_after}\n"
            f"{'=' * 50}\n"
            f"  Cleaning Completed Successfully\n\n"
            f"  Saved: {out_path}\n"
            f"{'=' * 50}"
        )
        print(summary)
        logger.info(summary)

    def save_cleaned_dataset(self, df: pd.DataFrame, filename: str) -> Path:
        """Save the cleaned DataFrame as CSV to cleaned_data/."""
        self._cleaned_dir.mkdir(parents=True, exist_ok=True)
        stem = Path(filename).stem
        out_path = self._cleaned_dir / f"{stem}_cleaned.csv"
        df.to_csv(str(out_path), index=False)
        logger.info("Saved cleaned file: %s", out_path)
        return out_path

    # ------------------------------------------------------------------
    # Main pipeline — single file
    # ------------------------------------------------------------------
    def clean_file(self, path: Path) -> Optional[pd.DataFrame]:
        """Run the full cleaning pipeline on a single CSV or multi-sheet XLSX."""
        suffix = path.suffix.lower()

        if suffix in {".xlsx", ".xls"}:
            df, sheet_names = self._read_excel_all_sheets(path)
        elif suffix == ".csv":
            df = self._read_csv(path)
            sheet_names = ["CSV"]
        else:
            logger.warning("Unsupported file type: %s", path.name)
            return None

        if df is None or df.empty:
            logger.warning("No data loaded from %s", path.name)
            print(f"No data loaded from {path.name}")
            return None

        rows_before = len(df)

        df = self.remove_empty_rows(df)
        before_dedup = len(df)
        df = self.remove_duplicates(df)
        duplicates_removed = before_dedup - len(df)

        df = self.trim_spaces(df)
        df = self.normalize_city_names(df)
        df = self.normalize_property_types(df)
        df = self.normalize_yes_no_values(df)
        df = self.convert_price_to_numeric(df)
        df = self.convert_area_to_numeric(df)

        before_invalid = len(df)
        df = self.remove_invalid_records(df)
        invalid_removed = before_invalid - len(df)

        df = self._align_columns(df)
        df = df.reset_index(drop=True)

        out_path = self.save_cleaned_dataset(df, path.name)

        self.generate_cleaning_summary(
            filename=path.name,
            sheet_names=sheet_names,
            rows_before=rows_before,
            rows_after=len(df),
            duplicates_removed=duplicates_removed,
            invalid_removed=invalid_removed,
            out_path=out_path,
        )
        return df

    # ------------------------------------------------------------------
    # Main pipeline — all files
    # ------------------------------------------------------------------
    def clean_all(self) -> None:
        """Clean every CSV/XLSX file found in raw_data/."""
        files = (
            list(self._raw_dir.glob("*.csv"))
            + list(self._raw_dir.glob("*.xlsx"))
            + list(self._raw_dir.glob("*.xls"))
        )
        if not files:
            logger.warning("No raw data files found in %s", self._raw_dir)
            print(f"No raw data files found in {self._raw_dir}")
            return
        for f in files:
            logger.info("Cleaning: %s", f.name)
            self.clean_file(f)


# ======================================================================
# Self-test
# ======================================================================
if __name__ == "__main__":
    cleaner = DataCleaner()
    cleaner.clean_all()
    print("DataCleaner module loaded successfully.")
# ======================================================================
# Database/API compatibility cleaner
# Used by collector.service.py
# ======================================================================

class PropertyCleaner:
    """
    Compatibility cleaner for API/database property records.

    The DataCleaner class above handles CSV/XLSX datasets.
    This class handles individual property dictionaries
    coming from FastAPI requests.
    """

    def __init__(self):
        pass

    def clean_text(self, text: str) -> str:
        """Strip and collapse internal whitespace. Returns '' for None."""
        if text is None:
            return ""
        import re
        return re.sub(r" +", " ", text).strip()

    def clean_price(self, price) -> float:
        """Convert formatted price string (e.g. 'PKR 5,000,000') to float."""
        try:
            return float(str(price).replace("PKR", "").replace(",", "").strip())
        except (ValueError, TypeError):
            return 0.0

    def clean(self, property_data: dict) -> dict:
        """
        Clean a single property record before database insertion.
        """

        cleaned = {}

        for key, value in property_data.items():

            # Remove extra spaces
            if isinstance(value, str):
                value = value.strip()

            cleaned[key] = value


        # Normalize city
        if "city" in cleaned and cleaned["city"]:
            cleaned["city"] = str(cleaned["city"]).title()


        # Normalize property type
        if "property_type" in cleaned and cleaned["property_type"]:
            cleaned["property_type"] = str(
                cleaned["property_type"]
            ).title()


        # Normalize Yes/No fields
        yes_no_fields = [
            "garage",
            "furnished",
            "solar_system",
            "electricity_backup"
        ]

        for field in yes_no_fields:

            if field in cleaned:

                value = str(cleaned[field]).lower()

                if value in {"yes", "y", "true", "1"}:
                    cleaned[field] = "Yes"

                elif value in {"no", "n", "false", "0"}:
                    cleaned[field] = "No"


        return cleaned