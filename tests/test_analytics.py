import shutil
import sqlite3

import pytest

from app import app
import app as app_module
from analytics.connection import analytics_connection
from collector.config import CONFIG


def test_vercel_snapshot(monkeypatch, tmp_path):
    monkeypatch.setenv("VERCEL", "1")
    # Copy only the tracked DB (no WAL/SHM); assert no sidecar is produced.
    target = tmp_path / "properties.db"
    shutil.copyfile(CONFIG.database_path, target)
    target.chmod(0o444)
    with analytics_connection(target) as conn:
        assert conn.execute("SELECT COUNT(*) FROM properties").fetchone()[0] == 1200
        with pytest.raises(sqlite3.OperationalError):
            conn.execute("DELETE FROM properties")
    assert sorted(p.name for p in tmp_path.iterdir()) == ["properties.db"]


def test_analytics_route_vercel(monkeypatch):
    monkeypatch.setenv("VERCEL", "1")
    resp = app.test_client().get("/analytics")
    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    assert "1200" in body and "96.14%" in body and "Karachi" in body
    for chart in ("cityPriceChart", "propTypeChart", "priceRangeChart", "cityCountChart"):
        assert f'id="{chart}"' in body
    assert "simulated Sindh property records" in body


def test_analytics_missing_metrics(monkeypatch, tmp_path):
    monkeypatch.setenv("VERCEL", "1")
    monkeypatch.setattr(app_module, "METRICS_PATH", tmp_path / "missing.json")
    resp = app.test_client().get("/analytics")
    assert resp.status_code == 200
    assert b"N/A" in resp.data


def test_missing_snapshot_returns_friendly_503(monkeypatch, tmp_path):
    original = CONFIG.database_path
    object.__setattr__(CONFIG, "database_path", tmp_path / "missing.db")
    try:
        resp = app.test_client().get("/analytics")
        assert resp.status_code == 503
        assert b"Analytics temporarily unavailable" in resp.data
        assert not CONFIG.database_path.exists()
    finally:
        object.__setattr__(CONFIG, "database_path", original)


def test_home_and_prediction():
    client = app.test_client()
    assert client.get("/").status_code == 200
    response = client.post("/predict", json={
        "city": "Nawabshah", "area_sqft": 1200, "bedrooms": 3,
        "bathrooms": 2, "floors": 1, "garage": "yes", "age": 5,
        "furnished": "no", "solar_system": "yes", "electricity_backup": "no",
        "road_width": 30, "distance_city": 3, "nearby_school": 1,
        "nearby_hospital": 1, "nearby_market": 1, "property_type": "House",
    })
    assert response.status_code == 200
    assert response.json["predicted_price"] > 0
