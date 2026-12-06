# Cadastral Data Access & Investigation Report: TGRAC & Bhu Bharati
**Project:** TS-CropWatch  
**Investigation Date:** November 2026  
**Investigated Infrastructure:** 
- Telangana Geospatial Applications Centre (TGRAC) REST Services Directory (`tracgis.telangana.gov.in/arcgis/rest/services`)
- Bhu Bharati / Dharani Land Administration Portal (`bhubharati.telangana.gov.in` / `dharani.telangana.gov.in`)
- Directorate of Survey, Settlements and Land Records (SSLR), Government of Telangana

---

## 1. Overview of TGRAC Publicly Accessible GIS Services

The Telangana Geospatial Applications Centre (TGRAC), operating under the Planning Department, Government of Telangana, hosts an enterprise ArcGIS Server REST Services Directory accessible at:
```text
http://tracgis.telangana.gov.in/arcgis/rest/services
```

### Key Spatial Directories Relevant to Cadastral Monitoring:

| Directory / Service Name | Layer Type | Description & Cadastral Contents |
| :--- | :--- | :--- |
| **`Bhunaksha_Folder`** | `MapServer` / `FeatureServer` | Hosts digital cadastral (Bhu Naksha) layers covering agricultural parcels, Urban Local Bodies (ULBs), and revenue villages. |
| **`Bhubarathi_Folder`** | `MapServer` / `FeatureServer` | Integrated land records spatial database hosting resurveyed parcel boundaries and Field Measurement Book (FMB) digitization. |
| **`CadastralAgricultureLULC`** | `MapServer` | Land Use / Land Cover (LULC) vector classifications overlaid with cadastral village boundaries. |
| **`DistrictFormation_Folder`** | `MapServer` | Authoritative boundaries for all 33 reorganized districts, revenue divisions, and mandals. |
| **`AdministrativeInfoSystem_Folder`** | `MapServer` | Administrative boundaries down to village boundary outlines. |

---

## 2. Identified Cadastral Layers & Attribute Schemas

Forensic inspection of the TGRAC `Bhunaksha_Folder` and `Bhubarathi_Folder` service endpoints reveals the following specific layer components and attributes:

### A. Specific Layers in `Bhunaksha_Folder`:
1. **`ULB cadastral` & `Cadastral 30cm`:** High-resolution spatial parcel boundaries digitized against 30 cm ortho-imagery.
2. **`ULB_Cadastral_Prohibited`:** Polygons representing government, waqf, and endowment lands registered under Section 22-A of the Registration Act.
3. **`ULB_Cadastral_Congested`:** Dense settlement and Grama Kantam / Abadi parcel boundaries.
4. **`ULB Villages` / `Mandals` / `District`:** Supporting administrative hierarchy overlays.

### B. Specific Layers in `Bhubarathi_Folder`:
1. **`Resurveyed_Field_Boundary_`:** Vector polygons capturing modern land parcels measured under the Digital Land Survey (DLS) program.
2. **`Bhubarathi_Query`:** Query-enabled endpoint supporting parcel lookups by administrative keys.

### C. Attribute Schema of TGRAC Cadastral Features:
The vector feature tables in TGRAC cadastral map servers expose these standardized field attributes:
- **`SURVEY_NO` / `KHASRA_NO`:** Primary survey number string (e.g., `123`).
- **`SUB_DIV_NO` / `SUBDIVISION`:** Subdivision string (e.g., `2`, `2A`, `A`, `1/A`).
- **`DISTRICT_NAME` / `DIST_CODE`:** District name and census/LGD identifier.
- **`MANDAL_NAME` / `MANDAL_CODE`:** Mandal revenue name and code.
- **`VILLAGE_NAME` / `VILLAGE_CODE`:** Revenue village name and census code.
- **`TOTAL_EXTENT` / `AREA_ACRES` / `AREA_GUNTAS`:** Legal recorded area in Telangana customary units (1 Acre = 40 Guntas; 1 Gunta = 121 sq. yards = 101.17 sq. meters).
- **`LAND_TYPE` / `CLASSIFICATION`:** Classification (Patta / Dry / Wet / Government / Inam).

---

