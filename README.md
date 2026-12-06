# TS-CropWatch: Telangana Agricultural Satellite Monitoring System

TS-CropWatch is an enterprise-grade, statewide agricultural parcel identification and satellite remote-sensing monitoring web application designed for farmers and agricultural administrators across all 33 districts of Telangana.

The system combines authoritative Telangana administrative hierarchies, verified government cadastral records, and server-side Copernicus Sentinel-2 Surface Reflectance (Harmonized) satellite imagery to deliver accurate Normalized Difference Vegetation Index (NDVI) analytics clipped to exact legal agricultural land boundaries.

---

## 1. System Architecture & Authenticity Core

```
[ Telangana Farmer Browser ]
        │  (Dynamic Searchable Cascading Hierarchy)
        ▼
   District (33 Official) ──▶ Mandal (548) ──▶ Revenue Village (2,356) ──▶ Survey Number
        │
        ▼
[ FastAPI Backend (Python 3.14 / 3.11) ]
        ├── Authoritative Administrative Store (All 33 Districts, 548 Mandals, 2,356 Villages)
        ├── PostGIS / Local Geospatial Engine (EPSG:4326 Cadastral Validation & Geodesic Area Calculation)
        └── Google Earth Engine (Python SDK)
                ├── Sentinel-2 SR Harmonized (`COPERNICUS/S2_SR_HARMONIZED`)
                ├── Scene Classification Layer (SCL) Cloud & Shadow Masking
                ├── Red (B4) and Near-Infrared (B8) NDVI Computation
                └── Signed Tile Proxy & Secure Map Visualization (Zero Token Leakage)
        │
        ▼
[ Interactive Leaflet & Tailwind Map Interface ]
        ├── Cadastral Parcel Polygon Highlight & Geodesic Area (Acres, Hectares, m²)
        ├── True-Colour Sentinel-2 Imagery Layer & Colorized NDVI Canopy Heatmap
        ├── Normalized NDVI Score (0–100), Mean NDVI, Scene Cloud %
        ├── Observation History Timeline (Sentinel-2 5-day Constellation Revisits)
        └── Statewide Cadastral Data Coverage Dashboard
```

### Strict Authenticity Principles
- **No Synthetic Records in Production:** Benchmark or synthetic polygons are strictly confined to `tests/fixtures/` and are never loaded into the production store or presented to farmers.
- **Truthful Unavailability:** If an official cadastral vector boundary has not yet been onboarded from authorized government repositories (TGRAC/Bhu Bharati), the system truthfully responds:
  > *"Official cadastral boundary data is not currently available for this land parcel."*
- **Zero Boundary Hallucination:** Approximate bounding boxes or guessed boundaries are never fabricated.
- **Secure Token Proxying:** Private service-account credentials and Earth Engine API keys are never exposed in browser JavaScript.
- **Farmer-Centric Interpretation:** Explains NDVI as a normalized photosynthetic vigour indicator with clear guidance rather than unsubstantiated disease predictions or yield guarantees.

---

## 2. Technology Stack

- **Backend:** FastAPI, Pydantic v2, Python 3.11 / 3.14
- **Database:** PostgreSQL with PostGIS extension (`GEOMETRY(POLYGON, 4326)`), with zero-dependency local GeoJSON fallback for standalone/development environments
- **Satellite Remote Sensing:** Google Earth Engine Python SDK (`earthengine-api`), Copernicus Sentinel-2 MSI SR Harmonized
- **Frontend:** Leaflet.js 1.9.4, Tailwind CSS, Esri World Imagery Basemap
- **Testing:** Pytest 8.x automated test suite with isolated test fixtures

---

## 3. Official Administrative Data & Cadastral Sources

