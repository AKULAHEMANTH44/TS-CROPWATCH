import json
import csv
import sys
from pathlib import Path
from typing import List, Dict, Any, Tuple

# Optional GIS libraries
try:
    from shapely.geometry import shape, Polygon, MultiPolygon
    from shapely.validation import explain_validity
    from shapely.strtree import STRtree
    SHAPELY_AVAILABLE = True
except ImportError:
    SHAPELY_AVAILABLE = False

try:
    from pyproj import CRS
    PYPROJ_AVAILABLE = True
except ImportError:
    PYPROJ_AVAILABLE = False

# Approximate bounding box for Telangana (lon, lat) in EPSG:4326
TELANGANA_BBOX = {
    "minx": 77.0,
    "maxx": 82.0,
    "miny": 15.5,
    "maxy": 19.5,
}


def load_geojson(path: Path) -> List[Dict[str, Any]]:
    """Load a GeoJSON FeatureCollection and return the list of features."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("features", [])


def extract_crs(geojson_path: Path) -> Tuple[str, List[str]]:
    """Extract CRS information from a GeoJSON file.
    Returns a tuple (crs_identifier, issues).
    If the file cannot be read (e.g., missing), assume EPSG:4326 with an implicit note.
    """
    issues = []
    try:
        raw = json.loads(geojson_path.read_text(encoding="utf-8"))
    except Exception as exc:
        # File missing or unreadable – assume EPSG:4326 per RFC 7946 and note the issue
        issues.append(f"Failed to read GeoJSON for CRS extraction: {exc}")
        issues.append("CRS not explicitly defined; assuming EPSG:4326 per RFC 7946")
        return ("EPSG:4326", issues)
    # RFC 7946: no crs member -> assume EPSG:4326, but we report it as implicit.
    if "crs" not in raw:
        issues.append("CRS not explicitly defined; assuming EPSG:4326 per RFC 7946")
        return ("EPSG:4326", issues)
    crs_obj = raw.get("crs")
    if not isinstance(crs_obj, dict) or "properties" not in crs_obj:
        issues.append("Malformed CRS object in GeoJSON")
        return ("UNKNOWN", issues)
    # Older ESRI style: {"type": "name", "properties": {"name": "EPSG:xxxx"}}
    name = crs_obj.get("properties", {}).get("name")
    if not name:
        issues.append("CRS name missing in GeoJSON crs properties")
        return ("UNKNOWN", issues)
    # Validate with pyproj if possible
    if PYPROJ_AVAILABLE:
        try:
            crs = CRS.from_user_input(name)
            return (crs.to_string(), issues)
        except Exception as exc:
            issues.append(f"Invalid CRS identifier '{name}': {exc}")
            return (name, issues)
    else:
        issues.append("pyproj not installed; CRS identifier cannot be validated")
        return (name, issues)
    """Extract CRS information from a GeoJSON file.
    Returns a tuple (crs_identifier, issues).
    Supports the legacy "crs" member and RFC 7946 default (EPSG:4326).
    If the file cannot be read (e.g., missing), assume EPSG:4326 with a note.
    """
    issues = []
    try:
        raw = json.loads(geojson_path.read_text(encoding="utf-8"))
    except Exception as exc:
        # File missing or unreadable – return UNKNOWN, no CRS assumption
        issues.append(f"Failed to read GeoJSON for CRS extraction: {exc}")
        return ("UNKNOWN", issues)

    # RFC 7946: no crs member -> assume EPSG:4326, but we report it as implicit.
    if "crs" not in raw:
        issues.append("CRS not explicitly defined; assuming EPSG:4326 per RFC 7946")
        return ("EPSG:4326", issues)

    crs_obj = raw.get("crs")
    if not isinstance(crs_obj, dict) or "properties" not in crs_obj:
        issues.append("Malformed CRS object in GeoJSON")
        return ("UNKNOWN", issues)

    # Older ESRI style: {"type": "name", "properties": {"name": "EPSG:xxxx"}}
    name = crs_obj.get("properties", {}).get("name")
    if not name:
        issues.append("CRS name missing in GeoJSON crs properties")
        return ("UNKNOWN", issues)

    # Validate with pyproj if possible
    if PYPROJ_AVAILABLE:
        try:
            crs = CRS.from_user_input(name)
            return (crs.to_string(), issues)
        except Exception as exc:
            issues.append(f"Invalid CRS identifier '{name}': {exc}")
            return (name, issues)
    else:
        issues.append("pyproj not installed; CRS identifier cannot be validated")
        return (name, issues)
    """Extract CRS information from a GeoJSON file.
    Returns a tuple (crs_identifier, issues).
    Supports the legacy "crs" member and RFC 7946 default (EPSG:4326).
    """
    issues = []
    try:
        raw = json.loads(geojson_path.read_text(encoding="utf-8"))
    except Exception as exc:
        issues.append(f"Failed to read GeoJSON for CRS extraction: {exc}")
        return ("UNKNOWN", issues)

    # RFC 7946: no crs member -> assume EPSG:4326, but we report it as implicit.
    if "crs" not in raw:
        issues.append("CRS not explicitly defined; assuming EPSG:4326 per RFC 7946")
        return ("EPSG:4326", issues)

    crs_obj = raw.get("crs")
    if not isinstance(crs_obj, dict) or "properties" not in crs_obj:
        issues.append("Malformed CRS object in GeoJSON")
        return ("UNKNOWN", issues)

    # Older ESRI style: {"type": "name", "properties": {"name": "EPSG:xxxx"}}
    name = crs_obj.get("properties", {}).get("name")
    if not name:
        issues.append("CRS name missing in GeoJSON crs properties")
        return ("UNKNOWN", issues)

    # Validate with pyproj if possible
    if PYPROJ_AVAILABLE:
        try:
            crs = CRS.from_user_input(name)
            return (crs.to_string(), issues)
        except Exception as exc:
            issues.append(f"Invalid CRS identifier '{name}': {exc}")
            return (name, issues)
    else:
        issues.append("pyproj not installed; CRS identifier cannot be validated")
        return (name, issues)


def is_ring_closed(ring: List[List[float]]) -> bool:
    return ring[0] == ring[-1]


def basic_polygon_checks(geom: Dict[str, Any]) -> List[str]:
    """Lightweight geometry checks that do not require Shapely."""
    issues = []
    if not isinstance(geom, dict):
        issues.append("Geometry is not a dict")
        return issues
    gtype = geom.get("type")
    if gtype not in ("Polygon", "MultiPolygon"):
        issues.append(f"Unsupported geometry type: {gtype}")
        return issues
    coords = geom.get("coordinates")
    if not isinstance(coords, list) or not coords:
        issues.append("Coordinates missing or empty")
        return issues
    if gtype == "Polygon":
        outer = coords[0]
        if not is_ring_closed(outer):
            issues.append("Polygon outer ring not closed")
    else:  # MultiPolygon
        for poly in coords:
            if not isinstance(poly, list) or not poly:
                issues.append("Empty MultiPolygon component")
                continue
            outer = poly[0]
            if not is_ring_closed(outer):
                issues.append("MultiPolygon outer ring not closed")
    return issues


def shapely_validation(geom: Dict[str, Any]) -> List[str]:
    """Advanced validation using Shapely, if available."""
    issues = []
    if not SHAPELY_AVAILABLE:
        return issues
    try:
        shp = shape(geom)
    except Exception as exc:
        issues.append(f"Shapely failed to parse geometry: {exc}")
        return issues
    if not shp.is_valid:
        issues.append(f"Invalid geometry: {explain_validity(shp)}")
    if shp.area == 0:
        issues.append("Zero area geometry")
    return issues


def check_coords_within_bbox(geom: Dict[str, Any], crs_identifier: str) -> List[str]:
    """Check that all coordinates lie within Telangana bounds.
    For non‑EPSG:4326 CRS we cannot perform the check reliably, so we skip and note it.
    """
    if crs_identifier != "EPSG:4326":
        return [f"CRS {crs_identifier} is not EPSG:4326; coordinate range check skipped"]
    issues = []
    def check_ring(ring):
        for lon, lat in ring:
            if not (TELANGANA_BBOX["minx"] <= lon <= TELANGANA_BBOX["maxx"] and
                    TELANGANA_BBOX["miny"] <= lat <= TELANGANA_BBOX["maxy"]):
                return False
        return True
    gtype = geom.get("type")
    coords = geom.get("coordinates", [])
    if gtype == "Polygon":
        for ring in coords:
            if not check_ring(ring):
                issues.append("Coordinate out of Telangana bounds")
                break
    elif gtype == "MultiPolygon":
        for poly in coords:
            for ring in poly:
                if not check_ring(ring):
                    issues.append("Coordinate out of Telangana bounds")
                    break
    return issues


def detect_overlaps(features: List[Dict[str, Any]]) -> List[Tuple[Any, Any]]:
    """Detect overlapping polygons using Shapely STRtree.
    Returns list of (OBJECTID_12_a, OBJECTID_12_b) pairs where geometries intersect
    but are not merely touching (i.e., share area).
    """
    if not SHAPELY_AVAILABLE:
        return []
    # Build list of Shapely geometries with OBJECTID_12
    geometries = []
    obj_ids = []
    for feat in features:
        geom = feat.get("geometry")
        if not geom:
            continue
        try:
            shp = shape(geom)
        except Exception:
            continue
        if not isinstance(shp, (Polygon, MultiPolygon)):
            continue
        geometries.append(shp)
        obj_ids.append(feat.get("properties", {}).get("OBJECTID_12"))
    if not geometries:
        return []
    tree = STRtree(geometries)
    overlaps = []
    for i, geom in enumerate(geometries):
        possible = tree.query(geom)
        for j in possible:
            if i >= j:
                continue  # avoid duplicate pairs and self
            other = geometries[j]
            if geom.equals(other):
                # identical geometry – record separately later if needed
                continue
            if geom.intersects(other):
                # If they only touch (share boundary) area of intersection is zero
                if geom.touches(other):
                    continue
                overlaps.append((obj_ids[i], obj_ids[j]))
    return overlaps


def validate_features(features: List[Dict[str, Any]], crs_identifier: str) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Validate a list of GeoJSON features.
    Returns two lists: valid_features (no issues) and issue_records.
    """
    valid = []
    issues = []
    # Track duplicate composite keys
    key_counts = {}
    key_to_objs = {}
    for feat in features:
        props = feat.get("properties", {})
        # Build composite key according to requirement 3
        district = props.get("New_District") or props.get("DIST_NAME")
        mandal = props.get("New_Mandal") or props.get("MANDAL_NAME")
        village = props.get("New_Villagename") or props.get("VILL_NAME")
        parcel_num = props.get("Parcel_num") or props.get("Survey_No") or props.get("SURVEY_NO")
        key = None
        if district and mandal and village and parcel_num:
            # Normalise whitespace and case for comparison
            key = f"{str(district).strip().lower()}|{str(mandal).strip().lower()}|{str(village).strip().lower()}|{str(parcel_num).strip().lower()}"
            key_counts[key] = key_counts.get(key, 0) + 1
            key_to_objs.setdefault(key, []).append(feat)
        # Begin checks for this feature
        geom = feat.get("geometry")
        fid = props.get("OBJECTID_12")
        feat_issues = []
        if not geom:
            feat_issues.append("Missing geometry")
        else:
            feat_issues.extend(basic_polygon_checks(geom))
            if SHAPELY_AVAILABLE:
                feat_issues.extend(shapely_validation(geom))
            feat_issues.extend(check_coords_within_bbox(geom, crs_identifier))
        # Missing mandatory attributes (including Parcel_num)
        mandatory = ["OBJECTID_12", "Parcel_num", "New_District", "New_Mandal", "New_Villagename"]
        for field in mandatory:
            if not props.get(field):
                feat_issues.append(f"Missing attribute: {field}")
        if feat_issues:
            issues.append({
                "OBJECTID_12": fid,
                "issues": feat_issues,
                "properties": props,
                "geometry": geom,
            })
        else:
            valid.append(feat)
    # Add duplicate‑key issues
    for key, cnt in key_counts.items():
        if cnt > 1:
            dup_msg = f"Duplicate composite key ({key}) – {cnt} occurrences"
            for feat in key_to_objs[key]:
                objid = feat.get("properties", {}).get("OBJECTID_12")
                # Find existing issue entry or create new one
                rec = next((i for i in issues if i.get("OBJECTID_12") == objid), None)
                if rec:
                    rec["issues"].append(dup_msg)
                else:
                    issues.append({
                        "OBJECTID_12": objid,
                        "issues": [dup_msg],
                        "properties": feat.get("properties", {}),
                        "geometry": feat.get("geometry"),
                    })
    # Overlap detection – add to issues list
    overlap_pairs = detect_overlaps(features)
    for a, b in overlap_pairs:
        # Record for both features
        for objid in (a, b):
            rec = next((i for i in issues if i.get("OBJECTID_12") == objid), None)
            msg = f"Overlapping geometry with OBJECTID_12 {a if objid == b else b}"
            if rec:
                rec["issues"].append(msg)
            else:
                # Need to locate properties for this OBJECTID_12
                props = next((f.get("properties", {}) for f in features if f.get("properties", {}).get("OBJECTID_12") == objid), {})
                geom = next((f.get("geometry") for f in features if f.get("properties", {}).get("OBJECTID_12") == objid), None)
                issues.append({
                    "OBJECTID_12": objid,
                    "issues": [msg],
                    "properties": props,
                    "geometry": geom,
                })
    return valid, issues


