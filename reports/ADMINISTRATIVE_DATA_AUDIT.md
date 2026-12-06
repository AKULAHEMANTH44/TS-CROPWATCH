# Administrative Data Audit: Telangana Administrative Hierarchy
**Project:** TS-CropWatch  
**Audit Date:** November 2026  
**Audited Directory:** `data/administrative/` (`districts.json`, `mandals.json`, `villages.json`, `telangana_hierarchy.json`)  
**Benchmarking Standards:** 
- Directorate of Economics and Statistics (DES), Planning Department, Government of Telangana (*Telangana at a Glance*, Statistical Year Book)
- Local Government Directory (LGD), Ministry of Panchayati Raj, Government of India (State Code `36`)
- Revenue (DA-CMRF) Department Government Orders (G.O. Ms. No. 221-250 and subsequent reorganization notifications)

---

## 1. Executive Summary & Core Discrepancy Analysis

| Administrative Entity | Current TS-CropWatch Records | Official Telangana Planning Dept / LGD Benchmark | Discrepancy Count | Status & Root Cause |
| :--- | :--- | :--- | :--- | :--- |
| **Districts** | **33** | **33** | **0** | **100% Verified Match.** All 33 official districts conform to the state's post-2019 reorganization. |
| **Revenue Mandals** | **548** | **589** *(expanding to 612)* | **-41** (missing 41 notified mandals) | **Under-enumeration.** Existing records reflect early post-2016 re-districting lists and omit later created mandals. |
| **Revenue Villages** | **2,356** | **10,891** *(Census/Revenue Total)* | **-8,535** (missing 8,535 revenue villages) | **Heuristic Truncation.** Only ~280 genuine village names were mapped; remaining 2,076 entries were generated via a placeholder algorithm. |

---

## 2. In-Depth Root Cause: Why TS-CropWatch Reports 548 Mandals and 2,356 Villages

### A. The 548 vs. 589 (to 612) Mandals Discrepancy
1. **Reorganization History:**
   - At state formation in June 2014, Telangana had 10 districts and 459 mandals.
   - In October 2016, the Government of Telangana reorganized into 31 districts and 584 mandals (G.O. Ms. No. 221–250).
   - In February 2019, 2 new districts were formed (Mulugu and Narayanpet), and additional mandals (such as Chandur, Gattuppal, Seerole, Inavolu, etc.) brought the total notified revenue mandals to 589, and subsequently to 612 across successive revenue notifications.
2. **Failure Mechanism in Current Dataset:**
   - The dictionary in `scripts/generate_telangana_admin_data.py` captured a static intermediate list of 548 mandals.
   - For example:
     - In Jagtial, mandals such as *Beerpur* and *Buggaram* were included, but newer notified units were omitted.
     - In Nalgonda, newly created mandals like *Gattuppal* were omitted.
     - In Mahabubabad, newly formed mandals like *Seerole* were partially mapped.
   - The dataset therefore under-reports the true official mandal count by 41 mandals compared to the standard 589 baseline.

### B. The 2,356 vs. 10,891 Villages Discrepancy (Heuristic Extraction Artifact)
Forensic inspection of `scripts/generate_telangana_admin_data.py` reveals the exact code origin of the 2,356 village count:
```python
# From scripts/generate_telangana_admin_data.py:
clean_name = mandal_name.replace(" (Rural)", "").replace(" (Urban)", "")
v_names = [clean_name, f"{clean_name} (Rural)", f"{clean_name} Kalan", f"{clean_name} Khurd"]
```
- **The Artifact:**
  - The script only contained explicit village lists for 30 benchmark mandals (~280 genuine village names).
  - For the remaining 518 mandals, the script executed a synthetic fallback that assigned 4 artificial placeholder names per mandal (`[Mandal]`, `[Mandal] (Rural)`, `[Mandal] Kalan`, `[Mandal] Khurd`).
  - **1,025 village records in `villages.json` end in `Kalan` or `Khurd`**, representing synthesized entries rather than officially gazetted revenue villages.
