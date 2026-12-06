# Formal Cadastral Data Request – Ranga Reddy Pilot (Proposed Draft)

> **STATUS:** *PROPOSED – NOT SUBMITTED*  
> This document is an internal draft prepared for submission to the Telangana Geospatial Applications Centre (TGRAC) and the Chief Commissioner of Land Administration (CCLA). No official request has been sent and no data has been received.

## 1. Project Purpose & Public Value
TS‑CropWatch is a non‑commercial, open‑source platform that provides parcel‑level NDVI monitoring to Telangana farmers, extension officers, and planners. It only processes satellite imagery; no personal identifying information (e.g., Aadhaar) is stored or displayed.

## 2. Requested Geographic Coverage (Pilot)
- **District:** Ranga Reddy (LGD code `512`).
- **Mandals (six agricultural revenue mandals):**
  1. Ibrahimpatnam
  2. Chevella
  3. Shamshabad
  4. Maheshwaram
  5. Moinabad
  6. Yacharam
- **Villages:** All officially recognised revenue villages within the six mandals (as per the Local Government Directory).
- **Survey Numbers:** Every legally surveyed parcel (including subdivisions) that lies inside the above mandals.

## 3. Exact Cadastral Attributes Required
| Field | Type | Description |
|-------|------|-------------|
| `DIST_NAME` / `DIST_LGD` | String / Integer | District name and LGD code (`Ranga Reddy` / `512`). |
| `MANDAL_NAME` / `MANDAL_LGD` | String / Integer | Mandal name and LGD code (e.g., `Ibrahimpatnam` / `6319`). |
| `VILL_NAME` / `VILL_LGD` | String / Integer | Revenue‑village name and LGD/census code. |
| `SURVEY_NO` | String (≤50) | Primary survey number (preserve slashes/letters). |
| `SUB_DIV_NO` | String (≤50) | Sub‑division identifier (`2`, `2A`, `A`, `1/A`, …). |
| `TOTAL_EXTENT` | Numeric | Area in local units (Acres/Guntas). |
| `AREA_SQM` | Numeric | Geodesic area in square metres. |
| `LAND_CLASS` | String | Agricultural classification (`Wet`, `Dry`, `Patta`). |
| `SURVEY_DATE` | Date (YYYY‑MM‑DD) | Date of survey or most recent revision. |
| `DATA_SOURCE` | String | Fixed value `TGRAC / CCLA Bhu‑Naksha`. |
| `geom` | Polygon / MultiPolygon (EPSG:4326) | Valid, closed geometry. |

## 4. Required File Formats & CRS
- **Accepted containers:** OGC GeoPackage (`.gpkg`), GeoJSON (`.geojson`), ESRI Shapefile (`.shp`).
- **Coordinate Reference System:** Native `EPSG:4326` (WGS‑84) **or** `EPSG:32644` (UTM 44N). Files will be transformed to `EPSG:4326` on import.
- **Geometry:** Closed `Polygon` or `MultiPolygon`; must pass `ST_IsValid` and `ST_IsClosed`.

## 5. Intended Use & Processing Flow
1. **Secure Transfer** – Receive the vector files via SFTP over the Government VPN into `data/incoming/cadastral/` (read‑only for the application).
2. **Dry‑run Validation** – Run the importer in dry‑run mode to verify format, required attributes, geometry validity and area consistency.
3. **Transactional Import** – Upon successful validation, import the parcels into the PostGIS table `telangana_cadastral_parcels` using a single transaction.
4. **NDVI Computation** – After import, the backend will clip Sentinel‑2 imagery to the verified parcel polygons and compute NDVI. No NDVI processing will occur for parcels that have not been validated.
5. **Audit Logging** – Each import records the source file name, dataset version (if provided), receipt date, and the DSA/MoU reference number in the `cadastral_data_sources` audit table.

## 6. Data‑Security & Licensing Arrangements
| Aspect | Requirement | Current Implementation |
|--------|-------------|------------------------|
| **Storage** | Encrypted at rest, access‑controlled PostgreSQL / PostGIS | *Proposed* – encryption not yet verified in the deployed DB configuration. |
| **Access control** | Only authorized service accounts may read/write the `cadastral` schema | Implemented – the API does not expose raw geometry and DB credentials are stored in environment variables. |
| **Redistribution** | Strict prohibition of bulk export; internal use only | Implemented – UI does not provide download endpoints; policy documented in `TS_CROPWATCH_OFFICIAL_DATA_REQUEST.md`. |
| **License** | Use under Telangana State Spatial Data Sharing Policy; citation required | Proposed – will be recorded in the `DATA_SOURCE` attribute for each parcel. |
| **Audit** | Record receipt date, source checksum, DSA reference | Will be captured during the import process (see step 5). |

## 7. Data‑Receipt Tracking Template
A CSV file `reports/data_receipt_register.csv` (header only) will be used to log each received dataset:
```
source_file,receipt_date,auth_reference,dataset_name,version,geographic_coverage,file_format,validation_status
```
*The file will be populated only after an official hand‑over; no placeholder dates are included in this draft.*

## 8. Importer Command‑Line Interface (Windows PowerShell)
```powershell
# Dry‑run (validation only)
.venv\Scripts\python -m scripts.import_cadastral_data data\incoming\cadastral\ranga_reddy_pilot.gpkg --dry-run

# Full import (requires a valid DATABASE_URL environment variable)
.venv\Scripts\python -m scripts.import_cadastral_data data\incoming\cadastral\ranga_reddy_pilot.gpkg
```
The script accepts the following arguments (shown by `-h`):
- `source_path` – path to the GeoPackage/GeoJSON/Shapefile.
- `--dry-run` – perform all validation checks without writing to the DB.
- `--db-url` – optional override for the database connection string.
- `--log-file` – optional path to write the detailed import report.

## 9. Safeguard – Zero Production Parcels
The application continues to return an empty parcel collection (`telangana_cadastral_parcels` table) until an authorized import succeeds. No synthetic parcels are treated as official.

---
*Prepared on 2026‑11‑11 by the TS‑CropWatch development team.*
