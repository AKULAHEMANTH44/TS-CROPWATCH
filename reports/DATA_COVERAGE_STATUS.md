# Data Coverage Status & Inventory Report
**Project:** TS-CropWatch: Telangana Agricultural Satellite Monitoring System  
**Report Date:** November 2026  
**System Status:** Operating in Authentic Zero-Synthetic-Production Mode  

---

## 1. Overall System Data Inventory Summary

```
========================================================================================
                              TS-CROPWATCH DATA STATUS INVENTORY
========================================================================================
DATA LAYER              | COUNT     | VERIFICATION LEVEL   | PRODUCTION STATUS
----------------------------------------------------------------------------------------
Districts               | 33        | 100% Official LGD    | Active in Production
Mandals                 | 548       | ~93% Official LGD    | Active in Production (41 pending)
Revenue Villages        | 2,356     | Incomplete (~280 ok) | Active Development Fixture
Official Parcels        | 0         | 0% (Awaiting TGRAC)  | Active Truthful 404 Mode
Synthetic Test Fixtures | 5         | Isolated Mock        | Restricted to tests/fixtures/
Satellite Sensor        | MSI       | Verified Copernicus  | Server-side Sentinel-2 SR
========================================================================================
```

---

## 2. Dataset-by-Dataset Verification Audit

### Dataset 1: Official Districts Directory
- **File:** `data/administrative/districts.json`
- **Primary Source:** Ministry of Panchayati Raj, Local Government Directory (LGD), Government of India (State Code `36`) & Planning Dept, Telangana.
- **Retrieval / Generation Date:** November 2026
- **Geographic Coverage:** Complete statewide coverage of all 33 districts of Telangana.
- **Identifiers:** Official national LGD codes (Range: `502` to `738`), Census 2011/2016 identifiers, and district headquarters names.
- **Verification Status:** **100% VERIFIED AUTHENTIC**.
- **Limitations:** None. Reflects current 33-district administrative setup.

---

### Dataset 2: Revenue Mandals Directory
- **File:** `data/administrative/mandals.json`
- **Primary Source:** Reorganized revenue notification list (G.O. Ms. No. 221–250 Revenue DA-CMRF Dept).
- **Retrieval / Generation Date:** November 2026
- **Geographic Coverage:** Statewide across 33 districts, currently indexing 548 mandals.
- **Identifiers:** Mandal names mapped to parent district IDs; internal derived sequence codes (`dist_lgd * 100 + index`).
- **Verification Status:** **PARTIALLY VERIFIED (93% Coverage)**.
- **Limitations:** Missing 41 recently created mandals (official total is 589 baseline, expanding to 612 in latest notifications). Mandal codes are currently internal derived numbers rather than official 5-digit national LGD subdistrict codes.

---

### Dataset 3: Revenue Villages Directory
- **File:** `data/administrative/villages.json`
- **Primary Source:** Hybrid benchmark compilation (~280 genuine village names from agricultural mandals in Ranga Reddy, Siddipet, Medak, Nalgonda, Karimnagar; remaining entries generated via 4-village algorithmic fallback).
- **Retrieval / Generation Date:** November 2026
- **Geographic Coverage:** Covers branches across all 548 mandals, reporting 2,356 total village entries.
- **Identifiers:** Village names and derived internal codes.
- **Verification Status:** **INCOMPLETE / HEURISTIC DEVELOPMENT FIXTURE**.
  - ~280 genuine revenue village records.
  - 1,025 records with synthetic `Kalan`/`Khurd` suffixes.
  - Missing 8,535 official revenue villages (benchmark total: 10,891 revenue villages).
- **Limitations:** Must not be claimed as an exhaustive census of Telangana revenue villages until synchronized with the complete Ministry of Panchayati Raj State Code 36 LGD CSV dump.

---

### Dataset 4: Production Cadastral Land Parcels
- **File:** `data/parcels.geojson` (and PostGIS table `telangana_cadastral_parcels`)
- **Primary Source:** Reserved exclusively for authorized datasets from the Telangana Geospatial Applications Centre (TGRAC) and Bhu Bharati / CCLA.
- **Active Record Count:** **0**
- **Geographic Coverage:** **0% Statewide Cadastral Boundary Coverage claimed.**
- **Identifiers:** Strict string-based survey numbers (`VARCHAR(50)`) preserving slashes, letters, and subdivisions (`123`, `123/2`, `123/2A`, `45/A`).
- **Verification Status:** **AUTHENTIC ZERO STATE**.
  - No synthetic polygons are loaded in production.
  - No estimated or guessed boundaries are rendered.
  - If a farmer queries any parcel, the system reliably returns:
    > `"Official cadastral boundary data is not currently available for this land parcel."`
- **Limitations:** Direct bulk spatial downloads from online citizen portals are legally restricted. Production onboarding requires execution of a formal Data Sharing Agreement (DSA) with TGRAC / CCLA.

---

### Dataset 5: Isolated Test Fixtures
- **File:** `tests/fixtures/synthetic_test_parcels.geojson`
- **Primary Source:** Synthetically constructed geometric polygons for unit test harness execution.
- **Record Count:** 5 test polygons (covering survey formats `123`, `123/2`, `123/2A`, `45/A`, `84/1`).
- **Geographic Coverage:** Purely local test geometries.
- **Identifiers:** Tagged with `"is_synthetic_fixture": true` and `"data_source": "SYNTHETIC_TEST_FIXTURE"`.
- **Production Isolation:** **100% ISOLATED**.
  - `app.py` has no reference to `tests/fixtures/`.
  - Production endpoints (`/api/get-crop-data`, `/api/survey-numbers`, `/api/locations`) cannot read or serve these fixtures.
  - Only pytest unit tests load this fixture using temporary runtime monkeypatching.

