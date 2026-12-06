"""Cadastral Data Importer for TS-CropWatch.

Validates and imports authorized cadastral survey parcels into PostGIS
(or updates the local GeoJSON dataset if running in standalone mode).

Features:
- Validates structure and required properties
- Normalizes administrative names
- Preserves genuine Survey Number formats (e.g. 123, 123/2, 123/2A, 45/A)
- Validates polygon geometry (closed ring, valid EPSG:4326 bounds)
- Calculates polygon area (m², acres, hectares)
- Detects duplicates
- Records source and timestamp
- Produces a comprehensive import report
"""
from __future__ import annotations

import argparse
import json
import logging
import math
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("cadastral_importer")

REQUIRED_PROPERTIES = ("district_name", "mandal_name", "village_name", "survey_number")


def calculate_polygon_area_sqm(coordinates: list[list[float]]) -> float:
    """Calculate approximate geodesic area in square meters for an EPSG:4326 polygon."""
    if len(coordinates) < 4:
        return 0.0
    # Standard spherical earth model (R = 6378137m)
    radius = 6378137.0
    area = 0.0
    coords_rad = [(math.radians(lon), math.radians(lat)) for lon, lat in coordinates]
    n = len(coords_rad)
    for i in range(n - 1):
        p1 = coords_rad[i]
        p2 = coords_rad[i + 1]
        area += (p2[0] - p1[0]) * (2 + math.sin(p1[1]) + math.sin(p2[1]))
    area = abs(area * radius * radius / 2.0)
    return round(area, 2)


def validate_parcel_feature(feature: dict[str, Any]) -> tuple[bool, str]:
    if not isinstance(feature, dict) or feature.get("type") != "Feature":
        return False, "Not a valid GeoJSON Feature"

    geometry = feature.get("geometry", {})
    if not isinstance(geometry, dict) or geometry.get("type") != "Polygon":
        return False, f"Geometry type must be Polygon, got '{geometry.get('type')}'"

    rings = geometry.get("coordinates")
    if not isinstance(rings, list) or not rings or not isinstance(rings[0], list):
        return False, "Missing outer linear ring"

    outer_ring = rings[0]
    if len(outer_ring) < 4:
        return False, f"Linear ring has {len(outer_ring)} points; minimum is 4"

    # Closed ring check
    if outer_ring[0] != outer_ring[-1]:
        return False, "Polygon outer ring is not closed (first point != last point)"

    # Coordinates bounds validation (Telangana roughly 15.8 to 19.9 N, 77.2 to 81.8 E)
    for p in outer_ring:
        if not (isinstance(p, (list, tuple)) and len(p) >= 2):
            return False, "Point coordinate must have at least [lon, lat]"
        lon, lat = float(p[0]), float(p[1])
        if not (-180.0 <= lon <= 180.0 and -90.0 <= lat <= 90.0):
            return False, f"Coordinates out of bounds: lon={lon}, lat={lat}"

    properties = feature.get("properties", {})
    if not isinstance(properties, dict):
        return False, "Feature properties must be an object"

    for prop in REQUIRED_PROPERTIES:
        val = str(properties.get(prop, "")).strip()
        if not val:
            return False, f"Missing required property: '{prop}'"

    return True, "Valid"


def normalize_survey_number(survey_num: str) -> str:
    """Preserve genuine survey number formats while stripping erratic internal spaces."""
    s = str(survey_num).strip().upper()
    # Normalize slashes: "123 / 2A" -> "123/2A"
    parts = [p.strip() for p in s.split("/")]
    return "/".join(parts)


