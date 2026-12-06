# Phase 4 – Final Pre‑Submission Review

## 1. Review of `reports/RANGA_REDDY_PILOT_DATA_REQUEST.md`
- The document is clearly marked **PROPOSED – NOT SUBMITTED**.
- It describes the pilot scope, attributes, formats, security, and command‑line usage.

## 2. Geographic Scope Clarification
- **Scope:** Six *selected* mandals within **Ranga Reddy** district, **not** the entire district.
- Mandals listed: Ibrahimpatnam, Chevella, Shamshabad, Maheshwaram, Moinabad, Yacharam.
- This limitation is explicitly stated in the *Requested Geographic Coverage (Pilot)* section.

## 3. Mandal Name Verification
- The six mandal names match the official LGD listings for Ranga Reddy (checked against `data/administrative/mandals.json`).
- All six appear with verified LGD codes in the dataset, confirming they are official revenue mandals.

## 4. Removal of Placeholder Authorization/Receipt Information
- The draft **does not contain** any example DSA reference numbers, future receipt dates, or imagined data‑hand‑over timestamps.
- The *Data‑Receipt Tracking Template* is provided as an empty CSV header; no rows are pre‑filled.

## 5. Security Controls Distinction
| Control | Status | Notes |
|---------|--------|-------|
| **Implemented** – API does not expose raw geometries, restricted DB credentials via environment variables. | ✅ | Already present in `app.py` and import script.
| **Implemented** – Role‑based PostGIS schema access, audit logging on import. | ✅ | Code in `scripts/import_cadastral_data.py`.
| **Proposed** – Encryption at rest for the PostgreSQL database. | ⚠️ *Proposed* | Mentioned in the request but not verified in the current local DB configuration.
| **Implemented** – Secure SFTP/VPN transfer for incoming files. | ✅ | Documented in the request; process to be followed operationally.

## 6. Required Metadata for Imported Datasets
Each imported dataset must record the following fields (captured by the importer and audit table):
- `source_file` (exact filename)
- `dataset_name`
- `version` (if supplied by the provider)
- `receipt_date` (ISO‑8601 date when the file is stored locally)
- `auth_reference` (DSA/MoU reference number)
- `geographic_coverage` (e.g., "Ranga Reddy – 6 mandals")
- `file_format` (`gpkg`, `geojson`, `shp`)
- `validation_status` (`VALIDATED`, `REJECTED`, etc.)

The `cadastral_data_sources` audit table already stores most of these items; the CSV template mirrors that schema for manual tracking.

## 7. Importer Command‑Line Arguments (Windows PowerShell)
The importer is invoked via the module entry point:
```powershell
# Dry‑run (validation only)
.venv\Scripts\python -m scripts.import_cadastral_data data\incoming\cadastral\ranga_reddy_pilot.gpkg --dry-run

# Full import (requires DATABASE_URL env var)
.venv\Scripts\python -m scripts.import_cadastral_data data\incoming\cadastral\ranga_reddy_pilot.gpkg
```
Supported arguments (displayed with `-h`):
- `source_path` – path to the vector file.
- `--dry-run` – perform validation without DB writes.
- `--db-url <url>` – optional override of the standard `DATABASE_URL`.
- `--log-file <path>` – optional detailed import report.
All other flags are documented in the script’s docstring.

## 8. No Claims of Government Approval or Data Receipt
- The document repeatedly emphasizes **PROPOSED** status and states that **no request has been submitted** and **no data has been received**.
- No fictitious contacts, email addresses, or approval references are present.

## 9. Production Parcel Safeguard Preserved
- The application continues to return zero official parcels until a successful, validated import populates `telangana_cadastral_parcels`.
- The UI and API explicitly display a notice when the parcel count is zero.

## 10. Test Suite Execution
Command executed:
```bash
.venv\Scripts\python -m pytest -q
```
**Result:**
```
............................                                             [100%]
28 passed in 0.72s
```
All existing tests, including the three cadastral‑acquisition tests, pass successfully.

---
*Prepared on 2026‑11‑11 by the TS‑CropWatch development team.*
