# Official Cadastral Data Request – Ranga Reddy Six‑Mandal Pilot

**To:** Revenue Department – Cadastral Survey Division, Government of Telangana
**From:** TS‑CropWatch Project Team (Research & Development)
**Date:** <INSERT TODAY'S DATE>

## Subject
Request for official cadastral parcel dataset (GeoJSON) covering the six pilot mandals in Ranga Reddy district.

## Mandals Requested
| Mandal |
|--------|
| Ibrahimpatnam |
| Chevella |
| Shamshabad |
| Maheswaram |
| Moinabad |
| Yacharam |

## Data Elements Required
| Field | Description |
|-------|-------------|
| `OBJECTID_12` | Internal parcel identifier (unique per feature). |
| `DIST_NAME` | District name – should be *Ranga Reddy*. |
| `MANDAL_NAME` | Mandal name (as listed above). |
| `VILL_NAME` | Village name. |
| `Parcel_num` / `SURVEY_NO` | Official survey number (as recorded in land records). |
| `Subdiv_id` | Sub‑division identifier (if applicable). |
| `Owner_name` | Current landowner (if public). |
| `Land_use` | Current land‑use classification. |
| `Acres` | Parcel area (in acres). |
| `geometry` | Polygon geometry of the parcel. |

## Format & CRS
- **Delivery format:** GeoJSON (or ESRI JSON) with **EPSG:4326** coordinates.
- **CRS definition:** Must be explicitly indicated in the GeoJSON `crs` member or documented in an accompanying metadata file.

## Intended Use & Permissions
- Internal research and development of the TS‑CropWatch crop‑monitoring platform.
- Storage on secure project servers for validation and analytics.
- Generation of derived NDVI raster products for internal, non‑commercial research.
- No external redistribution without further explicit permission.

## Request for Licence / Agreement
Please provide a **Cadastral Copy Licence Agreement (CCLA)** or any equivalent legal instrument that:
1. Grants the above usage rights.
2. Specifies any attribution or citation requirements.
3. Confirms that the dataset may be stored and processed on secure project infrastructure.

## Contact
- **Project Lead:** <NAME>
- **Email:** <EMAIL>
- **Phone:** <PHONE>

We appreciate your assistance and look forward to a prompt response.

---
*Prepared by the TS‑CropWatch team on 2026‑11‑11.*