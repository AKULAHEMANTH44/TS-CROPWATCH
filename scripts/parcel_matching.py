"""parcel_matching.py

Utility functions for locating a parcel in the PostGIS store using the composite key
(district, mandal, village, parcel_num). The module does **not** modify data – it
only reads.
"""

import os
from typing import Optional, Tuple, Dict

import psycopg2
from psycopg2.extras import RealDictCursor

# Expose alias for tests patching scripts.parcel_matching.psycopg
psycopg = psycopg2


def get_connection():
    dsn = os.getenv("PG_DSN")
    if not dsn:
        raise RuntimeError("PG_DSN environment variable is not set")
    return psycopg2.connect(dsn, cursor_factory=RealDictCursor)


def find_parcel(district: str, mandal: str, village: str, parcel_num: str) -> Optional[Dict]:
    """Return the parcel row matching the composite key.

    Returns ``None`` if no matching parcel exists. The returned dictionary contains
    all columns from the ``parcels`` table, including the geometry as a WKT string
    (``ST_AsText``) for convenience.
    """
    sql = """
        SELECT *, ST_AsText(geom) AS geom_wkt
        FROM parcels
        WHERE district = %s
          AND mandal = %s
          AND village = %s
          AND parcel_num = %s
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (district, mandal, village, parcel_num))
            row = cur.fetchone()
            return dict(row) if row else None


def list_parcels_by_district(district: str) -> Tuple[Dict, ...]:
    """Return a tuple of parcel rows belonging to *district*."""
    sql = "SELECT parcel_id, parcel_num, district FROM parcels WHERE district = %s"
    params = (district,)
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return tuple(dict(row) for row in cur.fetchall())


if __name__ == "__main__":
    # Simple CLI for manual testing
    import argparse

    parser = argparse.ArgumentParser(description="Lookup a parcel by its composite key")
    parser.add_argument("--district", required=True)
    parser.add_argument("--mandal", required=True)
    parser.add_argument("--village", required=True)
    parser.add_argument("--parcel", required=True)
    args = parser.parse_args()

    result = find_parcel(args.district, args.mandal, args.village, args.parcel)
    if result:
        print("Parcel found:")
        for k, v in result.items():
            print(f"  {k}: {v}")
    else:
        print("Parcel not found.")
