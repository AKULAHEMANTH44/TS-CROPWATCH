import pytest
import sys
import os
import json
from pathlib import Path
from unittest import mock

# Ensure the repository root is on sys.path for imports
repo_root = Path(__file__).resolve().parents[2]
sys.path.append(str(repo_root))

from scripts import import_cadastral

# Helper to create a minimal valid feature
def make_feature(id_suffix="1", attrs=None, geometry=None):
    if attrs is None:
        attrs = {
            "Parcel_num": "P123",
            "New_District": "DistrictX",
            "New_Mandal": "MandalY",
            "New_Villagename": "VillageZ",
        }
    if geometry is None:
        geometry = {
            "type": "Polygon",
            "coordinates": [[[79,17],[79.1,17],[79.1,17.1],[79,17.1],[79,17]]],
        }
    return {
        "type": "Feature",
        "id": f"feat{id_suffix}",
        "properties": attrs,
        "geometry": geometry,
    }

@pytest.fixture
def valid_geojson(tmp_path):
    features = [make_feature()]
    data = {"type": "FeatureCollection", "features": features}
    file_path = tmp_path / "valid.geojson"
    file_path.write_text(json.dumps(data))
    return file_path

@pytest.fixture
def duplicate_geojson(tmp_path):
    # Two features with same composite key
    f1 = make_feature("1")
    f2 = make_feature("2", attrs=f1["properties"].copy())
    data = {"type": "FeatureCollection", "features": [f1, f2]}
    file_path = tmp_path / "dup.geojson"
    file_path.write_text(json.dumps(data))
    return file_path

@pytest.fixture
def missing_attrs_geojson(tmp_path):
    f = make_feature(attrs={"Parcel_num": "P123"})  # missing other mandatory attrs
    data = {"type": "FeatureCollection", "features": [f]}
    file_path = tmp_path / "missing.geojson"
    file_path.write_text(json.dumps(data))
    return file_path

@pytest.fixture
def invalid_geom_geojson(tmp_path):
    f = make_feature(geometry={"type": "Polygon", "coordinates": []})  # invalid empty geometry
    data = {"type": "FeatureCollection", "features": [f]}
    file_path = tmp_path / "invalid_geom.geojson"
    file_path.write_text(json.dumps(data))
    return file_path

def mock_psycopg_connect(*args, **kwargs):
    mock_conn = mock.MagicMock()
    mock_cur = mock.MagicMock()
    mock_conn.__enter__.return_value = mock_conn
    mock_conn.cursor.return_value.__enter__.return_value = mock_cur
    return mock_conn

def test_valid_import_dry_run(valid_geojson, monkeypatch):
    # Patch environment and DB connection
    monkeypatch.setenv("PG_DSN", "postgresql://user:pass@localhost/db")
    monkeypatch.setattr(import_cadastral, "extract_crs", lambda _: "EPSG:4326")
    monkeypatch.setattr(import_cadastral.psycopg2, "connect", mock_psycopg_connect)
    # Run main with dry‑run flag
    with mock.patch.object(sys, "argv", ["import_cadastral.py", "--input", str(valid_geojson), "--dry-run"]):
        with pytest.raises(SystemExit) as exc:
            import_cadastral.main()
        assert exc.value.code is None or exc.value.code == 0

def test_valid_import_authorized(valid_geojson, monkeypatch):
    monkeypatch.setenv("PG_DSN", "postgresql://user:pass@localhost/db")
    monkeypatch.setattr(import_cadastral, "extract_crs", lambda _: "EPSG:4326")
    mock_conn = mock_psycopg_connect()
    monkeypatch.setattr(import_cadastral.psycopg2, "connect", lambda *a, **k: mock_conn)
    with mock.patch.object(sys, "argv", ["import_cadastral.py", "--input", str(valid_geojson), "--authorize"]):
        # Should complete without SystemExit (printing success)
        import_cadastral.main()
    # Verify that an INSERT was attempted
    assert mock_conn.cursor().execute.called

def test_missing_mandatory_attrs(missing_attrs_geojson, monkeypatch):
    monkeypatch.setenv("PG_DSN", "postgresql://user:pass@localhost/db")
    monkeypatch.setattr(import_cadastral, "extract_crs", lambda _: "EPSG:4326")
    with mock.patch.object(sys, "argv", ["import_cadastral.py", "--input", str(missing_attrs_geojson), "--dry-run"]):
        with pytest.raises(SystemExit) as exc:
            import_cadastral.main()
        assert "missing attributes" in str(exc.value).lower()

def test_duplicate_keys(duplicate_geojson, monkeypatch):
    monkeypatch.setenv("PG_DSN", "postgresql://user:pass@localhost/db")
    monkeypatch.setattr(import_cadastral, "extract_crs", lambda _: "EPSG:4326")
    mock_conn = mock_psycopg_connect()
    monkeypatch.setattr(import_cadastral.psycopg2, "connect", lambda *a, **k: mock_conn)
    with mock.patch.object(sys, "argv", ["import_cadastral.py", "--input", str(duplicate_geojson), "--authorize"]):
        import_cadastral.main()
    # Ensure that duplicate key was reported (printed) – we check that only one INSERT occurred
    # The mock cursor execute will be called for each non‑duplicate feature; duplicate should be skipped
    assert mock_conn.cursor().execute.call_count == 1

def test_crs_failure(valid_geojson, monkeypatch):
    monkeypatch.setenv("PG_DSN", "postgresql://user:pass@localhost/db")
    monkeypatch.setattr(import_cadastral, "extract_crs", lambda _: "EPSG:3857")
    with mock.patch.object(sys, "argv", ["import_cadastral.py", "--input", str(valid_geojson), "--dry-run"]):
        with pytest.raises(SystemExit) as exc:
            import_cadastral.main()
        assert "unsupported crs" in str(exc.value).lower()