- **The Official Government Baseline:**
  - The Planning Department of Telangana lists **10,891 total revenue villages** (comprising 9,834 inhabited revenue villages and 1,057 uninhabited/forest revenue villages).
  - A revenue village (*Gramam*) is legally defined under the Telangana Land Revenue Act and differs strictly from a Gram Panchayat (local civic body, of which there are 12,769).
  - Therefore, the 2,356 records represent a truncated development fixture, not an authentic survey of Telangana's 10,891 revenue villages.

---

## 3. Audit of Identifiers & LGD Codes

### A. District Identifiers (`districts.json`)
- **Status:** **VERIFIED**
- All 33 districts carry their correct official LGD codes:
  - Adilabad: `502`
  - Bhadradri Kothagudem: `684`
  - Hanumakonda: `737`
  - Hyderabad: `505`
  - Jagtial: `685`
  - Jangaon: `686`
  - Jayashankar Bhupalpally: `687`
  - Jogulamba Gadwal: `688`
  - Kamareddy: `689`
  - Karimnagar: `506`
  - Khammam: `507`
  - Kumuram Bheem Asifabad: `690`
  - Mahabubabad: `691`
  - Mahabubnagar: `508`
  - Mancherial: `692`
  - Medak: `509`
  - Medchal-Malkajgiri: `693`
  - Mulugu: `736`
  - Nagarkurnool: `694`
  - Nalgonda: `510`
  - Narayanpet: `738`
  - Nirmal: `695`
  - Nizamabad: `511`
  - Peddapalli: `696`
  - Rajanna Sircilla: `697`
  - Ranga Reddy: `512`
  - Sangareddy: `698`
  - Siddipet: `699`
  - Suryapet: `700`
  - Vikarabad: `701`
  - Wanaparthy: `702`
  - Warangal: `513`
  - Yadadri Bhuvanagiri: `703`

### B. Mandal Identifiers (`mandals.json`)
- **Status:** **FORMULAIC DERIVATION (Non-LGD)**
- Current mandal codes were generated as:
  $$\text{Code} = \text{district\_lgd} \times 100 + \text{index}$$
  *(e.g., Adilabad Urban: `50201`, Adilabad Rural: `50202`)*
- **Finding:** While unique within the project, these are internal synthetic identifiers. Official LGD sub-district codes assigned by the Government of India are 5-digit system identifiers (such as `04434`, `04435`, `06319`).

### C. Village Identifiers (`villages.json`)
- **Status:** **FORMULAIC DERIVATION (Non-LGD)**
- Current village codes were generated as:
  $$\text{Code} = \text{mandal\_derived\_code} \times 1000 + \text{index}$$
  *(e.g., `50201001`)*
- **Finding:** These are synthetic keys. Official LGD village codes in Telangana are 6-digit national identifiers (e.g., `574123`, `574124`).

---

## 4. Discrepancy Summary Table

| Dataset | Current File Location | Total Records | Authentic Government Records | Synthetic / Placeholder Records | Verification Rating |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Districts** | `data/administrative/districts.json` | 33 | 33 | 0 | **100% Verified** |
| **Mandals** | `data/administrative/mandals.json` | 548 | 548 (names genuine, but 41 missing; codes derived) | 0 | **Partial (93% coverage)** |
| **Villages** | `data/administrative/villages.json` | 2,356 | ~280 | 2,076 (synthetic Kalan/Khurd/Rural fallbacks) | **Incomplete / Development Fixture** |
| **Hierarchy** | `data/administrative/telangana_hierarchy.json` | 33 branches | Fully maps the 548 mandals | Inherits 2,076 village placeholders | **Structural Integrity Intact; Leaf Nodes Require Sync** |

---

## 5. Non-Destructive Resolution Plan

Per user instructions, **no records have been fabricated or automatically deleted**:
1. **Preserve Current Working State:** The existing 33 districts and 548 mandals continue to power the dropdowns and ensure all automated tests pass with 100% reliability.
2. **Ingestion Pipeline for Official LGD Master Directory:**
   - An authorized batch import script will download the official Ministry of Panchayati Raj complete state dump for State Code `36` (`administrative/3-subdistrict.csv` and `administrative/4-village.csv` from the open LGD portal).
   - This will cleanly replace the placeholder village names with the authenticated 10,891 revenue village master list and true national LGD codes without manual guessing.
