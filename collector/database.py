"""
collector/database.py
DatabaseManager for the House Price Prediction Pipeline.
Handles all SQLite operations for the properties table.
"""
from __future__ import annotations

import sqlite3
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from collector.config import CONFIG
from collector.logger import get_logger
from collector.models import Property

logger = get_logger("database")

_CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS properties (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    house_id            TEXT    UNIQUE,
    source              TEXT,
    listing_url         TEXT    UNIQUE,
    collection_date     TEXT,
    city                TEXT,
    area                TEXT,
    area_sqft           REAL,
    bedrooms            INTEGER,
    bathrooms           INTEGER,
    floors              INTEGER,
    garage              TEXT,
    age                 INTEGER,
    furnished           TEXT,
    solar_system        TEXT,
    electricity_backup  TEXT,
    road_width          REAL,
    distance_city       REAL,
    nearby_school       TEXT,
    nearby_hospital     TEXT,
    nearby_market       TEXT,
    property_type       TEXT,
    house_price         REAL,
    latitude            REAL,
    longitude           REAL,
    description         TEXT,
    created_at          TEXT,
    updated_at          TEXT
)
"""

_INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_city          ON properties (city)",
    "CREATE INDEX IF NOT EXISTS idx_area          ON properties (area)",
    "CREATE INDEX IF NOT EXISTS idx_house_price   ON properties (house_price)",
]

_INSERT_SQL = """
INSERT OR IGNORE INTO properties (
    house_id, source, listing_url, collection_date,
    city, area, area_sqft, bedrooms, bathrooms, floors,
    garage, age, furnished, solar_system, electricity_backup,
    road_width, distance_city, nearby_school, nearby_hospital,
    nearby_market, property_type, house_price, latitude, longitude,
    description, created_at, updated_at
) VALUES (
    :house_id, :source, :listing_url, :collection_date,
    :city, :area, :area_sqft, :bedrooms, :bathrooms, :floors,
    :garage, :age, :furnished, :solar_system, :electricity_backup,
    :road_width, :distance_city, :nearby_school, :nearby_hospital,
    :nearby_market, :property_type, :house_price, :latitude, :longitude,
    :description, :created_at, :updated_at
)
"""

_UPDATE_SQL = """
UPDATE properties SET
    source=:source, listing_url=:listing_url, collection_date=:collection_date,
    city=:city, area=:area, area_sqft=:area_sqft, bedrooms=:bedrooms,
    bathrooms=:bathrooms, floors=:floors, garage=:garage, age=:age,
    furnished=:furnished, solar_system=:solar_system,
    electricity_backup=:electricity_backup, road_width=:road_width,
    distance_city=:distance_city, nearby_school=:nearby_school,
    nearby_hospital=:nearby_hospital, nearby_market=:nearby_market,
    property_type=:property_type, house_price=:house_price,
    latitude=:latitude, longitude=:longitude, description=:description,
    updated_at=:updated_at
