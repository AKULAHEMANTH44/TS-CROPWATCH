# Formal Data Request Proposal: Telangana State Remote Sensing Applications Centre (TGRAC)
**Target Organization:** Telangana State Remote Sensing Applications Centre (TGRAC), Planning Department, Government of Telangana  
**Platform:** TS-CropWatch Cadastral Intelligence Platform  
**Scope:** Statewide Cadastral Vector Boundaries & Survey-Number Integration  

---

## 1. Executive Proposal & Objectives
TS-CropWatch is an open geospatial agricultural monitoring system designed to bridge official land boundaries with satellite-based vegetation observations (Sentinel-2 NDVI). To fulfill its mandate of aiding farmers with precise land monitoring, TS-CropWatch formally requests authorized access to digitized cadastral vector datasets from TGRAC.

## 2. Scope of Requested Data
- **Administrative Hierarchy:** District, Mandal, and Revenue Village codes and names corresponding to LGD State Code 36.
- **Cadastral Vector Boundaries:** Official polygon geometries for agricultural survey plots (`esriGeometryPolygon`).
- **Survey Attributes:** Official Survey Numbers (`survey_number`) and Subdivision identifiers (`subdivision`).
- **Source Identifiers:** Original feature IDs (`Parcel_num`, `SNo`) and spatial reference system metadata (EPSG:4326 / EPSG:32644).

## 3. Pilot Scope (Six Ranga Reddy Mandals)
As an initial controlled integration pilot, TS-CropWatch requests vectorized boundary data for the following six mandals in Ranga Reddy District:
1. Ibrahimpatnam
2. Chevella
3. Shamshabad
4. Maheshwaram
5. Moinabad
6. Yacharam

## 4. Security, Provenance & Governance Commitments
- **Authorized Storage:** Data will be stored in secure PostGIS instances with strict access controls.
- **No Redistribution:** Raw vector geometries will not be resold or publicly redistributed in bulk.
- **Integrity & Checksums:** SHA-256 provenance tracking will be maintained for all imported datasets.
- **Strict Boundary Gating:** Parcel-level satellite analysis will only execute on verified official polygons.
