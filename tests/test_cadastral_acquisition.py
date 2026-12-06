import pytest
from scripts.import_cadastral_data import validate_parcel_feature, normalize_survey_number

# 1. Simple collection sanity check – ensures this file is discovered by pytest.
def test_collection_sanity():
    assert True

# 2. Validate that the normalization function preserves formatting and removes spaces.
def test_normalize_survey_number():
    assert normalize_survey_number(' 123 / 2A ') == '123/2A'
    assert normalize_survey_number('45/A') == '45/A'
    assert normalize_survey_number('00123') == '00123'

# 3. Verify that a minimal valid GeoJSON Feature passes validation.
def test_validate_minimal_feature():
    feature = {
        "type": "Feature",
        "geometry": {
            "type": "Polygon",
            "coordinates": [
                [[78.0, 16.0], [78.1, 16.0], [78.1, 16.1], [78.0, 16.0]]
            ]
        },
        "properties": {
            "district_name": "Sample District",
            "mandal_name": "Sample Mandal",
            "village_name": "Sample Village",
            "survey_number": "123"
        }
    }
    valid, reason = validate_parcel_feature(feature)
    assert valid, f"Feature should be valid but got: {reason}"