WHERE house_id=:house_id
"""


def _row_to_property(row: sqlite3.Row) -> Property:
    """Convert a sqlite3.Row to a Property object."""
    return Property.from_dict(dict(row))


class DatabaseManager:
    """Manages all SQLite interactions for the properties database."""

    def __init__(self, db_path: Optional[Path] = None, database_path: Optional[Path] = None) -> None:
        self._db_path = database_path or db_path or CONFIG.database_path
        self._conn: Optional[sqlite3.Connection] = None

    # ------------------------------------------------------------------
    # Context manager support
    # ------------------------------------------------------------------
    def __enter__(self) -> "DatabaseManager":
        self.create_connection()
        return self

    def __exit__(self, *_) -> None:
        self.close()

    # ------------------------------------------------------------------
    # Connection
    # ------------------------------------------------------------------
    def connect(self) -> sqlite3.Connection:
        """Return the active connection, opening it if needed."""
        return self._get_conn()

    def create_connection(self) -> None:
        """Open the SQLite connection and enable WAL + row_factory."""
        try:
            self._db_path.parent.mkdir(parents=True, exist_ok=True)
            self._conn = sqlite3.connect(str(self._db_path))
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA journal_mode=WAL")
            logger.info("Connected to database: %s", self._db_path)
        except sqlite3.Error as exc:
            logger.error("Connection failed: %s", exc)
            raise

    def _get_conn(self) -> sqlite3.Connection:
        if self._conn is None:
            self.create_connection()
        return self._conn  # type: ignore[return-value]

    # ------------------------------------------------------------------
    # Schema
    # ------------------------------------------------------------------
    def create_tables(self) -> None:
        """Create the properties table and indexes if they do not exist."""
        try:
            conn = self._get_conn()
            conn.execute(_CREATE_TABLE_SQL)
            for idx_sql in _INDEXES:
                conn.execute(idx_sql)
            conn.commit()
            logger.info("Tables and indexes created.")
        except sqlite3.Error as exc:
            logger.error("create_tables failed: %s", exc)
            raise

    # ------------------------------------------------------------------
    # Write operations
    # ------------------------------------------------------------------
    def insert_property(self, prop: Property) -> Optional[Property]:
        """Insert a property record. Returns the Property with .id set, or None if skipped."""
        try:
            data = prop.to_dict()
            data.pop("id", None)
            conn = self._get_conn()
            cursor = conn.execute(_INSERT_SQL, data)
            conn.commit()
            if cursor.rowcount > 0:
                prop.id = cursor.lastrowid
                logger.info("Inserted property: %s", prop.house_id)
                return prop
            logger.debug("Skipped duplicate: %s", prop.house_id)
            return None
        except sqlite3.Error as exc:
            logger.error("insert_property failed: %s", exc)
            return None

    def update_property(self, prop: Property) -> bool:
        """Update an existing property by house_id. Returns True on success."""
        try:
            data = prop.to_dict()
            data["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor = self._get_conn().execute(_UPDATE_SQL, data)
            self._get_conn().commit()
            updated = cursor.rowcount > 0
            if updated:
                logger.info("Updated property: %s", prop.house_id)
            return updated
        except sqlite3.Error as exc:
            logger.error("update_property failed: %s", exc)
            return False

    def delete_property(self, house_id: str) -> bool:
        """Delete a property by house_id. Returns True on success."""
        try:
            cursor = self._get_conn().execute(
                "DELETE FROM properties WHERE house_id=?", (house_id,)
            )
            self._get_conn().commit()
            deleted = cursor.rowcount > 0
            if deleted:
                logger.info("Deleted property: %s", house_id)
            return deleted
        except sqlite3.Error as exc:
            logger.error("delete_property failed: %s", exc)
            return False

    # ------------------------------------------------------------------
    # Read operations
    # ------------------------------------------------------------------
    def get_property_by_id(self, id_value) -> Optional[Property]:
        """Fetch by house_id (str) or by integer row id."""
        try:
            if isinstance(id_value, int):
                row = self._get_conn().execute(
                    "SELECT * FROM properties WHERE id=?", (id_value,)
                ).fetchone()
            else:
                row = self._get_conn().execute(
                    "SELECT * FROM properties WHERE house_id=?", (id_value,)
                ).fetchone()
            return _row_to_property(row) if row else None
        except sqlite3.Error as exc:
            logger.error("get_property_by_id failed: %s", exc)
            return None

    def get_all_properties(self) -> List[Property]:
        """Return all property records."""
        try:
            rows = self._get_conn().execute(
                "SELECT * FROM properties ORDER BY id"
            ).fetchall()
            return [_row_to_property(r) for r in rows]
        except sqlite3.Error as exc:
            logger.error("get_all_properties failed: %s", exc)
            return []

    def search_by_city(self, city: str) -> List[Property]:
        """Return all properties matching the given city (case-insensitive)."""
        try:
            rows = self._get_conn().execute(
                "SELECT * FROM properties WHERE LOWER(city)=LOWER(?)", (city,)
            ).fetchall()
            return [_row_to_property(r) for r in rows]
        except sqlite3.Error as exc:
            logger.error("search_by_city failed: %s", exc)
            return []

    def search_by_area(self, area: str) -> List[Property]:
        """Return all properties matching the given area (case-insensitive)."""
        try:
            rows = self._get_conn().execute(
                "SELECT * FROM properties WHERE LOWER(area)=LOWER(?)", (area,)
            ).fetchall()
            return [_row_to_property(r) for r in rows]
        except sqlite3.Error as exc:
            logger.error("search_by_area failed: %s", exc)
            return []

    def search_by_price_range(self, min_price: float, max_price: float) -> List[Property]:
        """Return properties within the given price range."""
        try:
            rows = self._get_conn().execute(
                "SELECT * FROM properties WHERE house_price BETWEEN ? AND ?",
                (min_price, max_price),
            ).fetchall()
            return [_row_to_property(r) for r in rows]
        except sqlite3.Error as exc:
            logger.error("search_by_price_range failed: %s", exc)
            return []

    def search_by_property_type(self, property_type: str) -> List[Property]:
        """Return properties matching the given property type (case-insensitive)."""
        try:
            rows = self._get_conn().execute(
                "SELECT * FROM properties WHERE LOWER(property_type)=LOWER(?)",
                (property_type,),
            ).fetchall()
            return [_row_to_property(r) for r in rows]
        except sqlite3.Error as exc:
            logger.error("search_by_property_type failed: %s", exc)
            return []

    def count_records(self) -> int:
        """Return the total number of property records."""
        try:
            row = self._get_conn().execute(
                "SELECT COUNT(*) FROM properties"
            ).fetchone()
            return row[0] if row else 0
        except sqlite3.Error as exc:
            logger.error("count_records failed: %s", exc)
            return 0

    # ------------------------------------------------------------------
    # Close
    # ------------------------------------------------------------------
    def close(self) -> None:
        """Close the database connection."""
        if self._conn:
            self._conn.close()
            self._conn = None
            logger.info("Database connection closed.")


# ======================================================================
# Self-test
# ======================================================================
if __name__ == "__main__":
    with DatabaseManager() as db:
        db.create_tables()
        print("Database initialized successfully")
        print(f"Database Path : {CONFIG.database_path.resolve()}")
        print(f"Total Records : {db.count_records()}")
