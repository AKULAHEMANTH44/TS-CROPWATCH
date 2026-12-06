# TS-CropWatch — Phase 10 Pilot Onboarding Implementation Report
**Document ID:** TS-CROPWATCH-PHASE10-IMPL-2026  
**Scope:** Architecture, Validation Pipeline, Dataset Receipt Workflow, and PostGIS Transactional Onboarding for Ranga Reddy Pilot Mandals.  

---

## 1. Pilot Scope & Mandals
The Phase 10 onboarding framework targets six authorized Ranga Reddy pilot mandals:
1. Ibrahimpatnam
2. Chevella
3. Shamshabad
4. Maheshwaram
5. Moinabad
6. Yacharam

## 2. Dataset Receipt Workflow
Authorized datasets transition through controlled stages before production ingestion:
`RECEIVED` → `SOURCE_VERIFIED` → `SCHEMA_VALIDATED` → `GEOMETRY_VALIDATED` → `SURVEY_MATCH_VALIDATED` → `APPROVED` → `IMPORTED`

## 3. Provenance & Integrity Tracking
- SHA-256 Checksum Verification: Mandatory for all incoming datasets.
- Authorization Reference: Required before dry-run or production import.
- Geometry Validation: Enforces ring closure, vertex count ($\ge 4$), and CRS validity.
- Ambiguity Detection: Returns `409 Conflict` on duplicate survey matches.
- NDVI Security Gating: Strictly disabled until parcels reach `APPROVED` / `VERIFIED_OFFICIAL` status.
