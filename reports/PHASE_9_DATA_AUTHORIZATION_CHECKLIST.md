# Data Authorization & Compliance Checklist
**Document ID:** TS-CROPWATCH-AUTH-CHECKLIST-2026  
**Scope:** Verification of Legal, Technical, and Governance Prerequisites Before Production Ingestion  

---

## Authorization Checklist
- [ ] Formal institutional data requisition submitted to TGRAC / CCLA.
- [ ] Memorandum of Understanding (MoU) executed for agricultural remote sensing research.
- [ ] API keys and secure token authentication provisioned.
- [ ] SHA-256 dataset checksum verified against official source manifest.
- [ ] PostGIS database encryption and row-level security configured.
- [ ] Test fixtures strictly isolated from production import pipelines.
- [ ] Satellite NDVI boundary gating verified (zero unverified polygon processing).
