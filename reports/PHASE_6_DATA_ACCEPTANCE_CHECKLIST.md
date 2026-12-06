# Data Acceptance Checklist – Six‑Mandal Official Cadastral Dataset

**Purpose:** Ensure that any officially obtained cadastral GeoJSON meets the strict quality, legal, and security requirements before it can be used in the TS‑CropWatch pipeline.

| # | Check | Expected Outcome | Method | Pass/Fail |
|---|-------|------------------|--------|-----------|
| 1 | **File integrity** – SHA‑256 hash matches the hash recorded in the provenance register. | Hash matches recorded value. | Compute `sha256sum <file>` and compare. | 
| 2 | **CRS verification** – CRS is EPSG:4326 (WGS‑84) and no reprojection is required. | CRS identifier `EPSG:4326`; geometry coordinates are lat/long. | Run `vcg.extract_crs()`; ensure returned identifier is `EPSG:4326`. | 
| 3 | **Mandatory attributes present** – every feature contains non‑empty `Parcel_num` (or `SURVEY_NO`), `New_District`, `New_Mandal`, `New_Villagename`. | No missing or blank values. | Scan feature properties in Python; report any omissions. | 
| 4 | **Geometry validity** – Shapely reports geometry as valid, non‑zero area, and without self‑intersections. | All features pass `shapely.is_valid` and `area > 0`. | `vcg.shapely_validation()` on each geometry. | 
| 5 | **Boundary compliance** – all coordinates lie within Telangana’s bounding box (77‑82 E, 15.5‑19.5 N). | No out‑of‑bounds points. | `vcg.check_coords_within_bbox()` with CRS `EPSG:4326`. | 
| 6 | **Duplicate‑key audit** – composite key `New_District|New_Mandal|New_Villagename|Parcel_num` is unique; duplicates are logged but not imported. | Duplicate groups identified; recorded in `issues.csv`. | `vcg.validate_features()` – review duplicate‑key entries. | 
| 7 | **Identical geometry audit** – identical polygons with different OBJECTID_12 are flagged under `IDENTICAL_GEOMETRY_DIFFERENT_OBJECTIDS`. | All such cases appear in `issues.csv`. | `vcg.detect_overlaps()` – verify `identical` list. | 
| 8 | **License compliance** – signed CCLA attached; usage limited to internal research and NDVI derivation. | CCLA scanned and stored with provenance entry. | Manual verification of attached licence file. | 
| 9 | **Provenance entry** – a row added to `data_provenance_register.csv` with source, retrieval date, licence reference, file hash, CRS, processing steps. | Row present and complete. | Open CSV and confirm entry. | 
|10| **Security** – data stored on encrypted drive, access limited to project team, no public exposure. | Encryption and ACLs verified. | System audit or folder permissions check. | 

**Procedure:**
1. Receive the GeoJSON file and accompanying licence.
2. Record the SHA‑256 hash and fill a row in the provenance register.
3. Run the Phase 5 validation script (`vcg.validate_features`) – all issues must be resolved or documented.
4. Complete the checklist above; any **Fail** item blocks further processing until resolved.
5. Once all items are **Pass**, the dataset may be staged for downstream analysis (still keeping production parcel count at ZERO until a formal production import decision is made).

---
*Prepared on 2026‑11‑11.*