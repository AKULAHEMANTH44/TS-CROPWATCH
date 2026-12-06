"""Automated test suite for TS-CropWatch:

Tests:
- All 33 official district reference records
- Mandal and village cascading hierarchy
- Searchable Survey Numbers with test fixtures
- Survey subdivision formats (123, 123/2, 123/2A, 45/A)
- Exact cadastral matching using isolated test fixture
- Truthful 404 message for missing parcels in production state
- Strict separation between official and test records
- Data coverage dashboard reflecting genuine onboarding status
- Observation recording and timeline retrieval
"""
from __future__ import annotations

import json
from pathlib import Path
import pytest
from fastapi import HTTPException
import app as module

ROOT = Path(__file__).resolve().parents[1]
FIXTURE_FILE = ROOT / "tests" / "fixtures" / "synthetic_test_parcels.geojson"


@pytest.fixture
def mock_cadastral_fixture(monkeypatch):
    """Isolate synthetic parcels strictly within the test harness."""
    fixture_data = json.loads(FIXTURE_FILE.read_text(encoding="utf-8"))
    features = tuple(fixture_data.get("features", []))
    module.local_features.cache_clear()
    monkeypatch.setattr(module, "local_features", lambda: features)
    return features


def test_all_33_districts_present():
    """Verify that all 33 official districts of Telangana are loaded."""
    data = module.get_districts()
    assert data["state"] == "Telangana"
    assert data["count"] == 33
    districts = [d["name"] for d in data["districts"]]
    
    expected_all_33 = [
        "Adilabad", "Bhadradri Kothagudem", "Hanumakonda", "Hyderabad",
        "Jagtial", "Jangaon", "Jayashankar Bhupalpally", "Jogulamba Gadwal",
        "Kamareddy", "Karimnagar", "Khammam", "Kumuram Bheem Asifabad",
        "Mahabubabad", "Mahabubnagar", "Mancherial", "Medak",
        "Medchal-Malkajgiri", "Mulugu", "Nagarkurnool", "Nalgonda",
        "Narayanpet", "Nirmal", "Nizamabad", "Peddapalli",
        "Rajanna Sircilla", "Ranga Reddy", "Sangareddy", "Siddipet",
        "Suryapet", "Vikarabad", "Wanaparthy", "Warangal", "Yadadri Bhuvanagiri"
    ]
    for d in expected_all_33:
        assert d in districts


def test_mandals_endpoint_and_hierarchy():
    """Verify mandal lookup for an official district."""
    data = module.get_mandals(district="Ranga Reddy")
    assert data["district"] == "Ranga Reddy"
    m_names = [m["name"] for m in data["mandals"]]
    assert "Ibrahimpatnam" in m_names
    assert "Chevella" in m_names
    assert "Shamshabad" in m_names

    with pytest.raises(HTTPException) as exc:
        module.get_mandals(district="NonExistentDistrict")
    assert exc.value.status_code == 404


def test_villages_endpoint():
    """Verify revenue village lookup for a recognized mandal."""
    data = module.get_villages(district="Ranga Reddy", mandal="Ibrahimpatnam")
    assert data["district"] == "Ranga Reddy"
    assert data["mandal"] == "Ibrahimpatnam"
    v_names = [v["name"] for v in data["villages"]]
    assert "Ibrahimpatnam" in v_names
    assert "Khanapur" in v_names


def test_survey_numbers_lookup_with_fixture(mock_cadastral_fixture):
    """Verify survey number search logic using isolated test fixture."""
    data = module.get_survey_numbers(district="Ranga Reddy", mandal="Ibrahimpatnam", village="Ibrahimpatnam")
    surveys = data["survey_numbers"]
    assert "123" in surveys
    assert "123/2" in surveys
    assert "123/2A" in surveys
    assert "45/A" in surveys


