import pytest
import os
import sys
from pathlib import Path
from unittest import mock

# Ensure repo root on path
repo_root = Path(__file__).resolve().parents[2]
sys.path.append(str(repo_root))

from scripts import parcel_matching

def mock_psycopg_connect(*args, **kwargs):
    # Simple mock connection that returns rows based on query parameters
    mock_conn = mock.MagicMock()
    mock_cur = mock.MagicMock()
    mock_conn.__enter__.return_value = mock_conn
    mock_conn.cursor.return_value.__enter__.return_value = mock_cur
    # Mock for find_parcel
    def execute(sql, params):
        # Store SQL and params for assertions
        mock_cur._last_sql = sql
        mock_cur._last_params = params
        if "AND parcel_num = %s" in sql:
            # Return a matching row if the parcel_num is "P123"
            if params[3] == "P123":
                mock_cur.fetchone.return_value = {
                    "parcel_id": 1,
                    "parcel_num": "P123",
                    "district": params[0],
                    "mandal": params[1],
                    "village": params[2],
                    "geom_wkt": "POLYGON((0 0,1 0,1 1,0 1,0 0))",
                }
            else:
                mock_cur.fetchone.return_value = None
        elif "WHERE district = %s" in sql:
            assert len(params) == 1
            # Return a list of parcels for the requested district
            mock_cur.fetchall.return_value = [
                {"parcel_id": 1, "parcel_num": "P123", "district": params[0]},
                {"parcel_id": 2, "parcel_num": "P124", "district": params[0]},
            ]
    mock_cur.execute.side_effect = execute
    mock_conn._mock_cur = mock_cur
    return mock_conn

def test_find_existing_parcel(monkeypatch):
    monkeypatch.setenv("PG_DSN", "postgresql://user:pass@localhost/db")
    monkeypatch.setattr(parcel_matching.psycopg2, "connect", mock_psycopg_connect)
    result = parcel_matching.find_parcel("D", "M", "V", "P123")
    assert result is not None
    assert result["parcel_num"] == "P123"
    assert result["district"] == "D"

def test_find_missing_parcel(monkeypatch):
    monkeypatch.setenv("PG_DSN", "postgresql://user:pass@localhost/db")
    monkeypatch.setattr(parcel_matching.psycopg2, "connect", mock_psycopg_connect)
    result = parcel_matching.find_parcel("D", "M", "V", "NONEXISTENT")
    assert result is None

def test_list_parcels_by_district(monkeypatch):
    monkeypatch.setenv("PG_DSN", "postgresql://user:pass@localhost/db")
    captured = []

    def tracking_connect(*args, **kwargs):
        conn = mock_psycopg_connect(*args, **kwargs)
        captured.append(conn._mock_cur)
        return conn

    monkeypatch.setattr(parcel_matching.psycopg2, "connect", tracking_connect)
    parcels = parcel_matching.list_parcels_by_district("D")
    assert isinstance(parcels, tuple)
    assert len(parcels) == 2
    assert parcels[0]["parcel_num"] == "P123"
    assert parcels[0]["district"] == "D"
    assert "WHERE district = %s" in captured[0]._last_sql
    assert captured[0]._last_params == ("D",)


def test_list_parcels_by_district_second_district(monkeypatch):
    monkeypatch.setenv("PG_DSN", "postgresql://user:pass@localhost/db")
    captured = []

    def tracking_connect(*args, **kwargs):
        conn = mock_psycopg_connect(*args, **kwargs)
        captured.append(conn._mock_cur)
        return conn

    monkeypatch.setattr(parcel_matching.psycopg2, "connect", tracking_connect)
    parcels = parcel_matching.list_parcels_by_district("Warangal")
    assert len(parcels) == 2
    assert all(p["district"] == "Warangal" for p in parcels)
    assert captured[0]._last_params == ("Warangal",)
