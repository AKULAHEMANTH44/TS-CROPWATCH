"""Unit tests for parcel validation, geometry checks, and area calculation."""
from app import (
    CropRequest,
    calculate_polygon_area_sqm,
    local_features,
    matching_local_parcels,
    normalize_survey_number,
    validate_feature,
)
from scripts.import_cadastral_data import validate_parcel_feature


def polygon_feature():
    return {
        "type": "Feature",
        "properties": {
            "district_name": "Ranga Reddy",
            "mandal_name": "Ibrahimpatnam",
            "village_name": "Ibrahimpatnam",
            "survey_number": "123/2A"
        },
        "geometry": {
            "type": "Polygon",
            "coordinates": [[[78.64, 17.18], [78.65, 17.18], [78.65, 17.19], [78.64, 17.19]]]
        }
    }


def test_validation_rejects_open_polygon():
    assert not validate_feature(polygon_feature())


def test_validation_accepts_closed_polygon():
    f = polygon_feature()
    f["geometry"]["coordinates"][0].append([78.64, 17.18])
    assert validate_feature(f)


def test_validation_rejects_non_polygon():
    f = {
        "type": "Feature",
        "properties": {"district_name": "D", "mandal_name": "M", "village_name": "V", "survey_number": "1"},
        "geometry": {"type": "Point", "coordinates": [78.64, 17.18]}
    }
    assert not validate_feature(f)


def test_validation_rejects_out_of_bounds_coords():
    f = polygon_feature()
    f["geometry"]["coordinates"][0] = [[200, 100], [201, 100], [201, 101], [200, 100]]
    assert not validate_feature(f)


def test_normalize_survey_number_formats():
    assert normalize_survey_number(" 123 / 2a ") == "123/2A"
    assert normalize_survey_number("45 / a") == "45/A"
    assert normalize_survey_number("105") == "105"
    assert normalize_survey_number("84 / 2B") == "84/2B"


def test_calculate_polygon_area_sqm():
    # Roughly a 1km x 1km square at lat ~17 deg
    coords = [
        [78.640, 17.180],
        [78.649, 17.180],
        [78.649, 17.189],
        [78.640, 17.189],
        [78.640, 17.180]
    ]
    area = calculate_polygon_area_sqm(coords)
    assert area > 500_000  # Positive reasonable area in m^2
    assert area < 2_000_000


def test_local_match_case_insensitivity(monkeypatch):
    f = polygon_feature()
    f["geometry"]["coordinates"][0].append([78.64, 17.18])
    local_features.cache_clear()
    monkeypatch.setattr("app.local_features", lambda: (f,))

    req = CropRequest(
        district_name="ranga REDDY",
        mandal_name="ibrahimpatnam",
        village_name="IBRAHIMPATNAM",
        survey_number="123/2a"
    )
    matches = matching_local_parcels(req)
    assert len(matches) == 1
    assert matches[0]["properties"]["survey_number"] == "123/2A"


def test_importer_validator():
    f = polygon_feature()
    is_valid, reason = validate_parcel_feature(f)
    assert not is_valid
    assert "not closed" in reason.lower()

    f["geometry"]["coordinates"][0].append([78.64, 17.18])
    is_valid, reason = validate_parcel_feature(f)
    assert is_valid
    assert reason == "Valid"
