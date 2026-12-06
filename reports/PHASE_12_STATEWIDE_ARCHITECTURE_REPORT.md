# TS-CropWatch — Phase 12 Statewide Architecture Report
**Document ID:** TS-CROPWATCH-PHASE12-ARCH-2026  
**Scope:** Statewide Scalable Architecture for All 33 Districts, Administrative Hierarchy, Spatial Indexing, and Partitioning.  

---

## 1. Architectural Overview
TS-CropWatch is architected to support all 33 official districts of Telangana across 589 mandals and 10,891 revenue villages. The system uses structured JSON baseline storage and PostGIS relational partitioning (`telangana_cadastral_parcels`) indexed with GiST spatial indexes.

## 2. Hierarchy & Referential Integrity
- **Path:** Telangana → District → Mandal → Revenue Village → Survey Number → Subdivision → Verified Parcel Polygon.
- **Identifiers:** Official Local Government Directory (LGD) codes and Census 2011 codes ensure strict referential integrity across all administrative boundaries.
- **Pagination & Caching:** LRU caching and paginated API endpoints (`/api/locations/districts`, `/api/locations/mandals`, `/api/locations/villages`) guarantee sub-millisecond query performance.
