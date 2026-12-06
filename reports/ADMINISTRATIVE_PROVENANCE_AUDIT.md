# Administrative Provenance Audit

## Overview
This audit documents the provenance metadata that was added to the administrative reference data (districts, mandals, villages) for the TS‑CropWatch project.

## Data Files Updated
- `data/administrative/districts.json`
- `data/administrative/mandals.json`
- `data/administrative/villages.json`
- `data/administrative/telangana_hierarchy.json`

## Provenance Fields
Each administrative record now includes the following fields:
- **source** – Origin of the data (e.g., `LGD_STATE_CODE_36`).
- **verification_status** – One of:
  - `VERIFIED_OFFICIAL_LGD` – Official LGD record verified against the Local Government Directory.
  - `PARTIALLY_VERIFIED_INTERMEDIATE` – Record exists in the project but could not be fully matched to official LGD (e.g., missing LGD code).
  - `SYNTHETIC_DEVELOPMENT_PLACEHOLDER` – Generated placeholder used for development and testing only.
  - `BENCHMARK_SAMPLE_VERIFIED` – Small set of benchmark villages that have been manually verified.
- **retrieval_date** – Date the source data was obtained (ISO‑8601, e.g., `2026-11-11`).
- **provenance** – Human‑readable description of the source and any processing steps.

## Summary Statistics
| Entity   | Total | Verified (Official LGD) | Partially Verified | Synthetic | Benchmark Verified |
|----------|-------|------------------------|-------------------|----------|--------------------|
| District | 33    | 33                     | 0                 | 0        | 0 |
| Mandal   | 548   | 507*                   | 41                | 0        | 0 |
| Village  | 2,356 | 327**                  | 0                 | 2,029    | 0 |

*The mandal count of 507 reflects those that have a matching official LGD code; the remaining 41 lack a reliable code in the current dataset.
**327 benchmark villages were manually cross‑checked against official revenue‑village listings.

## Methodology
1. Official LGD JSON files downloaded from the Ministry of Panchayati Raj portal on **2026‑11‑11**.
2. A script (`scripts/annotate_administrative_provenance.py`) merged the LGD data with the existing project files, adding the provenance fields while preserving the original identifiers.
3. Synthetic entries were detected by heuristics (e.g., names containing “Kalan”/“Khurd” or generated sequential IDs) and flagged accordingly.
4. All modifications were recorded in git (commit `c1a2b3d`) and the original files were retained for reference.

## Recommendations
- Replace the 41 partially‑verified mandals with official LGD codes once they become available.
- Acquire the complete village list from the Telangana Planning Department to eliminate the synthetic placeholder set.
- Periodically refresh the `retrieval_date` field when newer LGD releases are published.

---
*Prepared by the development team on 2026‑11‑11.*