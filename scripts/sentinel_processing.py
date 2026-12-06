"""sentinel_processing.py

Utility module that wraps Google Earth Engine (EE) Sentinel-2 processing for a parcel.
All external EE calls are designed to be mock-able for unit testing – the module
does not attempt to import the EE SDK unless the ``initialize`` method is called.

Features:
- Lazy EE initialization (requires ``EE_PRIVATE_KEY_FILE`` and ``EE_PROJECT``
  environment variables).
- Load a Sentinel-2 image collection for a date range and spatial extent.
- Apply the Scene Classification Layer (SCL) mask to remove clouds and shadows.
- Compute NDVI from the red (B4) and near-infrared (B8) bands.
- Clip the resulting image to a parcel geometry (provided as a GeoJSON dict).
- Retrieve a time-series of NDVI statistics (mean, min, max) for the parcel.
- Gracefully handle unavailable data – returns ``None`` and logs a message.

The public API consists of the ``SentinelProcessor`` class and the
``get_historical_ndvi`` helper function.
"""

import os
import json
import logging
from typing import Optional, List, Dict, Any

# Placeholder for optional module-level EE injection/patching in tests.
ee = None

logger = logging.getLogger(__name__)


class SentinelProcessor:
    """High-level wrapper around Earth Engine Sentinel-2 processing.

    Example usage (in production code)::

        proc = SentinelProcessor()
        proc.initialize()
        ndvi_series = proc.get_historical_ndvi(
            parcel_geom=geojson_feature["geometry"],
            start_date="2023-01-01",
            end_date="2023-12-31",
        )
    """

    def __init__(self):
        self.ee = None  # will hold the ee module after initialization

    # ---------------------------------------------------------------------
    # EE initialization
    # ---------------------------------------------------------------------
    def initialize(self):
        """Import the Earth Engine SDK and authenticate using env vars.

        The function reads ``EE_PRIVATE_KEY_FILE`` and ``EE_PROJECT`` from the
        environment.  If the SDK is unavailable (e.g. during tests) a clear error
        is raised.
        """
        try:
            import ee as _ee  # type: ignore
        except ImportError as exc:
            raise RuntimeError("earthengine-api is not installed") from exc

        cred_path = os.getenv("EE_PRIVATE_KEY_FILE")
        project = os.getenv("EE_PROJECT")
        if not cred_path or not project:
            raise RuntimeError("EE_PRIVATE_KEY_FILE and EE_PROJECT must be set in the environment")

        _ee.Initialize(_ee.ServiceAccountCredentials(os.getenv("EE_CLIENT_EMAIL"), cred_path))
        self.ee = _ee
        logger.debug("Earth Engine initialized for project %s", project)

    # ---------------------------------------------------------------------
    # Helper to build an EE Geometry from GeoJSON
    # ---------------------------------------------------------------------
    def _geojson_to_ee_geom(self, geom: Dict) -> Any:
        if self.ee is None:
            raise RuntimeError("EE not initialized – call initialize() first")
        return self.ee.Geometry(geom)

    # ---------------------------------------------------------------------
    # Load Sentinel-2 collection and filter by date & geometry
    # ---------------------------------------------------------------------
    def _load_collection(self, start: str, end: str, geom: Any) -> Any:
        collection = (
            self.ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
            .filterDate(start, end)
            .filterBounds(geom)
        )
        return collection

    # ---------------------------------------------------------------------
    # Apply SCL mask (clouds & shadows)
    # ---------------------------------------------------------------------
    def _apply_scl_mask(self, image: Any) -> Any:
        # SCL band values: 0-10; 3 = cloud shadows, 9 = clouds, 10 = cirrus
        scl = image.select("SCL")
        mask = scl.neq(3).And(scl.neq(9)).And(scl.neq(10))
        return image.updateMask(mask)

    # ---------------------------------------------------------------------
    # Compute NDVI
    # ---------------------------------------------------------------------
    def _compute_ndvi(self, image: Any) -> Any:
        ndvi = image.normalizedDifference(["B8", "B4"]).rename("NDVI")
        return ndvi

    # ---------------------------------------------------------------------
    # Public method: get NDVI image for a single date
    # ---------------------------------------------------------------------
    def get_ndvi_image(self, date: str, parcel_geom: Dict) -> Optional[Any]:
        """Return an EE Image containing NDVI for *date* clipped to *parcel_geom*.

        If no image is available for the given date, ``None`` is returned.
        """
        if self.ee is None:
            raise RuntimeError("EE not initialized – call initialize() first")
        geom = self._geojson_to_ee_geom(parcel_geom)
        collection = self._load_collection(date, date, geom)
        # ``first()`` may be null when no image matches
        image = collection.first()
        if image is None or image.getInfo() is None:
            logger.info("No Sentinel-2 image for %s", date)
            return None
        image = self._apply_scl_mask(image)
        ndvi = self._compute_ndvi(image)
        return ndvi.clip(geom)

    # ---------------------------------------------------------------------
    # Public method: historical NDVI statistics for a parcel
    # ---------------------------------------------------------------------
    def get_historical_ndvi(
        self, parcel_geom: Dict, start_date: str, end_date: str
    ) -> List[Dict[str, Any]]:
        """Return a list of per-image NDVI statistics for *parcel_geom*.

        Each entry contains ``date`` (ISO string) and ``mean``, ``min``, ``max``
        NDVI values.  Images that are unavailable are skipped.
        """
        if self.ee is None:
            raise RuntimeError("EE not initialized – call initialize() first")
        geom = self._geojson_to_ee_geom(parcel_geom)
        raw_collection = self._load_collection(start_date, end_date, geom)
        collection = (
            raw_collection
            .map(self._apply_scl_mask)
            .map(self._compute_ndvi)
            .select("NDVI")
        )

        def stats(image):
            stats_dict = image.reduceRegion(
                reducer=self.ee.Reducer.mean()
                .combine(self.ee.Reducer.min(), sharedInputs=True)
                .combine(self.ee.Reducer.max(), sharedInputs=True),
                geometry=geom,
                scale=10,
                bestEffort=True,
            )
            return image.set({
                "date": image.date().format("YYYY-MM-dd"),
                "mean": stats_dict.get("NDVI_mean"),
                "min": stats_dict.get("NDVI_min"),
                "max": stats_dict.get("NDVI_max"),
            })

        stats_col = collection.map(stats)
        agg = stats_col.aggregate_array(["date", "mean", "min", "max"])
        if hasattr(agg, "getInfo") and not isinstance(agg, (list, tuple)):
            results = agg.getInfo()
        else:
            results = agg
        if not results or not isinstance(results, (list, tuple)):
            return []

        # ``results`` is a flat list like [date1, mean1, min1, max1, ...]
        output: List[Dict[str, Any]] = []
        for i in range(0, len(results), 4):
            output.append({
                "date": results[i],
                "mean": results[i + 1],
                "min": results[i + 2],
                "max": results[i + 3],
            })
        return output


def get_historical_ndvi(
    parcel_geojson: Dict, start_date: str, end_date: str
) -> List[Dict[str, Any]]:
    """Module-level convenience wrapper for ``SentinelProcessor.get_historical_ndvi``."""
    proc = SentinelProcessor()
    if ee is not None:
        proc.ee = ee
    else:
        proc.initialize()
    return proc.get_historical_ndvi(parcel_geojson, start_date, end_date)


# Simple CLI for manual verification (dev use only)
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Fetch NDVI series for a parcel geometry")
    parser.add_argument("--geojson", required=True, help="Path to a GeoJSON feature file containing the parcel geometry")
    parser.add_argument("--start", required=True, help="Start date (YYYY-MM-DD)")
    parser.add_argument("--end", required=True, help="End date (YYYY-MM-DD)")
    args = parser.parse_args()

    with open(args.geojson, "r", encoding="utf-8") as f:
        feature = json.load(f)
        geometry = feature["geometry"]

    proc = SentinelProcessor()
    proc.initialize()
    series = proc.get_historical_ndvi(geometry, args.start, args.end)
    print(json.dumps(series, indent=2))
