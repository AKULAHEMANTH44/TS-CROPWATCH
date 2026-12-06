# Technical Cadastral Data Specification
**Document ID:** TS-CROPWATCH-SPEC-2026-V1  
**Scope:** Schema, Geometry Rules, and Ingestion Standards for Telangana Cadastral Data  

---

## 1. Administrative Hierarchy Schema
- **District:** Name, LGD Code (33 official districts).
- **Mandal:** Name, LGD Code, District Association.
- **Village:** Name, Census Code, LGD Code, Mandal Association.

## 2. Parcel Vector Schema
- **Composite Key:** `District + Mandal + Village + Survey Number + Subdivision`
- **Geometry:** Polygon (Closed rings, counter-clockwise exterior, no self-intersections).
- **CRS:** EPSG:4326 (WGS 84) or EPSG:32644 (UTM 44N).
- **Attributes:** `district_name`, `mandal_name`, `village_name`, `survey_number`, `subdivision_number`, `area_sqm`, `area_acres`, `area_hectares`, `data_source`, `verification_status`.

## 3. Validation Rules
- **Ring Closure:** `ring[0][0] == ring[-1][0]` and `ring[0][1] == ring[-1][1]`.
- **Minimum Vertices:** At least 4 coordinate pairs per polygon ring.
- **Duplicate Detection:** Composite unique key collision checks with ambiguity logging (`409 Conflict`).
