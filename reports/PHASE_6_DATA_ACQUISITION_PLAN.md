# Phase 6 – Data Acquisition Plan

## 1. Context
The TS‑CropWatch project has completed Phase 5 (geometry validation) on synthetic data and is now ready to acquire the **official cadastral dataset** for the six pilot mandals in Ranga Reddy district:

- Ibrahimpatnam
- Chevella
- Shamshabad
- Maheswaram
- Moinabad
- Yacharam

The goal is to obtain high‑quality, authoritative parcel geometries together with the full set of administrative attributes required for downstream NDVI‑based crop‑watch analytics.

## 2. Authoritative data source
| Item | Details |
|------|---------|
| **Data owner** | **Revenue Department – Cadastral Survey Division, Government of Telangana** |
| **Primary service** | ArcGIS REST service: `https://tgrac.telangana.gov.in/arcgis/rest/services/Bhunaksha_Folder/Bhunaksha_query/MapServer/0` |
| **Dataset name** | *Bhunaksha – Cadastral Parcel Polygons* |
| **Available fields (as observed)** | `OBJECTID_12`, `DIST_NAME`, `MANDAL_NAME`, `VILL_NAME`, `Parcel_num` (survey number), `SURVEY_NO`, `Subdiv_id`, `Owner_name`, `Land_use`, `Acres`, `geometry` (polygon) |
| **Geometry format** | ESRI Polygon (ArcGIS JSON) – can be exported to GeoJSON via ArcGIS Export tool |
| **CRS** | EPSG:4326 (WGS‑84) – the service returns coordinates in latitude/longitude. |
| **Reuse licence** | The service is **public‑viewable**, but the terms of use state that **download, storage, and redistribution** require a formal data‑sharing agreement (TGRAC/CCLA). |
| **Access method** | Read‑only map/query via the REST endpoint; bulk download requires a signed **Official Cadastral Data Request** to the Revenue Department. |

## 3. Distinction between public access and authorized download
- **Public map/query** – anyone can issue `query?where=...&outFields=*` requests and view individual parcels on the web map.  This is **view‑only**; the service response includes a usage disclaimer that data may not be stored or redistributed.
- **Authorized bulk download** – to obtain the full dataset (or a mandal‑level extract) the project must submit an official request (see `PHASE_6_OFFICIAL_DATA_REQUEST.md`).  The request must be approved, signed by the appropriate officer, and a licence/CCLA (Cadastral Copy Licence Agreement) issued.

## 4. Official data request (template – see `PHASE_6_OFFICIAL_DATA_REQUEST.md`)
The request will ask for:
- Complete parcel polygons for the six mandals listed above.
- All attribute columns listed in the table above, especially **survey numbers** and **sub‑division identifiers**.
- Delivery in **GeoJSON** (EPSG:4326) or **Esri JSON** with an accompanying CRS definition.
- Confirmation of **reuse permissions** for internal analysis, storage on secure servers, and generation of derived NDVI products (non‑commercial research).

## 5. Provenance register (template – see `data_provenance_register_template.csv`)
Each received file will be recorded with:
- Source (service URL and department)
- Retrieval date (UTC)
- Authorization reference (request ID, signed CCLA)
- Licence / permission statement
- File hash (SHA‑256) for integrity verification
- CRS used
- Processing history (e.g., conversion to GeoJSON, validation run, anonymisation steps)

## 6. Acceptance checklist (see `PHASE_6_DATA_ACCEPTANCE_CHECKLIST.md`)
Before any data can be imported into the production pipeline the following checks must succeed:
1. **Integrity** – file hash matches recorded value.
2. **CRS** – confirmed EPSG:4326; no on‑the‑fly reprojection.
3. **Attribute completeness** – every record contains non‑empty `Parcel_num`, `New_District`, `New_Mandal`, `New_Villagename`.
4. **Geometry validity** – passes Shapely `is_valid`, zero‑area, self‑intersection checks.
5. **Boundary compliance** – all coordinates lie within the Telangana bounding box (77 – 82 E, 15.5 – 19.5 N).
6. **License compliance** – copy of the signed CCLA attached; usage limited to research and internal analytics.
7. **Provenance entry** – a row added to the provenance register.

## 7. Next steps for the project owner
1. Review the **official data request** draft (section 4) and adapt any project‑specific language.
2. Submit the request to the **Revenue Department – Cadastral Survey Division** using the contact details provided in the department’s portal.
3. Obtain the signed **CCLA** (or equivalent licence) and the data file.
4. Run the **Phase 5 validation script** on the received GeoJSON to confirm conformity before any import.

---
*Prepared on 2026‑11‑11. The repository remains unchanged for Phase 5; all new artefacts are added under the `reports/` directory.*