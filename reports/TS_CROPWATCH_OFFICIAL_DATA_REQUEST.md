# Formal Cadastral Spatial Data Requisition Document (Proposed Application)

> [!IMPORTANT]
> **LEGAL & ADMINISTRATIVE STATUS: PROPOSED REQUISITION PROPOSAL (DRAFT ONLY)**  
> This document represents an internally prepared technical and administrative requisition proposal intended for formal institutional submission to the Government of Telangana.  
> It is **NOT** an approved government agreement, an executed Data Sharing Agreement (DSA), or a granted permit.  
> Official government data has **NOT** been received or granted under this document. Statewide cadastral coverage is **NOT** claimed. Production verified parcel count remains **0** until an official transfer is sanctioned and executed by TGRAC/CCLA.

**To:**  
The Director General,  
Telangana Geospatial Applications Centre (TGRAC),  
Planning Department, Government of Telangana,  
Aranya Bhavan, Saifabad / Masab Tank, Hyderabad – 500004  

**Copy to:**  
1. The Chief Commissioner of Land Administration (CCLA), Government of Telangana, Nampally, Hyderabad.  
2. The Commissioner & Director of Survey, Settlements and Land Records (SSLR), Government of Telangana.  

**From:**  
TS-CropWatch Agricultural Geospatial Initiative  
Project Directorate & Technical Architecture Team  

**Date of Requisition:** 11 November 2026  
**Subject:** Formal Requisition for Official Cadastral Land Parcel Spatial Datasets for Non-Commercial Agricultural Satellite Vegetation Monitoring (TS-CropWatch) under the National Geospatial Policy (2022) and Telangana Spatial Data Infrastructure (T-SDI) Framework.

---

## 1. Project Purpose & Public Value

**TS-CropWatch** (Telangana Agricultural Satellite Monitoring System) is an open, non-commercial public-good digital agriculture platform engineered specifically for Telangana farmers, village revenue officers, agricultural extension workers, and regional planners.

### Core Objectives:
1. **Parcel-Level Satellite Vegetation Indexing:** Automatically clipping Copernicus Sentinel-2 (Harmonized Surface Reflectance) satellite imagery to legally surveyed agricultural land parcel boundaries.
2. **Crop Growth & Canopy Health Tracking:** Computing pixel-masked, cloud-filtered Normalized Difference Vegetation Index (NDVI) at 10-meter spatial resolution over real cadastral boundaries.
3. **Historical Multi-Temporal Observations:** Tracking historical vegetation trends across 5-day nominal Sentinel-2 constellation revisit cycles without guessing, hallucinating, or approximating boundaries.
4. **Transparent Governance:** Upholding complete truthfulness: if an official cadastral boundary has not been digitally integrated from authorized government archives, the system refuses to generate approximate boundaries and explicitly notifies the farmer that official records are pending digitization.

---

## 2. Requested Geographic Coverage & Phased Onboarding

We formally request digital cadastral vector datasets according to the following phased rollout:

### Phase I: Representative Pilot Districts (Agricultural Benchmark Baselines)
1. **Ranga Reddy District** (LGD: `512`): Agricultural revenue mandals including Ibrahimpatnam, Chevella, Shamshabad, Maheshwaram, Moinabad, Yacharam.
2. **Siddipet District** (LGD: `699`): Agricultural mandals including Siddipet Rural, Gajwel, Chinnakodur, Mulug, Wargal, Jagdevpur.
3. **Medak District** (LGD: `509`): Mandals including Medak, Narsapur, Tupran, Ramayampet, Chegunta.
4. **Karimnagar District** (LGD: `506`): Mandals including Karimnagar Rural, Huzurabad, Choppadandi, Manakondur, Jammikunta.
5. **Nalgonda District** (LGD: `510`): Mandals including Miryalaguda, Devarakonda, Nakrekal, Nalgonda, Kanagal.

### Phase II: Statewide Rollout
- Complete coverage across all **33 districts**, **589/612 notified mandals**, and **10,891 revenue villages** of Telangana as vectorized cadastral datasets become verified under TGRAC / Bhu Bharati digital land surveys.

---

## 3. Required Data Layers, Geometry Specifications & Coordinate Reference System

| Spatial Specification | Required Standard | Notes |
| :--- | :--- | :--- |
| **Data Format** | OGC GeoPackage (`.gpkg`), GeoJSON (`.geojson`), or ESRI Shapefile (`.shp`) | Industry standard vector formats compatible with PostGIS / GDAL. |
| **Geometry Type** | Validated Closed Polygons / MultiPolygons | Validated per OGC SFS (`ST_IsValid`, `ST_IsSimple`, closed rings). |
| **Native Coordinate System** | `EPSG:4326` (WGS 84 geographic latitude/longitude) or `EPSG:32644` (WGS 84 / UTM Zone 44N projected) | Projection metadata (`.prj` or GeoPackage spatial_ref_sys) must be explicitly defined. |
| **Geometric Precision** | Standard DGPS/ETS/ortho-rectified survey precision | Survey stones / Field Measurement Book (FMB) parcel outlines. |
| **Scale / Resolution** | Cadastral scale (1:1,000 to 1:5,000) or 30 cm ortho-satellite digitizations | Matching TGRAC `Bhunaksha_Cadastral` standards. |

---

## 4. Requisite Attribute Schema (Non-PII Technical Requirements)