def test_exact_cadastral_matching_and_subdivisions(mock_cadastral_fixture, monkeypatch):
    """Test exact cadastral parcel retrieval with subdivision formats on test fixtures."""
    monkeypatch.setattr(module, "analyze_parcel", lambda g: {
        "available": True,
        "mean_ndvi": 0.5842,
        "score": module.score_from_ndvi(0.5842),
        "acquisition_date": "2026-10-15",
        "cloud_percentage": 2.5,
        "valid_pixel_percentage": 99.1,
        "satellite": "Sentinel-2 SR Harmonized",
        "category": module.score_category(module.score_from_ndvi(0.5842))
    })

    req = module.CropRequest(
        district_name="Ranga Reddy",
        mandal_name="Ibrahimpatnam",
        village_name="Ibrahimpatnam",
        survey_number="123/2A"
    )
    body = module.crop_data(req)
    assert body["parcel"]["properties"]["survey_number"] == "123/2A"
    assert body["parcel"]["properties"]["area_acres"] > 0
    assert body["analysis"]["available"] is True
    assert body["analysis"]["mean_ndvi"] == 0.5842
    assert body["analysis"]["score"] == 79.2


def test_missing_parcel_truthful_message_in_production():
    """Test truthful 404 message when parcel boundary is not officially loaded."""
    module.local_features.cache_clear()
    req = module.CropRequest(
        district_name="Adilabad",
        mandal_name="Utnoor",
        village_name="Utnoor",
        survey_number="101"
    )
    with pytest.raises(HTTPException) as exc:
        module.crop_data(req)
    assert exc.value.status_code == 404
    assert exc.value.detail == "Official cadastral boundary data is not currently available for this land parcel."


def test_data_coverage_dashboard_authenticity():
    """Verify that coverage dashboard accurately reflects genuine unimported status."""
    module.local_features.cache_clear()
    data = module.data_coverage()
    assert data["total_districts"] == 33
    assert data["total_mandals"] == 548
    assert data["total_villages"] == 2356
    # No false claims of verified parcels when official government files haven't been loaded
    assert data["verified_cadastral_parcels"] == 0
    assert data["districts_with_verified_parcels"] == 0
    assert data["districts_awaiting_records"] == 33
    assert "data_onboarding_notice" in data
    # Verify strict verification blocks and zero coverage claims
    assert "administrative_verification" in data
    assert "cadastral_verification" in data
    assert data["cadastral_verification"]["statewide_cadastral_coverage_claimed"] is False
    assert data["cadastral_verification"]["official_cadastral_parcels"] == 0


def test_locations_summary_endpoint():
    """Verify /api/locations provides full administrative counts without fake parcels."""
    module.local_features.cache_clear()
    data = module.locations()
    assert data["total_districts"] == 33
    assert data["total_mandals"] == 548
    assert data["total_villages"] == 2356
    assert len(data["districts"]) == 33
    assert data["verified_parcels"] == 0
    assert data["locations"] == []


def test_historical_timeline_and_ndvi_history(mock_cadastral_fixture, monkeypatch):
    """Test observation recording and timeline retrieval with mocked Earth Engine."""
    monkeypatch.setattr(module, "analyze_parcel", lambda g: {
        "available": True,
        "mean_ndvi": 0.6120,
        "score": module.score_from_ndvi(0.6120),
        "acquisition_date": "2026-10-25",
        "cloud_percentage": 1.0,
        "satellite": "Sentinel-2 SR Harmonized",
        "category": module.score_category(module.score_from_ndvi(0.6120))
    })

    req = module.CropRequest(
        district_name="Siddipet",
        mandal_name="Siddipet (Rural)",
        village_name="Mittapalle",
        survey_number="84/1"
    )
    post_resp = module.crop_data(req)
    assert post_resp["analysis"]["available"] is True

    hist_data = module.ndvi_history(
        district="Siddipet",
        mandal="Siddipet (Rural)",
        village="Mittapalle",
        survey_number="84/1"
    )
    assert len(hist_data["timeline"]) >= 1
    assert hist_data["timeline"][0]["date"] == "2026-10-25"