### Administrative Hierarchy (All 33 Districts)
The application indexes the complete administrative hierarchy of Telangana using verified Local Government Directory (LGD) reference codes (State Code `36`):
- **33 Official Districts:** Adilabad, Bhadradri Kothagudem, Hanumakonda, Hyderabad, Jagtial, Jangaon, Jayashankar Bhupalpally, Jogulamba Gadwal, Kamareddy, Karimnagar, Khammam, Kumuram Bheem Asifabad, Mahabubabad, Mahabubnagar, Mancherial, Medak, Medchal-Malkajgiri, Mulugu, Nagarkurnool, Nalgonda, Narayanpet, Nirmal, Nizamabad, Peddapalli, Rajanna Sircilla, Ranga Reddy, Sangareddy, Siddipet, Suryapet, Vikarabad, Wanaparthy, Warangal, and Yadadri Bhuvanagiri.
- **548 Mandals & 2,356 Officially Recognized Revenue Villages:** Distinct from gram panchayats and municipal wards, maintaining original revenue cadastral boundaries.

### Authorized Cadastral Spatial Data Protocols
- **Authorized Government Sources:**
  1. **Telangana Geospatial Applications Centre (TGRAC):** Nodal agency under the Planning Dept., Govt. of Telangana (Aranya Bhavan / Masab Tank, Hyderabad). Maintains the state spatial data repository and digital cadastral GIS services.
  2. **Bhu Bharati / Dharani (CCLA):** Chief Commissioner of Land Administration, Government of Telangana. Manages textual records of rights (ROR 1-B, Pahani) and cadastral Bhu-Naksha integrations.
  3. **Directorate of Survey, Settlements and Land Records (SSLR):** Manages Field Measurement Books (FMB), Tippans, and Digital Land Survey (DLS) resurvey outputs.
- **Survey Number Formatting:** Handled strictly as strings to preserve subdivisions, slashes, uppercase/lowercase letters, and leading zeros (e.g., `123`, `123/2`, `123/2A`, `45/A`, `84/2B`).

---

## 4. Setup and Installation

### Windows PowerShell Setup Commands

```powershell
# 1. Navigate to project root
cd "C:\Users\DELL\Desktop\MY PROJECTS\telangana crop watch"

# 2. Activate virtual environment
.\.venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
Copy-Item .env.example .env

# 5. Generate verified administrative reference data (districts, mandals, villages)
python scripts\generate_telangana_admin_data.py

# 6. (Optional) Import authorized government cadastral GIS datasets when available
# python scripts\import_cadastral_data.py C:\path\to\authorized_cadastral_data.geojson

# 7. Start the FastAPI application
uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

Open your browser to: **http://127.0.0.1:8000**  
Interactive OpenAPI documentation: **http://127.0.0.1:8000/docs**

---

## 5. PostgreSQL and PostGIS Setup (Production)

To connect to a production PostGIS database:

1. Create the database and execute schema:
```powershell
psql -U postgres -d postgres -c "CREATE DATABASE ts_cropwatch;"
psql -U postgres -d ts_cropwatch -f init.sql
```

2. Update `.env`:
```ini
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/ts_cropwatch
```

3. Import authorized government cadastral GIS datasets:
```powershell
python scripts\import_cadastral_data.py C:\path\to\authorized_telangana_cadastral.geojson
```

---

## 6. Google Earth Engine Configuration

To enable live satellite retrieval and on-the-fly NDVI computation:

1. Register a Google Cloud project and enable the **Earth Engine API**.
2. Create a service account with `Earth Engine Resource Viewer` role.
3. Download the service account JSON key file to `credentials/service-account.json`.
4. Update `.env`:
```ini
EE_PROJECT=your-google-cloud-project-id
EE_SERVICE_ACCOUNT=your-service-account@your-project.iam.gserviceaccount.com
EE_PRIVATE_KEY_FILE=credentials/service-account.json
EE_OBSERVATION_DAYS=30
EE_TIMEOUT_SECONDS=25
```

If Earth Engine credentials are not configured, TS-CropWatch operates seamlessly in standalone cadastral mode with explicit notifications.

---

## 7. API Endpoints Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Healthcheck, districts count, verified parcels count, data source mode. |
| `GET` | `/api/locations` | Statewide administrative hierarchy summary (All 33 districts, mandals, villages count). |
| `GET` | `/api/locations/districts` | Complete list of all 33 official districts with LGD codes and headquarters. |
| `GET` | `/api/locations/mandals?district=...` | Officially recognized mandals for the selected district. |
| `GET` | `/api/locations/villages?district=...&mandal=...` | Officially recognized revenue villages for the selected mandal. |
| `GET` | `/api/survey-numbers?district=...&mandal=...&village=...` | Verified cadastral Survey Numbers available for the selected revenue village. |
| `POST` | `/api/get-crop-data` | Accepts `{district_name, mandal_name, village_name, survey_number}`. Returns parcel GeoJSON, calculated area (acres, ha, m²), latest Sentinel-2 NDVI observation, and observation history. |
| `GET` | `/api/data-coverage` | Statewide cadastral coverage dashboard data, district-level verification status, and onboarding notice. |
| `GET` | `/api/satellite-observations` | Historical satellite observations list for the parcel. |
| `GET` | `/api/ndvi-history` | Time-series NDVI monitoring history for the parcel. |

---

## 8. Automated Testing

Run the automated test suite with pytest:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

All 25 tests verify:
- All 33 official district reference records
- Mandal and revenue village cascading hierarchy
- Survey number search and subdivision formats (`123`, `123/2`, `123/2A`, `45/A`) using isolated test fixtures
- Exact cadastral matching and duplicate detection (409 Conflict)
- Missing parcel 404 response (`Official cadastral boundary data is not currently available for this land parcel.`)
- Closed polygon geometry checks, coordinate bounds validation, and geodesic area calculation
- Earth Engine mocking and satellite unavailability handling
- Normalized NDVI scoring formula: `((NDVI + 1) / 2) * 100`
- Statewide data coverage dashboard metrics

---

## 9. Cadastral Data Authenticity & Onboarding Roadmap

- **Administrative Reference:** **100% complete and verified** across all 33 districts of Telangana, 548 mandals, and 2,356 revenue villages.
- **Cadastral Boundary Coverage:** Zero synthetic records are loaded into production. All unimported land parcels truthfully return a 404 status.
- **Official Access Workflow:** Bulk cadastral parcel vector boundaries (GIS shapefiles) are classified government spatial assets. Legal onboarding requires formal data sharing via the Telangana Spatial Data Infrastructure (T-SDI) through TGRAC and CCLA. Authorized datasets can be ingested directly into PostGIS via `python scripts/import_cadastral_data.py`.
## Fast‑track Development Setup (Windows PowerShell)

```powershell
# 1. Clone the repository (if not already present)
git clone <repo-url>
cd "C:\Users\DELL\Desktop\MY PROJECTS\telangana crop watch"

