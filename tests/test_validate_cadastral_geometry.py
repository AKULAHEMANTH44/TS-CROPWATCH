import json
import pytest
from pathlib import Path

# Import the validation module
from scripts import validate_cadastral_geometry as vcg

# Helper to build a minimal GeoJSON feature
def make_feature(obj_id, geometry, properties=None):
    if properties is None:
        properties = {}
    properties.setdefault("OBJECTID_12", obj_id)
    return {"type": "Feature", "properties": properties, "geometry": geometry}

# Fixture for a simple valid polygon (square) in EPSG:4326 bounds
@pytest.fixture
def valid_polygon_feature():
    geom = {
        "type": "Polygon",
        "coordinates": [
            [
                [78.0, 16.0],
                [78.0, 16.1],
                [78.1, 16.1],
                [78.1, 16.0],
                [78.0, 16.0]
            ]
        ]
    }
    props = {
        "OBJECTID_12": 1,
        "Parcel_num": "123",
        "New_District": "Ranga Reddy",
        "New_Mandal": "Ibrahimpatnam",
        "New_Villagename": "SampleVillage"
    }
    return make_feature(1, geom, props)

# 1. Test that a valid polygon produces no issues

def test_valid_polygon(valid_polygon_feature):
    crs_id, crs_issues = vcg.extract_crs(Path("dummy.geojson"))  # dummy will return EPSG:4326 with implicit note
    valid, issues = vcg.validate_features([valid_polygon_feature], crs_id)
    assert len(valid) == 1
    assert not issues

# 2. Test detection of missing geometry
def test_missing_geometry():
    feat = make_feature(2, None, {
        "OBJECTID_12": 2,
        "Parcel_num": "124",
        "New_District": "Ranga Reddy",
        "New_Mandal": "Chevella",
        "New_Villagename": "VillageX"
    })
    crs_id, _ = vcg.extract_crs(Path("dummy.geojson"))
    _, issues = vcg.validate_features([feat], crs_id)
    assert any("Missing geometry" in i["issues"] for i in issues)

# 3. Test detection of unclosed ring
def test_unclosed_ring():
    geom = {
        "type": "Polygon",
        "coordinates": [[[78.0, 16.0], [78.0, 16.1], [78.1, 16.1], [78.1, 16.0]]]  # missing closing point
    }
    feat = make_feature(3, geom, {
        "OBJECTID_12": 3,
        "Parcel_num": "125",
        "New_District": "Ranga Reddy",
        "New_Mandal": "Shamshabad",
        "New_Villagename": "VillageY"
    })
    crs_id, _ = vcg.extract_crs(Path("dummy.geojson"))
    _, issues = vcg.validate_features([feat], crs_id)
    assert any("Polygon outer ring not closed" in i["issues"] for i in issues)

# 4. Test detection of zero‑area geometry
def test_zero_area_polygon():
    geom = {
        "type": "Polygon",
        "coordinates": [[[78.0, 16.0], [78.0, 16.0], [78.0, 16.0], [78.0, 16.0], [78.0, 16.0]]]
    }
    feat = make_feature(4, geom, {
        "OBJECTID_12": 4,
        "Parcel_num": "126",
        "New_District": "Ranga Reddy",
        "New_Mandal": "Maheswaram",
        "New_Villagename": "VillageZ"
    })
    crs_id, _ = vcg.extract_crs(Path("dummy.geojson"))
    _, issues = vcg.validate_features([feat], crs_id)
    # basic checks will not flag zero area; shapely validation (if available) would.
    if vcg.SHAPELY_AVAILABLE:
        assert any("Zero area geometry" in i["issues"] for i in issues)
    else:
        pytest.skip("Shapely not installed – zero‑area check skipped")

# 5. Test duplicate composite key detection

def test_duplicate_composite_key():
    geom = {
        "type": "Polygon",
        "coordinates": [[[78.0, 16.0], [78.0, 16.1], [78.1, 16.1], [78.1, 16.0], [78.0, 16.0]]]
    }
    props = {
        "OBJECTID_12": 5,
        "Parcel_num": "127",
        "New_District": "Ranga Reddy",
        "New_Mandal": "Yacharam",
        "New_Villagename": "VillageDup"
    }
    feat1 = make_feature(5, geom, props)
    # Duplicate with different OBJECTID_12 but same composite key
    props2 = props.copy()
    props2["OBJECTID_12"] = 6
    feat2 = make_feature(6, geom, props2)
    crs_id, _ = vcg.extract_crs(Path("dummy.geojson"))
    _, issues = vcg.validate_features([feat1, feat2], crs_id)
    dup_msgs = [i for i in issues if "Duplicate composite key" in i["issues"][0]]
    assert dup_msgs, "Duplicate composite key should be reported"

