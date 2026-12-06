"""Validate and install an authoritative cadastral GeoJSON fallback dataset.

This utility intentionally does not transform, infer, or invent location fields.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app import validate_feature  # noqa: E402

REQUIRED_PROPERTIES = ("district_name", "mandal_name", "village_name", "survey_number")


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python scripts/import_parcels_geojson.py C:\\path\\to\\authoritative-parcels.geojson")
    source = Path(sys.argv[1]).expanduser().resolve()
    if not source.is_file():
        raise SystemExit(f"File not found: {source}")
    try:
        dataset = json.loads(source.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON: {exc}") from exc
    features = dataset.get("features") if dataset.get("type") == "FeatureCollection" else None
    if not isinstance(features, list) or not features:
        raise SystemExit("Expected a non-empty GeoJSON FeatureCollection.")
    for index, feature in enumerate(features):
        properties = feature.get("properties", {})
        missing = [key for key in REQUIRED_PROPERTIES if not str(properties.get(key, "")).strip()]
        if missing:
            raise SystemExit(f"Feature {index} is missing required properties: {', '.join(missing)}")
        if not validate_feature(feature):
            raise SystemExit(f"Feature {index} has an invalid EPSG:4326 Polygon geometry.")
    destination = ROOT / "data" / "parcels.geojson"
    backup = destination.with_suffix(".geojson.backup")
    if destination.exists() and destination.stat().st_size > 100:
        shutil.copy2(destination, backup)
    destination.write_text(json.dumps(dataset, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Installed {len(features)} validated parcels at {destination}")


if __name__ == "__main__":
    main()
