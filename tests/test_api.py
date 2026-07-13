from __future__ import annotations

from fastapi.testclient import TestClient

from collector.api import app


client = TestClient(app)


def test_root_endpoint() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_properties_endpoint() -> None:
    response = client.get("/properties")
    assert response.status_code == 200


def test_statistics_endpoint() -> None:
    response = client.get("/statistics")
    assert response.status_code == 200