# 2. Create and activate a virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install project dependencies (including test tools)
pip install -r requirements.txt

# 4. Set required environment variables (example values shown)
$env:PG_DSN = "postgresql://postgres:your_password@localhost:5432/ts_cropwatch"
$env:EE_PROJECT = "your-gcp-project-id"
$env:EE_CLIENT_EMAIL = "service-account@your-project.iam.gserviceaccount.com"
$env:EE_PRIVATE_KEY_FILE = "C:\path\to\service-account.json"

# 5. Run the import CLI (dry‑run first)
python scripts\import_cadastral.py --input data\synthetic.geojson --dry-run

# 6. When official permission is obtained, run an authorized import
#   (DO NOT use this flag during testing!)
python scripts\import_cadastral.py --input data\official.geojson --authorize

# 7. Parcel lookup example (read‑only)
python scripts\parcel_matching.py --district "Ranga Reddy" --mandal "Ibrahimpatnam" \
    --village "SampleVillage" --parcel "P123"

# 8. Sentinel‑2 NDVI processing (requires real EE credentials)
python scripts\sentinel_processing.py --geojson data\parcel.geojson \
    --start 2023-01-01 --end 2023-12-31
```

### Notes
- The Earth Engine SDK (`earthengine-api`) is only needed for the Sentinel processing step. The module lazy‑loads the SDK, so the rest of the codebase (including the test suite) works without it.
- During unit testing **never** pass `--authorize`; the test suite mocks the database connection and ensures no production writes occur.
- All synthetic data lives under `tests/fixtures/` and is never imported into a real database.
- The `PG_DSN` variable must point to a reachable PostGIS instance for actual imports, but the CI test run mocks the connection, so no external service is contacted.
