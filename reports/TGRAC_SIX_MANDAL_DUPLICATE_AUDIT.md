# TGRAC Six‑Mandal Duplicate Audit

**Purpose** – Document the findings from a focused duplicate‑record audit of the TGRAC cadastral layer for the six pilot mandals in Ranga Reddy district. The audit was performed using read‑only queries that respect the service’s usage restrictions; no bulk download or data modification was performed.

---

## 1. Summary of Audit Results
| Metric | Value |
|--------|-------|
| **Total retrieved features with a non‑empty `Parcel_num`** | **42,869** |
| **Duplicate village + parcel‑number groups** | **126** |
| **Records involved in duplicate groups** | **254** |
| **Additional records beyond one per group** (i.e., duplicates beyond the first occurrence) | **128** |

> **Interpretation** – The service returns many parcels that share the same village name **and** the same `Parcel_num`. This does not automatically mean the data are erroneous; it may reflect legitimate cases such as multi‑polygon parcels, administrative subdivisions, or data entry quirks. The audit simply records the occurrence counts.

---

## 2. Mandal‑Level Breakdown
| Mandal | Duplicate groups | Records involved |
|--------|-----------------:|-----------------:|
| Ibrahimpatnam | **48** | **96** |
| Chevella | **7** | **14** |
| Shamshabad | **12** | **24** |
| Maheswaram | **29** | **59** |
| Moinabad | **3** | **7** |
| Yacharam | **27** | **54** |

---

## 3. Notable Source Remarks – “Double Parcel Number”
Eight source records explicitly carry the remark *"Double Parcel Number"* in the attribute `Remarks` (or a similar free‑text field). These records are listed below with the associated village, parcel number, and the internal OBJECTID_12 value returned by the ArcGIS service:

1. **Ibrahimpatnam**, Adibatla, Parcel **413**, OBJECTID_12 **3790694**
2. **Shamshabad**, Sultanpalle, Parcel **135**, OBJECTID_12 **3660851**
3. **Moinabad**, Sajjanpalle, Parcel **18/1**, OBJECTID_12 **3642484**
4. **Moinabad**, Sajjanpalle, Parcel **18/2**, OBJECTID_12 **3642485**
5. **Moinabad**, Sajjanpalle, Parcel **18/2**, OBJECTID_12 **3642518**
6. **Yacharam**, Nallavelly, Parcel **713**, OBJECTID_12 **3627703**
7. **Yacharam**, Nallavelly, Parcel **362**, OBJECTID_12 **3629036**
8. **Yacharam**, Nallavelly, Parcel **45/64**, OBJECTID_12 **3629086**

These remarks suggest the data provider was aware of potential duplication for those specific entries. No automatic resolution has been performed.

---

## 4. Sample Geometry Comparisons
Two village/parcel pairs were inspected more closely to illustrate how duplicate `Parcel_num` values can correspond to distinct geometries:

| Location | Parcel | OBJECTIDs (duplicate) | Observed Differences |
|----------|--------|-----------------------|----------------------|
| **Yengalaguda**, Ibrahimpatnam | **71** | 3789801 & 3790254 | Different polygon areas and vertex counts (one is a larger, more detailed parcel). |
| **Adibatla**, Ibrahimpatnam | **413** | 3790694 & 3790994 | Different polygon areas and vertex counts. The first record (OBJECTID_12 3790694) carries the source remark *"Double Parcel Number"*. |

These examples demonstrate that identical parcel numbers may map to distinct geometries – an important consideration for downstream NDVI analysis and for any deduplication logic.

---

## 5. Validation Status & Open Questions
- **Source observations** – The duplicate counts, remarks, and geometry differences are captured directly from the ArcGIS service’s read‑only queries. No transformation, merging, or deletion of records has been performed.
- **Validation results** – At this stage we have **not** verified whether each duplicate group represents a genuine multi‑polygon parcel, a data‑entry error, or a different administrative subdivision. Further expert cadastral review is required.
- **Unresolved questions** –
  1. Are the duplicated `Parcel_num` values intended to be separate land parcels (e.g., split plots) or should they be merged into a single multi‑polygon feature?
  2. What is the official policy of TGRAC regarding *"Double Parcel Number"* remarks? Does it imply that the duplicates should be treated as a single parcel for analysis?
  3. How should the application handle missing `Parcel_num` values when farmers search by survey number? (Current behavior: such records are excluded from the lookup API.)

---

## 6. Impact on TS‑CropWatch Production Data
- **Production parcel count** – Remains **zero**. No parcels have been imported into the `telangana_cadastral_parcels` table because the required authorization, geometry validation, and cadastral verification steps have not been completed.
- **API behavior** – The `/api/survey-numbers` endpoint continues to return results only from the *local* synthetic fixtures or from the empty production store. Duplicate or ambiguous parcels from the TGRAC service are **not** exposed to end‑users at this time.
- **Future import plan** – Should an official data sharing agreement be obtained, the import process will need to incorporate a **duplicate‑resolution policy** that respects the source remarks and preserves OBJECTID_12 values. Until then, the audit information is retained for reference only.

---

## 7. Recommendations
1. **Engage with TGRAC** – Request clarification on the meaning of duplicate `Parcel_num` entries and the *"Double Parcel Number"* remark. Obtain guidance on whether these should be merged, kept separate, or flagged.
2. **Geometric validation** – Run the existing `scripts/import_cadastral_data.py` validator on a *sample* of the duplicate groups (using the `--dry-run` mode) to verify geometry validity, area consistency, and CRS.
3. **Metadata capture** – Record the full attribute set (including `OBJECTID_12`) for each duplicate group in a separate audit CSV for traceability.
4. **Policy decision** – Define a clear deduplication rule (e.g., keep the record with the larger area, or treat all as distinct multi‑polygon parcels) before any production import.
5. **Update documentation** – Reflect the audit findings in the *Data Coverage* and *Production Authenticity* reports once the official data request is approved.

---

*Prepared on 2026‑11‑11 by the TS‑CropWatch development team.*