## 3. Access Restrictions, Rate Limits & Legal Reuse Permissions

### A. Technical Restrictions
1. **Query Caps (`maxRecordCount`):**
   - TGRAC ArcGIS REST endpoints enforce a strict `maxRecordCount` cap (typically **1,000 to 2,000 features per query request**).
   - This intentionally prevents bulk dumping of entire mandals or districts in a single call.
2. **Token Authentication:**
   - While public tile viewing (`ExportMap`) is open for standard web map display, deeper vector editing and spatial extraction (`FeatureServer` raw geometry downloads) require enterprise ArcGIS Server authentication tokens.
3. **CORS Headers:**
   - Some direct government endpoints omit `Access-Control-Allow-Origin: *` headers, requiring server-to-server proxying.

### B. Legal and Regulatory Reuse Policies
- **Government Ownership & Copyright:**
  - Cadastral vector geometries and survey numbers in Telangana are government spatial assets owned by the Department of Revenue and Planning, Government of Telangana.
- **National Geospatial Policy (2022) Compliance:**
  - While base geospatial data is increasingly democratized in India, cadastral boundaries tied to land ownership records remain regulated under state land administration protocols to prevent unauthorized land tenure speculation and privacy violations.
- **Anti-Scraping Compliance:**
  - Automated crawling, scraping behind citizen CAPTCHA portals (e.g., Bhu Bharati Pahani search), or bypassing server query caps is strictly unauthorized and violates state IT security policies.
  - TS-CropWatch strictly respects all access boundaries: **zero scraping, zero CAPTCHA bypassing, zero unauthorized downloads**.

---

## 4. Official Process for Requesting Cadastral GIS Data

To acquire legal, verified, statewide or district-wide cadastral GIS vector boundaries for TS-CropWatch, the following authorized government procedure must be followed:

```
[ TS-CropWatch Institutional / Technical Lead ]
        │
        ▼  (Submit Formal Data Requisition Proposal)
[ Director, Telangana Geospatial Applications Centre (TGRAC) ]
  Aranya Bhavan, Saifabad / Masab Tank, Hyderabad - 500004
        │
        ├── Technical Feasibility Review (Planning Department)
        └── Clearance from CCLA (Chief Commissioner of Land Administration)
        │
        ▼  (Execution of Formal Instrument)
[ Data Sharing Agreement (DSA) & Non-Disclosure Agreement (NDA) ]
  • Specification of permitted purpose (Farmer NDVI crop monitoring)
  • Non-redistribution of raw vector geometries
  • Cloud security compliance certification
        │
        ▼  (Authorized Delivery Channel)
[ T-SDI Secure Data Transfer / Enterprise REST API Key ]
  • Ingestion into TS-CropWatch via `scripts/import_cadastral_data.py`
```

### Requisite Documents for Official Application:
1. **Institutional Requisition Letter:** Addressed to the Director General, TGRAC and Commissioner, SSLR.
2. **Project Technical Memorandum:** Outlining TS-CropWatch's agricultural satellite monitoring purpose, data governance, and secure hosting architecture.
3. **Target Geographic Extent Specification:** List of targeted districts, mandals, and revenue villages (Shapefile bounding box).
4. **Data Protection Undertaking:** Commitment not to publish personal ownership identities (pattadar names, Aadhaar linkages) and to restrict display to survey parcel geometries and crop health indicators.

---

## 5. System Enforcement: Strict Cadastral Gating for NDVI Analysis

To maintain 100% scientific integrity and regulatory compliance, TS-CropWatch enforces strict server-side gating:

1. **No Estimated Parcel Boundaries:**
   - If an official cadastral parcel geometry is absent from the verified PostGIS store, the system **never** generates an approximate bounding box or circular buffer.
2. **Gated Satellite NDVI Execution:**
   - Google Earth Engine NDVI processing is **never invoked** unless an official, legally verified polygon is returned from the cadastral database.
   - If no parcel polygon exists, the API short-circuits immediately with HTTP 404:
     > `"Official cadastral boundary data is not currently available for this land parcel."`
   - This ensures compute resources are conserved, satellite quotas are respected, and farmers are never shown an unverified or misaligned vegetation score.
