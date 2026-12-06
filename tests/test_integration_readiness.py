# tests/test_integration_readiness.py
"""Integration‑readiness tests for TS‑CropWatch.

These tests verify that the system reports clear statuses when required
configuration or external services are missing. They use only mocks – no real
PostGIS or Earth Engine connections are performed.
"""

import builtins
import importlib
import os
from unittest import mock

# Import the function we just added.
from scripts import config


def test_check_env_all_missing():
    """All required vars are absent – the function should list them."""
    with mock.patch.dict(os.environ, {}, clear=True):
        result = config.check_env()
        assert result["status"] == "missing"
        # Expect both DB and EE vars listed.
        for var in [
            "DB_HOST",
            "DB_PORT",
            "DB_NAME",
            "DB_USER",
            "DB_PASSWORD",
            "EE_PROJECT",
            "EE_SERVICE_ACCOUNT",
            "EE_PRIVATE_KEY_FILE",
        ]:
            assert var in result["missing"]


def test_check_env_db_dsn_present_ee_missing():
    """DSN supplied but EE vars missing – only EE vars should be reported."""
    env = {
        "DATABASE_URL": "postgresql://postgres:pw@localhost:5432/ts_cropwatch",
    }
    with mock.patch.dict(os.environ, env, clear=True):
        result = config.check_env()
        assert result["status"] == "missing"
        # DB vars are not required when DATABASE_URL is set.
        for var in ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]:
            assert var not in result["missing"]
        # EE vars must still be missing.
        for var in ["EE_PROJECT", "EE_SERVICE_ACCOUNT", "EE_PRIVATE_KEY_FILE"]:
            assert var in result["missing"]


def test_check_env_all_present():
    """All required vars present – status should be ready."""
    env = {
        "DATABASE_URL": "postgresql://postgres:pw@localhost:5432/ts_cropwatch",
        "EE_PROJECT": "proj",
        "EE_SERVICE_ACCOUNT": "svc@proj.iam.gserviceaccount.com",
        "EE_PRIVATE_KEY_FILE": "path/to/key.json",
    }
    with mock.patch.dict(os.environ, env, clear=True):
        result = config.check_env()
        assert result["status"] == "ready"
        assert result["missing"] == []

# --------------------------------------------------------------------------
# Sentinel processing – empty collection handling
# --------------------------------------------------------------------------

@mock.patch("scripts.sentinel_processing.ee")
def test_historical_ndvi_empty_collection(mock_ee):
    """When the Earth Engine collection is empty, the processor returns [] ."""
    # Mock the EE ImageCollection chain to produce an empty list on aggregate.
    mock_collection = mock.MagicMock()
    mock_collection.filterDate.return_value = mock_collection
    mock_collection.filterBounds.return_value = mock_collection
    mock_collection.map.return_value = mock_collection
    mock_collection.select.return_value = mock_collection
    mock_collection.aggregate_array.return_value = []
    mock_ee.ImageCollection.return_value = mock_collection

    # Import the function under test.
    from scripts.sentinel_processing import get_historical_ndvi

    # Call with dummy args – they are not used because of the mock.
    result = get_historical_ndvi(parcel_geojson={}, start_date="2023-06-01", end_date="2023-06-30")
    assert result == []

# --------------------------------------------------------------------------
# Parcel matching – DB returns no rows.
# --------------------------------------------------------------------------

@mock.patch("scripts.parcel_matching.psycopg.connect")
def test_list_parcels_by_district_no_rows(mock_connect, monkeypatch):
    """When the DB query returns no parcels, the function yields an empty tuple."""
    monkeypatch.setenv("PG_DSN", "postgresql://user:pass@localhost/db")
    cursor = mock.MagicMock()
    cursor.fetchall.return_value = []
    cursor.__enter__.return_value = cursor
    mock_connect.return_value.__enter__.return_value.cursor.return_value = cursor

    from scripts.parcel_matching import list_parcels_by_district

    result = list_parcels_by_district("NonexistentDistrict")
    assert result == ()

