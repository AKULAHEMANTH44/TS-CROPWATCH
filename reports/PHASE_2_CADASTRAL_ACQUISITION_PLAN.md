# Phase 2 – Cadastral Acquisition Plan

## 1. Pilot District Selection Criteria
- **Agricultural relevance** – districts with predominantly agrarian mandals.
- **Existing LGD verification** – districts already marked `VERIFIED_OFFICIAL_LGD` in `districts.json`.
- **Data accessibility** – known to have digitised cadastral layers in TGRAC public catalog.
- **Representative diversity** – includes a mix of high‑density and low‑density villages.
- **Status**: **READY** (criteria defined, pilot districts identified in Phase 1 request).

## 2. Exact Cadastral Attributes Required
| Attribute | Type | Description | Status |
|-----------|------|-------------|--------|
| `DIST_NAME` / `DIST_LGD` | String / Integer | Official district name and LGD code | ✅ READY |
| `MANDAL_NAME` / `MANDAL_LGD` | String / Integer | Official mandal name and LGD code | ✅ READY |
| `VILL_NAME` / `VILL_LGD` | String / Integer | Official revenue‑village name and LGD/census code | ✅ READY |
| `SURVEY_NO` | String (max 50) | Primary survey number (preserve slashes, letters) | ✅ READY |
| `SUB_DIV_NO` | String (max 50) | Sub‑division identifier (e.g., `2`, `2A`, `A`, `1/A`) | ✅ READY |
| `TOTAL_EXTENT` | Numeric | Area in acres & guntas (local land‑measure) | ✅ READY |
| `AREA_SQM` | Numeric | Geodesic area in square metres | ✅ READY |
| `LAND_CLASS` | String | Agricultural land classification (wet/dry/patta) | ✅ READY |
| `SURVEY_DATE` | Date (YYYY‑MM‑DD) | Date of survey or revision | ✅ READY |
| `DATA_SOURCE` | String | Provenance indicator (`TGRAC / CCLA Bhu‑Naksha`) | ✅ READY |
| `geom` | Polygon / MultiPolygon (EPSG:4326) | Validated closed geometry | ✅ READY |

## 3. Required Polygon Formats & CRS
- **Accepted file containers**: OGC GeoPackage (`.gpkg`), GeoJSON (`.geojson`), ESRI Shapefile (`.shp`).
- **Geometry type**: Valid closed `Polygon` or `MultiPolygon`.
- **Coordinate Reference System**: Native `EPSG:4326` (WGS‑84) **or** `EPSG:32644` (UTM 44N). On import, data will be transformed to `EPSG:4326` for uniform processing.
- **Status**: **READY** – specifications agreed in Phase 1.

## 4. Data Licensing & Usage Permissions
| Item | Required Permission | Current Status |
|------|--------------------|----------------|
| Access to official cadastral vector layers | Data Sharing Agreement (DSA) or MoU with TGRAC / CCLA | **PENDING** – awaiting official sign‑off.
| Redistribution rights | Explicit prohibition of bulk export; internal use only | **READY** – policy already defined in `TS_CROPWATCH_OFFICIAL_DATA_REQUEST.md`.
| Retention & security | Encrypted at rest, access‑controlled PostGIS schema | **READY** – implemented in code base.

## 5. Data Validation Checklist (to be executed on import)
- [ ] File format conforms to accepted containers.
- [ ] All geometries are `ST_IsValid` and `ST_IsClosed`.
- [ ] CRS matches or is convertible to `EPSG:4326`.
- [ ] Mandatory attributes present for every feature.
- [ ] `SURVEY_NO` and `SUB_DIV_NO` strings preserve original formatting.
- [ ] No duplicate parcel identifiers within a district/mandal.
- [ ] Geometry area matches `AREA_SQM` within ±2 % tolerance.
- **Overall status**: **PENDING** – validation logic resides in `scripts/import_cadastral_data.py` and will be exercised once data arrives.

## 6. Secure PostGIS Import Procedure
1. **Secure Transfer** – Use SFTP or Gov‑VPN to receive files on the isolated `data/incoming/` directory (read‑only for the web service).
2. **Verification Step** – Run `scripts/import_cadastral_data.py` with `--dry-run` to perform all checks without altering the database.
3. **Transactional Load** – The script uses a single transaction; on any validation failure it rolls back.
4. **Audit Logging** – Each import logs source file checksum, import timestamp, and validation summary to `cadastral_data_sources`.
5. **Status**: **READY** – script already exists and is guarded by the validation checklist.

## 7. Survey‑Number & Subdivision Matching Procedure
- Normalise incoming `SURVEY_NO` / `SUB_DIV_NO` via `normalize_survey_number()` (preserves case, slashes, leading zeros).
- Match against existing records (currently none) using a case‑insensitive exact string lookup.
- If no match, treat as a **new official parcel** and insert; otherwise reject duplicate.
- **Status**: **READY** – function present in `app.py`.

## 8. NDVI Integration Acceptance Tests
- **Test 1** – `analyze_parcel` returns `available: False` when geometry validation fails.
- **Test 2** – End‑to‑end request for a verified parcel runs Earth Engine clip and returns NDVI statistics.
- **Test 3** – API `/api/survey-numbers` returns empty list for districts without official parcels.
- These tests are added in `tests/test_cadastral_acquisition.py` and are part of the CI suite.
- **Status**: **PENDING** – test file created, awaiting official data to exercise positive path.

## 9. Production Parcel Count
- The production table `telangana_cadastral_parcels` remains empty until an authorized data import passes all validation steps.
- **Status**: **READY** – guards already in place (`local_features()` returns empty tuple if file missing).

---
*Prepared on 2026‑11‑11 by the TS‑CropWatch development team.*
