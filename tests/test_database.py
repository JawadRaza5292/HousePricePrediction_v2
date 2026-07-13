from __future__ import annotations

from pathlib import Path

import pytest

from collector.database import DatabaseManager
from collector.models import Property


@pytest.fixture()
def temp_db_path(tmp_path: Path) -> Path:
    return tmp_path / "test_properties.db"


@pytest.fixture()
def database_manager(temp_db_path: Path) -> DatabaseManager:
    manager = DatabaseManager(database_path=temp_db_path)
    manager.create_tables()
    yield manager
    manager.close()


def test_database_connection(database_manager: DatabaseManager) -> None:
    connection = database_manager.connect()
    assert connection is not None


def test_create_tables(database_manager: DatabaseManager) -> None:
    database_manager.create_tables()
    row = database_manager.connect().execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='properties'"
    ).fetchone()
    assert row is not None


def test_insert_property(database_manager: DatabaseManager) -> None:
    property_obj = Property(
        house_id="DB001",
        city="Karachi",
        area="Model Town",
        property_type="House",
        house_price=5000000,
        area_sqft=2400,
    )

    inserted = database_manager.insert_property(property_obj)

    assert inserted is not None
    assert inserted.id is not None
    assert inserted.house_id == "DB001"


def test_get_property(database_manager: DatabaseManager) -> None:
    property_obj = Property(
        house_id="DB002",
        city="Lahore",
        area="Gulberg",
        property_type="Flat",
        house_price=4500000,
        area_sqft=1800,
    )

    inserted = database_manager.insert_property(property_obj)
    assert inserted is not None

    fetched = database_manager.get_property_by_id(inserted.id)
    assert fetched is not None
    assert fetched.house_id == "DB002"
