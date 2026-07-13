from __future__ import annotations

import sqlite3
import sys
from pathlib import Path
from typing import Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from collector.config import CONFIG
from collector.logger import get_logger
from collector.models import Property


logger = get_logger("database")


class DatabaseManager:
    """Manage SQLite persistence for property records."""

    def __init__(self, database_path: Optional[Path] = None) -> None:
        """Initialize database manager."""
        self.database_path = database_path or CONFIG.database_path
        self.connection: Optional[sqlite3.Connection] = None

    def connect(self) -> sqlite3.Connection:
        """Create and return SQLite database connection."""

        if self.connection is not None:
            return self.connection

        try:
            self.database_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            self.connection = sqlite3.connect(
                str(self.database_path)
            )

            self.connection.row_factory = sqlite3.Row

            self.connection.execute(
                "PRAGMA foreign_keys = ON"
            )

            logger.info(
                "Connected to database: %s",
                self.database_path
            )

            return self.connection

        except sqlite3.Error as exc:
            logger.error(
                "Database connection failed: %s",
                exc
            )
            raise

    def close(self) -> None:
        """Close database connection."""

        if self.connection:

            try:
                self.connection.close()

                logger.info(
                    "Database connection closed."
                )

            except sqlite3.Error as exc:

                logger.error(
                    "Error closing database: %s",
                    exc
                )

            finally:
                self.connection = None

    def create_tables(self) -> None:
        """Create properties table and indexes."""

        conn = self.connect()

        try:

            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS properties (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    house_id TEXT UNIQUE,
                    source TEXT,
                    listing_url TEXT UNIQUE,

                    collection_date TEXT,

                    city TEXT,
                    area TEXT,
                    area_sqft REAL,

                    bedrooms INTEGER,
                    bathrooms INTEGER,
                    floors INTEGER,

                    garage TEXT,
                    age INTEGER,

                    furnished TEXT,
                    solar_system TEXT,
                    electricity_backup TEXT,

                    road_width REAL,
                    distance_city REAL,

                    nearby_school TEXT,
                    nearby_hospital TEXT,
                    nearby_market TEXT,

                    property_type TEXT,

                    house_price REAL,

                    latitude REAL,
                    longitude REAL,

                    description TEXT,

                    created_at TEXT,
                    updated_at TEXT
                )
                """
            )

            conn.execute(
                """
                CREATE INDEX IF NOT EXISTS
                idx_properties_city
                ON properties(city)
                """
            )

            conn.execute(
                """
                CREATE INDEX IF NOT EXISTS
                idx_properties_area
                ON properties(area)
                """
            )

            conn.execute(
                """
                CREATE INDEX IF NOT EXISTS
                idx_properties_house_price
                ON properties(house_price)
                """
            )

            conn.commit()

            logger.info(
                "Database tables created successfully."
            )

        except sqlite3.Error as exc:

            logger.error(
                "Table creation failed: %s",
                exc
            )

            raise

    def insert_property(
        self,
        property: Property
    ) -> Optional[Property]:
        """Insert a property record."""

        conn = self.connect()

        try:

            timestamp = self._timestamp()

            data = property.to_dict()

            data["created_at"] = (
                property.created_at
                or timestamp
            )

            data["updated_at"] = (
                property.updated_at
                or timestamp
            )

            cursor = conn.execute(
                """
                INSERT INTO properties (

                    house_id,
                    source,
                    listing_url,
                    collection_date,

                    city,
                    area,
                    area_sqft,

                    bedrooms,
                    bathrooms,
                    floors,

                    garage,
                    age,

                    furnished,
                    solar_system,
                    electricity_backup,

                    road_width,
                    distance_city,

                    nearby_school,
                    nearby_hospital,
                    nearby_market,

                    property_type,

                    house_price,

                    latitude,
                    longitude,

                    description,

                    created_at,
                    updated_at

                )

                VALUES (
                    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?, ?, ?
                )
                """,

                (
                    data["house_id"],
                    data["source"],
                    data["listing_url"],
                    data["collection_date"],

                    data["city"],
                    data["area"],
                    data["area_sqft"],

                    data["bedrooms"],
                    data["bathrooms"],
                    data["floors"],

                    data["garage"],
                    data["age"],

                    data["furnished"],
                    data["solar_system"],
                    data["electricity_backup"],

                    data["road_width"],
                    data["distance_city"],

                    data["nearby_school"],
                    data["nearby_hospital"],
                    data["nearby_market"],

                    data["property_type"],

                    data["house_price"],

                    data["latitude"],
                    data["longitude"],

                    data["description"],

                    data["created_at"],
                    data["updated_at"],
                )
            )

            conn.commit()

            data["id"] = cursor.lastrowid

            logger.info(
                "Inserted property id=%s",
                cursor.lastrowid
            )

            return Property.from_dict(data)

        except sqlite3.IntegrityError as exc:

            conn.rollback()

            logger.warning(
                "Duplicate property: %s",
                exc
            )

            return None

        except sqlite3.Error as exc:

            conn.rollback()

            logger.error(
                "Insert failed: %s",
                exc
            )

            return None

    def update_property(
        self,
        property: Property
    ) -> Optional[Property]:
        """Update existing property."""

        if property.id is None:

            logger.warning(
                "Property id required for update."
            )

            return None

        conn = self.connect()

        try:

            data = property.to_dict()

            data["updated_at"] = self._timestamp()

            conn.execute(
                """
                UPDATE properties SET

                    house_id=?,
                    source=?,
                    listing_url=?,
                    collection_date=?,

                    city=?,
                    area=?,
                    area_sqft=?,

                    bedrooms=?,
                    bathrooms=?,
                    floors=?,

                    garage=?,
                    age=?,

                    furnished=?,
                    solar_system=?,
                    electricity_backup=?,

                    road_width=?,
                    distance_city=?,

                    nearby_school=?,
                    nearby_hospital=?,
                    nearby_market=?,

                    property_type=?,

                    house_price=?,

                    latitude=?,
                    longitude=?,

                    description=?,

                    updated_at=?

                WHERE id=?

                """,

                (
                    data["house_id"],
                    data["source"],
                    data["listing_url"],
                    data["collection_date"],

                    data["city"],
                    data["area"],
                    data["area_sqft"],

                    data["bedrooms"],
                    data["bathrooms"],
                    data["floors"],

                    data["garage"],
                    data["age"],

                    data["furnished"],
                    data["solar_system"],
                    data["electricity_backup"],

                    data["road_width"],
                    data["distance_city"],

                    data["nearby_school"],
                    data["nearby_hospital"],
                    data["nearby_market"],

                    data["property_type"],

                    data["house_price"],

                    data["latitude"],
                    data["longitude"],

                    data["description"],

                    data["updated_at"],

                    property.id
                )
            )

            conn.commit()

            logger.info(
                "Updated property id=%s",
                property.id
            )

            return self.get_property_by_id(
                property.id
            )

        except sqlite3.Error as exc:

            conn.rollback()

            logger.error(
                "Update failed: %s",
                exc
            )

            return None

    def delete_property(
        self,
        property_id: int
    ) -> bool:
        """Delete property by id."""

        conn = self.connect()

        try:

            cursor = conn.execute(
                """
                DELETE FROM properties
                WHERE id=?
                """,
                (property_id,)
            )

            conn.commit()

            return cursor.rowcount > 0

        except sqlite3.Error as exc:

            conn.rollback()

            logger.error(
                "Delete failed: %s",
                exc
            )

            return False

    def get_property_by_id(
        self,
        property_id: int
    ) -> Optional[Property]:
        """Get property by id."""

        conn = self.connect()

        row = conn.execute(
            """
            SELECT *
            FROM properties
            WHERE id=?
            """,
            (property_id,)
        ).fetchone()

        if row:
            return self._row_to_property(row)

        return None

    def get_all_properties(self) -> list[Property]:
        """Return all properties."""

        conn = self.connect()

        rows = conn.execute(
            """
            SELECT *
            FROM properties
            ORDER BY id
            """
        ).fetchall()

        return [
            self._row_to_property(row)
            for row in rows
        ]

    def search_by_city(
        self,
        city: str
    ) -> list[Property]:
        """Search properties by city."""

        return self._search(
            "city",
            city
        )

    def search_by_area(
        self,
        area: str
    ) -> list[Property]:
        """Search properties by area."""

        return self._search(
            "area",
            area
        )

    def search_by_property_type(
        self,
        property_type: str
    ) -> list[Property]:
        """Search properties by type."""

        return self._search(
            "property_type",
            property_type
        )

    def search_by_price_range(
        self,
        min_price: float,
        max_price: float
    ) -> list[Property]:
        """Search by price range."""

        conn = self.connect()

        rows = conn.execute(
            """
            SELECT *
            FROM properties
            WHERE house_price BETWEEN ?
            AND ?
            ORDER BY house_price
            """,
            (
                min_price,
                max_price
            )
        ).fetchall()

        return [
            self._row_to_property(row)
            for row in rows
        ]

    def count_properties(self) -> int:
        """Return total property count."""

        conn = self.connect()

        row = conn.execute(
            """
            SELECT COUNT(*) AS total
            FROM properties
            """
        ).fetchone()

        return int(row["total"])

    def _search(
        self,
        column: str,
        value: str
    ) -> list[Property]:
        """Generic search helper."""

        conn = self.connect()

        rows = conn.execute(
            f"""
            SELECT *
            FROM properties
            WHERE {column}=?
            """,
            (value,)
        ).fetchall()

        return [
            self._row_to_property(row)
            for row in rows
        ]

    @staticmethod
    def _row_to_property(
        row: sqlite3.Row
    ) -> Property:
        """Convert database row to Property."""

        return Property.from_dict(
            dict(row)
        )

    @staticmethod
    def _timestamp() -> str:
        """Return current timestamp."""

        from datetime import datetime

        return datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )


if __name__ == "__main__":

    database_manager = DatabaseManager()

    database_manager.create_tables()

    print("==============================================")
    print("Database Module Loaded Successfully")
    print("==============================================")
    print("Database Path:")
    print(database_manager.database_path)
    print("Total Records:")
    print(database_manager.count_properties())
    print("==============================================")

    database_manager.close()