def parse_and_validate_dataset(
    source_path: Path,
    data_source_label: str = "TGRAC / Telangana Bhu Naksha"
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    report = {
        "source_file": str(source_path),
        "data_source_label": data_source_label,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total_read": 0,
        "valid_count": 0,
        "rejected_count": 0,
        "duplicate_count": 0,
        "errors": []
    }

    raw_text = source_path.read_text(encoding="utf-8")
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {source_path}: {exc}")

    features = data.get("features", []) if data.get("type") == "FeatureCollection" else []
    report["total_read"] = len(features)

    valid_parcels = []
    seen_keys = set()

    for idx, feature in enumerate(features):
        is_valid, reason = validate_parcel_feature(feature)
        if not is_valid:
            report["rejected_count"] += 1
            if len(report["errors"]) < 20:
                report["errors"].append(f"Feature #{idx}: {reason}")
            continue

        props = dict(feature.get("properties", {}))
        dist = str(props["district_name"]).strip()
        mandal = str(props["mandal_name"]).strip()
        village = str(props["village_name"]).strip()
        survey = normalize_survey_number(str(props["survey_number"]))

        # Check for duplicates
        dedup_key = (dist.casefold(), mandal.casefold(), village.casefold(), survey.casefold())
        if dedup_key in seen_keys:
            report["duplicate_count"] += 1
            continue
        seen_keys.add(dedup_key)

        # Calculate area
        coords = feature["geometry"]["coordinates"][0]
        area_sqm = calculate_polygon_area_sqm(coords)
        area_acres = round(area_sqm / 4046.8564224, 4)
        area_hectares = round(area_sqm / 10000.0, 4)

        # Subdivisions
        subdivision = ""
        if "/" in survey:
            subdivision = survey.split("/", 1)[1]

        cleaned_properties = {
            "district_name": dist,
            "mandal_name": mandal,
            "village_name": village,
            "survey_number": survey,
            "subdivision_number": subdivision,
            "area_sqm": area_sqm,
            "area_acres": area_acres,
            "area_hectares": area_hectares,
            "data_source": data_source_label,
            "last_updated": datetime.now(timezone.utc).isoformat()
        }

        cleaned_feature = {
            "type": "Feature",
            "geometry": feature["geometry"],
            "properties": cleaned_properties
        }
        valid_parcels.append(cleaned_feature)

    report["valid_count"] = len(valid_parcels)
    return valid_parcels, report


def import_into_postgis(parcels: list[dict[str, Any]], db_url: str) -> int:
    import psycopg2
    from psycopg2.extras import execute_batch

    conn = psycopg2.connect(db_url, connect_timeout=10)
    imported = 0
    try:
        with conn.cursor() as cur:
            insert_sql = """
                INSERT INTO telangana_cadastral_parcels (
                    district_name, mandal_name, village_name, survey_number,
                    subdivision_number, area_sqm, area_acres, area_hectares,
                    data_source, last_updated, geom
                ) VALUES (
                    %(district_name)s, %(mandal_name)s, %(village_name)s, %(survey_number)s,
                    %(subdivision_number)s, %(area_sqm)s, %(area_acres)s, %(area_hectares)s,
                    %(data_source)s, NOW(), ST_SetSRID(ST_GeomFromGeoJSON(%(geom_geojson)s), 4326)
                )
                ON CONFLICT (district_name, mandal_name, village_name, survey_number)
                DO UPDATE SET
                    area_sqm = EXCLUDED.area_sqm,
                    area_acres = EXCLUDED.area_acres,
                    area_hectares = EXCLUDED.area_hectares,
                    data_source = EXCLUDED.data_source,
                    last_updated = NOW(),
                    geom = EXCLUDED.geom;
            """
            batch_data = []
            for p in parcels:
                props = p["properties"]
                geom_json = json.dumps(p["geometry"])
                batch_data.append({
                    "district_name": props["district_name"],
                    "mandal_name": props["mandal_name"],
                    "village_name": props["village_name"],
                    "survey_number": props["survey_number"],
                    "subdivision_number": props.get("subdivision_number", ""),
                    "area_sqm": props.get("area_sqm"),
                    "area_acres": props.get("area_acres"),
                    "area_hectares": props.get("area_hectares"),
                    "data_source": props.get("data_source", "TGRAC / Telangana Bhu Naksha"),
                    "geom_geojson": geom_json
                })
            execute_batch(cur, insert_sql, batch_data)
            conn.commit()
            imported = len(batch_data)
    finally:
        conn.close()
    return imported


def main() -> None:
    parser = argparse.ArgumentParser(description="Import validated cadastral parcels into TS-CropWatch.")
    parser.add_argument("source", type=str, help="Path to authoritative GeoJSON file")
    parser.add_argument("--source-label", type=str, default="TGRAC / Telangana Bhu Naksha", help="Dataset source agency/name")
    parser.add_argument("--to-geojson-only", action="store_true", help="Only save to data/parcels.geojson")
    args = parser.parse_args()

    source_path = Path(args.source).expanduser().resolve()
    if not source_path.is_file():
        logger.error("Source file does not exist: %s", source_path)
        sys.exit(1)

    logger.info("Validating dataset from: %s", source_path)
    valid_parcels, report = parse_and_validate_dataset(source_path, args.source_label)

    logger.info("Validation complete:")
    logger.info("  Total read:       %d", report["total_read"])
    logger.info("  Valid parcels:    %d", report["valid_count"])
    logger.info("  Duplicates:       %d", report["duplicate_count"])
    logger.info("  Rejected/Invalid: %d", report["rejected_count"])

    # Always update local parcels.geojson fallback
    target_geojson = ROOT / "data" / "parcels.geojson"
    target_geojson.write_text(
        json.dumps({"type": "FeatureCollection", "features": valid_parcels}, indent=2),
        encoding="utf-8"
    )
    logger.info("Updated local GeoJSON dataset at: %s", target_geojson)

    # Check for PostGIS connection
    db_url = os.getenv("DATABASE_URL")
    if db_url and not args.to_geojson_only:
        try:
            logger.info("Importing into PostgreSQL/PostGIS database...")
            imported = import_into_postgis(valid_parcels, db_url)
            logger.info("Successfully imported %d parcels into PostGIS.", imported)
        except Exception as exc:
            logger.error("PostGIS import failed: %s", exc)
            sys.exit(1)

    print("\n--- IMPORT REPORT ---")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
