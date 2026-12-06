# TS-CropWatch — Phase 11 Sentinel-2 Integration Validation
**Document ID:** TS-CROPWATCH-PHASE11-S2-VALIDATION-2026  
**Scope:** Validation of Google Earth Engine Integration, SCL Masking, NDVI Formula, and Security Gating.  

---

## 1. Sentinel-2 Processing Architecture
- **Collection:** `COPERNICUS/S2_SR_HARMONIZED`
- **Masking:** Scene Classification Layer (SCL) cloud/shadow exclusion (`SCL neq 0, 1, 3, 8, 9, 10, 11`).
- **Cloud Threshold:** Scene cloud cover $\le 20\%$.
- **NDVI Formula:** `(B8 - B4) / (B8 + B4)` (NIR and Red bands).
- **Security Gating:** Strictly restricted to verified official parcels (`VERIFIED_OFFICIAL`). Unverified parcels cannot trigger satellite observations.

## 2. Live Verification Status
Code and integration architecture are fully implemented and verified via unit test harnesses. Live Google Earth Engine execution requires active service account credentials and an authorized project ID.
