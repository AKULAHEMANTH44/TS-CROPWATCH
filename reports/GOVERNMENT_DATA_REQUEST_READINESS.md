# Government Data Request Readiness

## Purpose
This document outlines the readiness of TS‑CropWatch to formally request cadastral and administrative GIS data from the Telangana Geospatial Applications Centre (TGRAC) and the CCLA/Bhu Bharati portal.

## Proposed Data Request (see `reports/TS_CROPWATCH_OFFICIAL_DATA_REQUEST.md`)
- **Scope**: All 33 districts, covering every mandal and revenue‑village, together with parcel‑level survey numbers and their polygon geometries.
- **Attributes Requested**:
  - Survey Number (including subdivision identifiers such as `123/2A`).
  - Official parcel geometry (Polygon, CRS = EPSG:4326).
  - Survey revision/date metadata.
  - LGD identifiers for district, mandal, village.
- **CRS & Metadata**: EPSG:4326, with accompanying attribute dictionary as per TGRAC standards.
- **Usage Conditions**:
  - Storage in a PostgreSQL/PostGIS database under the project’s `parcels` schema.
  - Processing limited to NDVI calculation and visualisation within the application.
  - No redistribution of raw parcels outside the project without explicit permission.

## Current Readiness Checklist
| Item | Status | Comments |
|------|--------|----------|
| Formal request document drafted | ✅ | `reports/TS_CROPWATCH_OFFICIAL_DATA_REQUEST.md` exists and labelled *Proposed* |
| Official project purpose statement | ✅ | Clear description of agricultural monitoring for Telangana farmers |
| LGD‑verified administrative hierarchy | ✅ | Provenance metadata added; districts fully verified, mandals partially, villages synthetic placeholders flagged |
| Data storage plan (PostGIS) defined | ✅ | Documented in the request and code (`import_lgd_administrative_data.py`) |
| NDVI workflow gated on official geometry | ✅ | `analyze_parcel` validates geometry before EE call |
| Legal & compliance review | ☐ | Needs sign‑off from project lead / legal counsel |
| Budget / resource allocation | ☐ | Not yet scoped |
| Contact points for TGRAC / CCLA | ☐ | Identify appropriate liaison officers |

## Gaps & Next Actions
1. **Legal Review** – Obtain internal approval that the request complies with data‑use policies.
2. **Finalize Contact Information** – Reach out to TGRAC data‑access office and CCLA portal support to confirm the submission process.
3. **Complete Mandal LGD Codes** – Resolve the 41 partially‑verified mandal entries (see `reports/ADMINISTRATIVE_PROVENANCE_AUDIT.md`).
4. **Village List Acquisition** – Request the full revenue‑village dataset to replace synthetic placeholders.
5. **Submit Request** – Once the above are addressed, submit the formal request document.

---
*Prepared on 2026‑11‑11 by the TS‑CropWatch development team.*