To protect individual farmer privacy while enabling precise agricultural monitoring, **no personal identification information (PII) such as Aadhaar numbers, phone numbers, or residential addresses is requested**. 

The requisition is strictly limited to land parcel spatial attributes:

| Field Name | Type | Description | Sample Value |
| :--- | :--- | :--- | :--- |
| `DIST_NAME` / `DIST_LGD` | String / Integer | Official District Name and national LGD code | `"Ranga Reddy"` / `512` |
| `MANDAL_NAME` / `MANDAL_LGD` | String / Integer | Official Revenue Mandal Name and LGD code | `"Ibrahimpatnam"` / `6319` |
| `VILL_NAME` / `VILL_LGD` | String / Integer | Official Revenue Village Name and Census/LGD code | `"Ibrahimpatnam"` / `574123` |
| `SURVEY_NO` | String (VARCHAR 50) | Official primary survey number (preserving text strings) | `"123"` |
| `SUB_DIV_NO` | String (VARCHAR 50) | Official subdivision indicator (preserving slashes & letters) | `"2"`, `"2A"`, `"A"`, `"1/A"` |
| `TOTAL_EXTENT` | Numeric | Legal recorded land parcel area in Acres and Guntas | `2.20` (2 Acres 20 Guntas) |
| `AREA_SQM` | Numeric | Geodesic polygon area in square meters | `10117.14` |
| `LAND_CLASS` | String | Agricultural classification | `"Wet"`, `"Dry"`, `"Patta"` |
| `SURVEY_DATE` | Date (YYYY-MM-DD) | Date of survey, FMB digitization, or DLS revision | `"2024-03-15"` |
| `DATA_SOURCE` | String | Source lineage indicator | `"TGRAC / CCLA Bhu-Naksha"` |

---

## 5. Proposed PostGIS Storage, Satellite Processing & NDVI Workflow

```
[ Authorized TGRAC GIS Delivery ]
        │  (Secure Verification & Geodesic Validation)
        ▼
   `scripts/import_cadastral_data.py`
        ├── Coordinate transformation to EPSG:4326
        ├── Topological validation (ST_IsValid, ST_MakeValid, winding checks)
        ├── Geodesic area calculation (acres, hectares, square meters)
        └── Duplicate detection & lineage timestamping
        │
        ▼
[ PostgreSQL / PostGIS Spatial Database (Encrypted at Rest) ]
        ├── Table: `telangana_cadastral_parcels` (Spatial GiST Index on `geom`)
        └── Audit log: `cadastral_data_sources`
        │
        ▼
[ Server-Side Google Earth Engine Pipeline ]
        ├── Sentinel-2 SR Harmonized (`COPERNICUS/S2_SR_HARMONIZED`)
        ├── Pixel-level cloud/shadow mask via Scene Classification Layer (SCL)
        ├── NDVI Computation: (B8 - B4) / (B8 + B4) clipped strictly to parcel polygon
        └── Normalized Score: ((NDVI + 1) / 2) * 100 with farmer interpretation guidance
        │
        ▼
[ Citizen & Farmer Web Interface ]
        ├── Dynamic Leaflet boundary rendering with signed, transient map tiles
        └── Zero client-side exposure of service-account credentials or raw GIS vectors
```

---

## 6. Permitted Storage, Processing, Display & Redistribution Undertakings

The TS-CropWatch project team explicitly provides the following regulatory and legal undertakings:

1. **Non-Redistribution of Raw Spatial Geometries:**
   - Raw GIS files (Shapefiles, GeoPackages, GeoJSONs) provided by TGRAC will reside strictly on secure backend servers and encrypted PostgreSQL databases.
   - The web platform **will not provide bulk download endpoints, raw shapefile exports, or vector dumps** to external users or third parties.
2. **Privacy and Non-PII Guarantee:**
   - TS-CropWatch monitors agricultural vegetation indices only. It does not integrate, store, or display individual ownership names (*Pattadar* names), financial liabilities, encumbrance details, or Aadhaar numbers.
3. **Controlled Map Tile Display:**
   - Web browser mapping displays the parcel boundary for the authenticated user and renders satellite imagery via signed, transient tile tokens.
4. **Non-Commercial Public Service:**
   - The platform is deployed exclusively for agricultural monitoring, drought assessment, crop progress tracking, and farmer decision support. It will not be commercialized or licensed to private data brokers.
5. **Attribution and Lineage Notice:**
   - Every parcel display and metadata card will prominently attribute the spatial boundary to:  
     `"Cadastral Spatial Data © Government of Telangana – Telangana Geospatial Applications Centre (TGRAC) / CCLA Bhu Bharati"`.

---

## 7. Administrative Requisition Formalities

We request TGRAC and CCLA to kindly advise on:
1. The execution of a formal **Data Sharing Agreement (DSA)** or Memorandum of Understanding (MoU) under T-SDI guidelines.
2. The nodal technical officer designated for spatial data handover or authorized access to TGRAC enterprise GIS REST feature endpoints.
3. Any statutory administrative cost or data transfer protocol required by the Planning Department.

**Submitted on behalf of TS-CropWatch Project Team**  
*Project Director & Chief Geospatial Architect*  
*Telangana Agricultural Satellite Monitoring Initiative*  
*Hyderabad, Telangana*  

*(Note: This formal requisition document represents an official application proposal. Transmission and execution of this document do not imply that official data has been obtained until formal government delivery and verification have been completed).*
