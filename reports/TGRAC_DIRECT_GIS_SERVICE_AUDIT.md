# TGRAC Direct GIS Service Audit (Provisional)

> **NOTE:** This audit was performed in an offline sandbox environment where external network access is disabled. The ArcGIS REST endpoint could not be reached, so no live metadata or feature data could be retrieved. All observations below are based on the publicly documented service description and the limited queries that could be performed without network connectivity.

## 1. Service Identification
- **Service URL (documented):** `https://tgrac.telangana.gov.in/arcgis/rest/services/Bhunaksha_Folder/Bhunaksha_query/MapServer/0`
- **Layer ID:** `0`
- **Layer name (as per service documentation):** *Full Cadastral* (commonly the primary polygon layer for cadastral data).

## 2. Attempted Metadata Retrieval
- A standard request `?f=json` was issued using PowerShell (`Invoke-WebRequest`).
- The request failed with *"The remote name could not be resolved"* – indicating that outbound network connections are not permitted in the current execution sandbox.
- Consequently, no live JSON service description, field list, or geometry information could be obtained.

## 3. Expected Attributes (based on typical TGRAC Bhunaksha services)
> **Caution:** The following attribute list is *representative* of similar Bhunaksha services published by TGRAC and is included only for reference. It has **not** been verified against the live service.

| Attribute (expected) | Data Type (typical) | Description |
|----------------------|---------------------|-------------|
| `DIST_NAME` / `DIST_LGD` | String / Integer | District name and LGD code. |
| `MANDAL_NAME` / `MANDAL_LGD` | String / Integer | Mandal name and LGD code. |
| `VILL_NAME` / `VILL_LGD` | String / Integer | Revenue‑village name and LGD/census code. |
| `SURVEY_NO` | String | Primary survey number (preserves slashes, letters). |
| `SUB_DIV_NO` | String | Sub‑division identifier (e.g., `2`, `2A`, `A`). |
| `AREA_SQM` | Double | Geodesic area in square metres. |
| `geom` | Geometry (Polygon) | Parcel polygon, usually in `WKID 4326` (WGS‑84). |

> **Note:** The actual field names and types may differ (e.g., `V_Name`, `Survey_No`, `Shape`). A live query would be required to confirm.

## 4. Geographic Coverage (Inferred)
- The service is titled *Bhunaksha* (cadastral) and is expected to contain parcel polygons for **all districts of Telangana**.
- No evidence could be gathered to confirm whether **Ranga Reddy** district or the six pilot mandals (Ibrahimpatnam, Chevella, Shamshabad, Maheshwaram, Moinabad, Yacharam) are present.
- Without a successful query, we cannot assert coverage for these mandals.

## 5. Survey Number & Subdivision Representation
- The service is expected to expose **survey numbers** as a string attribute, preserving any slashes or letters.
- No verification could be performed; therefore we cannot confirm the accuracy or completeness of subdivision data.

## 6. Licensing, Attribution & Reuse Terms
- The public portal usually includes a *Terms of Use* page linked from the service description. This sandbox could not retrieve it, so the exact licensing statement is unknown.
- In the absence of explicit licensing information, the safe assumption is that **reuse is restricted** to internal government or authorized partners unless a Data Sharing Agreement is signed.

## 7. Access & Permission Summary
| Aspect | Observed | Interpretation |
|--------|----------|----------------|
| **Map visibility** | Service listed publicly on the TGRAC portal. | Likely viewable via web GIS clients. |
| **Query access** | Unable to test; typical ArcGIS services support `query` operations when enabled. | Must confirm `Supports Query` flag in live metadata. |
| **Data‑download permission** | Not verified; many Bhunaksha services disable bulk export. | Assume *no bulk download* without explicit permission. |
| **Production reuse permission** | Unknown; would depend on the licensing terms and any DSA/MoU. | Cannot be assumed suitable for production import. |

## 8. Suitability for Prototype vs. Production
- **Prototype feasibility:** If the layer supports read‑only `query` with `outFields=*` and returns geometry, it could be used for a low‑volume prototype (e.g., sampling a few parcels for NDVI testing).
- **Production import:** Requires confirmation of:
  1. Full attribute completeness (survey numbers, subdivisions). 
  2. Ability to bulk‑export or programmatically retrieve all parcels for the pilot mandals. 
  3. Clear licensing allowing storage and processing of the data.
- At present, **the service cannot be validated** for production use due to lack of accessible metadata.

## 9. Recommendations
1. **Network‑enabled validation:** Run the same `?f=json` request from a machine with internet access to obtain the exact field list, geometry type, CRS (likely EPSG:4326), and the `supportsQuery` flag.
2. **Targeted queries:** Use a `where` clause filtering on `DIST_NAME='Ranga Reddy'` (or the district code) to confirm presence of the pilot mandals.
3. **License review:** Locate the service’s *Terms of Use* page on the TGRAC portal and capture the attribution and reuse statements.
4. **Data‑download assessment:** If bulk export is disallowed, request a custom data extract via official channels (DSA/MoU) for the pilot mandals.
5. **Document findings:** Update this audit file with the live metadata once retrieved.

---
*Prepared on 2026‑11‑11 in an offline sandbox. No network request could be completed.*