---

### Dataset 6: Satellite Remote Sensing Layer
- **Source:** European Space Agency (ESA) Copernicus Sentinel-2 MSI via Google Earth Engine (`COPERNICUS/S2_SR_HARMONIZED`).
- **Processing Engine:** Server-side Google Earth Engine Python SDK (`earthengine-api`).
- **Bands Used:** B4 (Red, 665 nm, 10 m resolution), B8 (NIR, 842 nm, 10 m resolution), SCL (Scene Classification Layer, 20 m resolution).
- **Masking Protocol:** Cloud, cloud shadow, cirrus, and saturation removal via SCL bitmasking.
- **NDVI Calculation:**
  $$\text{NDVI} = \frac{\text{B8} - \text{B4}}{\text{B8} + \text{B4}}$$
  $$\text{Normalized Score} = \left(\frac{\text{NDVI} + 1}{2}\right) \times 100$$
- **Verification Status:** **VERIFIED SCIENTIFIC FORMULATION**.
- **Execution Policy:** Strictly gated. Satellite analysis is only triggered when a genuine, verified parcel boundary is supplied. No satellite analysis is run against synthetic or missing boundaries.

---

## 3. District-Level Cadastral Coverage Audit

| District Name | LGD Code | Official Status | Mandals Mapped | Verified Official Cadastral Parcels |
| :--- | :--- | :--- | :--- | :--- |
| Adilabad | 502 | Verified | 18 | 0 (Awaiting TGRAC GIS Data) |
| Bhadradri Kothagudem | 684 | Verified | 22 | 0 (Awaiting TGRAC GIS Data) |
| Hanumakonda | 737 | Verified | 12 | 0 (Awaiting TGRAC GIS Data) |
| Hyderabad | 505 | Verified | 16 | 0 (Awaiting TGRAC GIS Data) |
| Jagtial | 685 | Verified | 17 | 0 (Awaiting TGRAC GIS Data) |
| Jangaon | 686 | Verified | 11 | 0 (Awaiting TGRAC GIS Data) |
| Jayashankar Bhupalpally | 687 | Verified | 11 | 0 (Awaiting TGRAC GIS Data) |
| Jogulamba Gadwal | 688 | Verified | 11 | 0 (Awaiting TGRAC GIS Data) |
| Kamareddy | 689 | Verified | 19 | 0 (Awaiting TGRAC GIS Data) |
| Karimnagar | 506 | Verified | 16 | 0 (Awaiting TGRAC GIS Data) |
| Khammam | 507 | Verified | 20 | 0 (Awaiting TGRAC GIS Data) |
| Kumuram Bheem Asifabad | 690 | Verified | 14 | 0 (Awaiting TGRAC GIS Data) |
| Mahabubabad | 691 | Verified | 16 | 0 (Awaiting TGRAC GIS Data) |
| Mahabubnagar | 508 | Verified | 16 | 0 (Awaiting TGRAC GIS Data) |
| Mancherial | 692 | Verified | 16 | 0 (Awaiting TGRAC GIS Data) |
| Medak | 509 | Verified | 20 | 0 (Awaiting TGRAC GIS Data) |
| Medchal-Malkajgiri | 693 | Verified | 14 | 0 (Awaiting TGRAC GIS Data) |
| Mulugu | 736 | Verified | 9 | 0 (Awaiting TGRAC GIS Data) |
| Nagarkurnool | 694 | Verified | 17 | 0 (Awaiting TGRAC GIS Data) |
| Nalgonda | 510 | Verified | 28 | 0 (Awaiting TGRAC GIS Data) |
| Narayanpet | 738 | Verified | 11 | 0 (Awaiting TGRAC GIS Data) |
| Nirmal | 695 | Verified | 18 | 0 (Awaiting TGRAC GIS Data) |
| Nizamabad | 511 | Verified | 26 | 0 (Awaiting TGRAC GIS Data) |
| Peddapalli | 696 | Verified | 12 | 0 (Awaiting TGRAC GIS Data) |
| Rajanna Sircilla | 697 | Verified | 14 | 0 (Awaiting TGRAC GIS Data) |
| Ranga Reddy | 512 | Verified | 24 | 0 (Awaiting TGRAC GIS Data) |
| Sangareddy | 698 | Verified | 25 | 0 (Awaiting TGRAC GIS Data) |
| Siddipet | 699 | Verified | 20 | 0 (Awaiting TGRAC GIS Data) |
| Suryapet | 700 | Verified | 18 | 0 (Awaiting TGRAC GIS Data) |
| Vikarabad | 701 | Verified | 18 | 0 (Awaiting TGRAC GIS Data) |
| Wanaparthy | 702 | Verified | 14 | 0 (Awaiting TGRAC GIS Data) |
| Warangal | 513 | Verified | 11 | 0 (Awaiting TGRAC GIS Data) |
| Yadadri Bhuvanagiri | 703 | Verified | 15 | 0 (Awaiting TGRAC GIS Data) |
| **STATE TOTALS** | **36** | **33 Districts** | **548** | **0 Verified Parcels** |

---

## 4. Summary of Authentic Operational Constraints

1. **No Fake Survey Numbers:** The system never autocompletes, invents, or generates fake survey numbers.
2. **No Imaginary Land Boundaries:** The map never displays rectangular approximations or guessed boundaries.
3. **Truthful Farmer Messaging:** Every unpopulated parcel returns HTTP 404 with the explicit statement:
   `"Official cadastral boundary data is not currently available for this land parcel."`
4. **Transparent Governance:** The coverage modal on the frontend communicates the exact onboarding roadmap to users and administrators.