def write_csv(path: Path, rows: List[Dict[str, Any]], fieldnames: List[str]):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def main():
    if len(sys.argv) < 2:
        print("Usage: python -m scripts.validate_cadastral_geometry <geojson_path>")
        sys.exit(1)
    input_path = Path(sys.argv[1])
    # Extract CRS info first
    crs_id, crs_issues = extract_crs(input_path)
    features = load_geojson(input_path)
    valid, issues = validate_features(features, crs_id)
    # Combine CRS issues into overall issues list (as synthetic records)
    if crs_issues:
        issues.append({"OBJECTID_12": "CRS_INFO", "issues": crs_issues, "properties": {}, "geometry": None})
    # Summary CSV per mandal
    summary_path = Path("reports/geometry_validation_summary.csv")
    mandal_counts = {}
    for feat in features:
        mandal = feat.get("properties", {}).get("New_Mandal") or feat.get("properties", {}).get("MANDAL_NAME")
        mandal_counts[mandal] = mandal_counts.get(mandal, 0) + 1
    summary_rows = []
    for mandal, total in mandal_counts.items():
        invalid = sum(1 for i in issues if (i.get("properties", {}).get("New_Mandal") or i.get("properties", {}).get("MANDAL_NAME")) == mandal)
        summary_rows.append({"mandal": mandal, "total": total, "invalid": invalid})
    write_csv(summary_path, summary_rows, ["mandal", "total", "invalid"])
    # Detailed issues CSV
    issues_path = Path("reports/geometry_validation_issues.csv")
    issue_rows = []
    for rec in issues:
        issue_rows.append({"OBJECTID_12": rec.get("OBJECTID_12"), "issues": "; ".join(rec.get("issues", []))})
    write_csv(issues_path, issue_rows, ["OBJECTID_12", "issues"])
    # Markdown report
    report_path = Path("reports/PHASE_5_GEOMETRY_VALIDATION_REPORT.md")
    with report_path.open("w", encoding="utf-8") as f:
        f.write("# Geometry Validation Report (Phase 5)\n\n")
        f.write(f"**Source file:** {input_path.name}\n\n")
        f.write(f"**CRS identified:** {crs_id}\n")
        if crs_issues:
            f.write(f"**CRS issues:** {'; '.join(crs_issues)}\n\n")
        else:
            f.write("\n")
        f.write(f"**Total features examined:** {len(features)}\n\n")
        f.write(f"**Valid features:** {len(valid)}\n\n")
        f.write(f"**Features with issues:** {len(issues)}\n\n")
        f.write("## Issues by Mandal\n\n| Mandal | Total | Invalid |\n|--------|------:|--------:|\n")
        for row in summary_rows:
            f.write(f"| {row['mandal']} | {row['total']} | {row['invalid']} |\n")
        f.write("\n## Sample Issues (first 10)\n\n")
        for rec in issues[:10]:
            f.write(f"- OBJECTID_12 {rec.get('OBJECTID_12')}: {', '.join(rec.get('issues', []))}\n")
        f.write("\n---\n\n*No production parcels were imported; validation is read‑only.*\n")
    print("Validation completed. Reports written to reports/ directory.")

if __name__ == "__main__":
    main()
