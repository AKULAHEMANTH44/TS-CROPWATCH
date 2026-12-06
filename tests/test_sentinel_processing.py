import pytest
import os
import sys
from pathlib import Path
from unittest import mock

# Add repository root to sys.path for imports
repo_root = Path(__file__).resolve().parents[2]
sys.path.append(str(repo_root))

from scripts import sentinel_processing

# Helper to create a minimal GeoJSON geometry
def dummy_geom():
    return {
        "type": "Polygon",
        "coordinates": [[[0,0],[1,0],[1,1],[0,1],[0,0]]],
    }

def mock_ee_module(empty: bool = False):
    ee = mock.MagicMock()
    # Geometry constructor
    ee.Geometry.return_value = mock.MagicMock()

    # Build a mock Sentinel-2 image that supports SCL masking, NDVI calculation,
    # reduceRegion, date formatting, and property attachment.
    mock_image = mock.MagicMock()
    mock_image.getInfo.return_value = {"dummy": True}
    mock_image.select.return_value = mock.MagicMock()
    mock_image.updateMask.return_value = mock_image

    mock_ndvi = mock.MagicMock()
    mock_ndvi._props = {}
    mock_image.normalizedDifference.return_value = mock_ndvi
    mock_ndvi.rename.return_value = mock_ndvi
    mock_ndvi.clip.return_value = mock_ndvi
    mock_ndvi.reduceRegion.return_value = {
        "NDVI_mean": 0.5,
        "NDVI_min": 0.2,
        "NDVI_max": 0.8,
    }
    mock_ndvi.date.return_value.format.return_value = "2023-06-15"

    def set_props(props):
        mock_ndvi._props.update(props)
        return mock_ndvi

    mock_ndvi.set.side_effect = set_props

    def make_collection(images):
        col = mock.MagicMock()
        col.filterDate.return_value = col
        col.filterBounds.return_value = col
        col.select.return_value = col
        col.first.return_value = images[0] if images else None
        col.map.side_effect = lambda fn: make_collection([fn(img) for img in images])

        def aggregate_array(keys):
            flat = []
            for img in images:
                props = getattr(img, "_props", {})
                for k in keys:
                    flat.append(props.get(k))
            agg_obj = mock.MagicMock()
            agg_obj.getInfo.return_value = flat
            return agg_obj

        col.aggregate_array.side_effect = aggregate_array
        return col

    ee.ImageCollection.return_value = make_collection([] if empty else [mock_image])
    return ee

def test_lazy_initialization_failure(monkeypatch):
    proc = sentinel_processing.SentinelProcessor()
    # No EE env vars set – should raise RuntimeError on initialize
    with pytest.raises(RuntimeError):
        proc.initialize()

def test_initialize_success(monkeypatch):
    proc = sentinel_processing.SentinelProcessor()
    # Mock environment variables
    monkeypatch.setenv("EE_PRIVATE_KEY_FILE", "dummy_path.json")
    monkeypatch.setenv("EE_PROJECT", "dummy_project")
    monkeypatch.setenv("EE_CLIENT_EMAIL", "service@dummy.iam.gserviceaccount.com")
    # Mock ee module import and ServiceAccountCredentials
    mock_ee = mock_ee_module()
    monkeypatch.setitem(sys.modules, "ee", mock_ee)
    # Mock ServiceAccountCredentials
    mock_creds = mock.MagicMock()
    monkeypatch.setattr(mock_ee, "ServiceAccountCredentials", mock.Mock(return_value=mock_creds))
    # Run initialize – should succeed and set internal ee reference
    proc.initialize()
    assert proc.ee is mock_ee

def test_get_ndvi_image_success(monkeypatch):
    proc = sentinel_processing.SentinelProcessor()
    # Prepare env and mock ee as in initialize_success
    monkeypatch.setenv("EE_PRIVATE_KEY_FILE", "dummy_path.json")
    monkeypatch.setenv("EE_PROJECT", "dummy_project")
    monkeypatch.setenv("EE_CLIENT_EMAIL", "service@dummy.iam.gserviceaccount.com")
    mock_ee = mock_ee_module()
    monkeypatch.setitem(sys.modules, "ee", mock_ee)
    monkeypatch.setattr(mock_ee, "ServiceAccountCredentials", mock.Mock())
    proc.initialize()
    # Call get_ndvi_image – should return the mocked NDVI image
    result = proc.get_ndvi_image("2023-06-15", dummy_geom())
    assert result is not None
    # Ensure clipping was called
    result.clip.assert_called()

def test_get_ndvi_image_no_image(monkeypatch):
    proc = sentinel_processing.SentinelProcessor()
    monkeypatch.setenv("EE_PRIVATE_KEY_FILE", "dummy_path.json")
    monkeypatch.setenv("EE_PROJECT", "dummy_project")
    monkeypatch.setenv("EE_CLIENT_EMAIL", "service@dummy.iam.gserviceaccount.com")
    mock_ee = mock_ee_module()
    # Simulate no image for the date
    mock_ee.ImageCollection.return_value.first.return_value = None
    monkeypatch.setitem(sys.modules, "ee", mock_ee)
    monkeypatch.setattr(mock_ee, "ServiceAccountCredentials", mock.Mock())
    proc.initialize()
    result = proc.get_ndvi_image("2023-01-01", dummy_geom())
    assert result is None

def test_historical_ndvi(monkeypatch):
    proc = sentinel_processing.SentinelProcessor()
    monkeypatch.setenv("EE_PRIVATE_KEY_FILE", "dummy_path.json")
    monkeypatch.setenv("EE_PROJECT", "dummy_project")
    monkeypatch.setenv("EE_CLIENT_EMAIL", "service@dummy.iam.gserviceaccount.com")
    mock_ee = mock_ee_module()
    monkeypatch.setitem(sys.modules, "ee", mock_ee)
    monkeypatch.setattr(mock_ee, "ServiceAccountCredentials", mock.Mock())
    proc.initialize()
    series = proc.get_historical_ndvi(dummy_geom(), "2023-01-01", "2023-12-31")
    assert isinstance(series, list)
    assert series[0]["date"] == "2023-06-15"
    assert series[0]["mean"] == 0.5
    assert series[0]["min"] == 0.2
    assert series[0]["max"] == 0.8


def test_historical_ndvi_empty(monkeypatch):
    proc = sentinel_processing.SentinelProcessor()
    monkeypatch.setenv("EE_PRIVATE_KEY_FILE", "dummy_path.json")
    monkeypatch.setenv("EE_PROJECT", "dummy_project")
    monkeypatch.setenv("EE_CLIENT_EMAIL", "service@dummy.iam.gserviceaccount.com")
    mock_ee = mock_ee_module(empty=True)
    monkeypatch.setitem(sys.modules, "ee", mock_ee)
    monkeypatch.setattr(mock_ee, "ServiceAccountCredentials", mock.Mock())
    proc.initialize()
    series = proc.get_historical_ndvi(dummy_geom(), "2023-01-01", "2023-12-31")
    assert series == []