# 6. Test overlapping polygons detection (requires Shapely)
def test_overlapping_polygons():
    # Two squares overlapping partially
    geom1 = {
        "type": "Polygon",
        "coordinates": [[[78.0, 16.0], [78.0, 16.2], [78.2, 16.2], [78.2, 16.0], [78.0, 16.0]]]
    }
    geom2 = {
        "type": "Polygon",
        "coordinates": [[[78.1, 16.1], [78.1, 16.3], [78.3, 16.3], [78.3, 16.1], [78.1, 16.1]]]
    }
    feat1 = make_feature(7, geom1, {
        "OBJECTID_12": 7,
        "Parcel_num": "128",
        "New_District": "Ranga Reddy",
        "New_Mandal": "Moinabad",
        "New_Villagename": "OverlapA"
    })
    feat2 = make_feature(8, geom2, {
        "OBJECTID_12": 8,
        "Parcel_num": "129",
        "New_District": "Ranga Reddy",
        "New_Mandal": "Moinabad",
        "New_Villagename": "OverlapB"
    })
    crs_id, _ = vcg.extract_crs(Path("dummy.geojson"))
    _, issues = vcg.validate_features([feat1, feat2], crs_id)
    if vcg.SHAPELY_AVAILABLE:
        msgs = [i for i in issues if any("Overlapping geometry" in iss for iss in i["issues"])]
        assert msgs, "Overlap should be reported when Shapely is available"
    else:
        pytest.skip("Shapely not installed – overlap detection skipped")

# 7. Test that touching polygons are NOT reported as overlapping
def test_touching_polygons_not_overlap():
    geom1 = {
        "type": "Polygon",
        "coordinates": [[[78.0, 16.0], [78.0, 16.1], [78.1, 16.1], [78.1, 16.0], [78.0, 16.0]]]
    }
    geom2 = {
        "type": "Polygon",
        "coordinates": [[[78.1, 16.0], [78.1, 16.1], [78.2, 16.1], [78.2, 16.0], [78.1, 16.0]]]
    }
    feat1 = make_feature(9, geom1, {
        "OBJECTID_12": 9,
        "Parcel_num": "130",
        "New_District": "Ranga Reddy",
        "New_Mandal": "Chevella",
        "New_Villagename": "TouchA"
    })
    feat2 = make_feature(10, geom2, {
        "OBJECTID_12": 10,
        "Parcel_num": "131",
        "New_District": "Ranga Reddy",
        "New_Mandal": "Chevella",
        "New_Villagename": "TouchB"
    })
    crs_id, _ = vcg.extract_crs(Path("dummy.geojson"))
    _, issues = vcg.validate_features([feat1, feat2], crs_id)
    if vcg.SHAPELY_AVAILABLE:
        overlap_reports = [i for i in issues if any("Overlapping geometry" in iss for iss in i["issues"])]
        assert not overlap_reports, "Touching polygons should not be flagged as overlapping"
    else:
        pytest.skip("Shapely not installed – overlap check skipped")

# 8. Test missing mandatory attribute detection
def test_missing_mandatory_attributes():
    geom = {
        "type": "Polygon",
        "coordinates": [[[78.0, 16.0], [78.0, 16.1], [78.1, 16.1], [78.1, 16.0], [78.0, 16.0]]]
    }
    # Omit Parcel_num and New_Mandal
    props = {
        "OBJECTID_12": 11,
        "New_District": "Ranga Reddy",
        "New_Villagename": "MissingAttrs"
    }
    feat = make_feature(11, geom, props)
    crs_id, _ = vcg.extract_crs(Path("dummy.geojson"))
    _, issues = vcg.validate_features([feat], crs_id)
    issue_texts = sum([i["issues"] for i in issues], [])
    assert any("Missing attribute: Parcel_num" in txt for txt in issue_texts)
    assert any("Missing attribute: New_Mandal" in txt for txt in issue_texts)

# 9. Test CRS extraction fallback when CRS member missing
def test_crs_extraction_implicit():
    # Create a temporary dummy GeoJSON file without a "crs" member
    dummy_path = Path("dummy_no_crs.geojson")
    dummy_path.write_text(json.dumps({"type": "FeatureCollection", "features": []}), encoding="utf-8")
    crs_id, crs_issues = vcg.extract_crs(dummy_path)
    assert crs_id == "EPSG:4326"
    assert any("assuming EPSG:4326" in msg for msg in crs_issues)
    dummy_path.unlink()
