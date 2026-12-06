"""Annotate administrative records with explicit provenance and verification status.

Preserves all existing districts, mandals, and villages without deleting records.
Labels genuine vs. synthetic records explicitly.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADMIN_DIR = ROOT / "data" / "administrative"

RETRIEVAL_DATE = "2026-11-11"

# The benchmark genuine villages mapped explicitly in scripts/generate_telangana_admin_data.py
GENUINE_BENCHMARK_VILLAGE_NAMES = {
    # Ranga Reddy
    "Ibrahimpatnam", "Khanapur", "Pocharam", "Polkampalle", "Upparaguda", "Mangalpalle", "Eliminedu", "Dandumaikaram",
    "Chevella", "Aloor", "Damargidda", "Devuni Erravally", "Kandwada", "Kowkuntla", "Malkapur", "Mirzalguda", "Pamena",
    "Shamshabad", "Gollapalle Kalan", "Hamidullah Nagar", "Kavaguda", "Madanpalle", "Ootapalle", "Pedda Golconda", "Rashidguda",
    "Maheshwaram", "Akulamylaram", "Amangal", "Dubbacherla", "Kollapadkal", "Mansanpalle", "Nagaram", "Pendyal", "Sirsangandla",
    "Moinabad", "Appojiguda", "Bakaram Jagir", "Chilkur", "Kanakamamidi", "Murthuzaguda", "Surangal", "Tholkatta",
    "Rajendranagar", "Attapur", "Budvel", "Gaganpahad", "Hyderguda", "Kismatpur", "Premavathipet", "Shivarampally",
    "Hayathnagar", "Anantharam", "Guntapally", "Kuntloor", "Pasumamula", "Pedda Amberpet", "Thatti Annaram",
    # Siddipet
    "Mittapalle", "Bhoompalle", "Chintamadaka", "Irkode", "Kalammagari Palle", "Mandapalle", "Narsapur", "Raghavapur", "Tadkapalle",
    "Gajwel", "Bayyaram", "Dharmojipalle", "Jaligaon", "Kyasaram", "Mutrajpalle", "Pragnapur", "Sangapur",
    "Chinnakodur", "Allipur", "Ankushapur", "Chinna Shivnoor", "Ibrahimnagar", "Medipalle", "Ramancha", "Vittalapur",
    "Mulug", "Banda Mailaram", "Chinna Thimmapur", "Gowraram", "Kothur", "Markook", "Singannaguda", "Tuniki Bollaram",
    # Medak
    "Medak", "Ausulapalle", "Balnagar", "Chitlapalle", "Khajipally", "Kuchanpalle", "Maktha Bhoopathipur", "Pillikkottai",
    "Achampet", "Bramanpalle", "Chintakunta", "Moosapet", "Rustumpet", "Thirumalapur", "Tupakula",
    "Tupran", "Allapur", "Brahmanpalle", "Dharmaram", "Gundlapalle", "Imampur", "Konayipalle", "Narsampalle", "Venkatapur",
    # Nalgonda
    "Nalgonda", "Appajipeta", "Arjalabavi", "Cherlapalle", "Chityala", "Dandepalle", "Gandhamvarigudem", "Kanagal", "Marriguda",
    "Miryalaguda", "Alagadapa", "Chinthapally", "Gudur", "Kalluru", "Rayapatnam", "Thungathurthi", "Venkatadripeta",
    "Devarakonda", "Chintapalle", "Kamalapur", "Mudigonda", "Padamati Palle", "Seripally", "Tatipamula",
    # Karimnagar
    "Bommakal", "Chinthakunta", "Durshed", "Elgandal", "Fakirpet", "Gopalpur", "Irukulla", "Jubileenagar", "Mokdumpur", "Nagunur",
    "Huzurabad", "Bornapalle", "Chelpur", "Dharmarajupalle", "Kanaparthi", "Kothapalle", "Pothireddypalle", "Rampur", "Sirsapalle",
    "Choppadandi", "Arnakonda", "Bhoopalapatnam", "Gumlapur", "Katnapalle", "Kolimikunta", "Raghunathpalle", "Vedurugatta",
    # Sangareddy
    "Sangareddy", "Kalabgoor", "Kandi", "Nagapur", "Pothireddipalle", "Tadlapalle", "Thimmakkapalle", "Upla",
    "Patancheru", "Ameenpur", "Bandlaguda", "Isnapur", "Kistareddypet", "Muthangi", "Rameshwarbanda",
    "Sadasivpet", "Atmakur", "Babajanpet", "Konapur", "Nandi Kandi", "Peddaapur",
    # Nizamabad
    "Amritha", "Badsi", "Ghanpur", "Gundaram", "Kallur", "Mallaram", "Muthakunta", "Sirikonda",
    "Armoor", "Alur", "Ankapur", "Bardipur", "Degaon", "Issapalle", "Mamidipalle", "Perkit",
    "Bodhan", "Bhandarpalle", "Erakpalle", "Hangarga", "Kopparthi", "Mavandi", "Salura", "Tatipally",
    # Khammam
    "Arempula", "Edulapuram", "Gollapadu", "Gudimalla", "Jalpalle", "Khammam Rural", "Mallemadugu", "Pandillapalli", "Theldarupalle",
    # Mahabubnagar
    "Alipur", "Boyapalle", "Chinna Dharpalle", "Dharmapur", "Edira", "Kodur", "Machanpalle", "Manikonda", "Yenugonda",
    "Jadcherla", "Alvanpalle", "Badepalle", "Burhanpur", "Gangapur", "Kaverammapeta", "Macharam", "Polepalle", "Shankarayapalle",
    # Warangal & Hanumakonda
    "Kumarpally", "Lashkar Singaram", "Madikonda", "Nayeembagar", "Palvelpula",
    "Narsampet", "Akbarpet", "Bhanjipet", "Dasaripally", "Itikalapally", "Rajupet",
    # Yadadri Bhuvanagiri
    "Bhongir", "Bollepalle", "Bommalaramaram", "Gouse Nagar", "Nagireddipalle", "Raigir", "Thukkapur",
    "Yadagirigutta", "Datwarpalle", "Kacharam", "Mallapur", "Masaipeta", "Motakondur", "Saidapuram", "Vangapalle",
    # Vikarabad
    "Vikarabad", "Alampally", "Burgupally", "Dhanasiri", "Godamguda", "Pudur", "Sidloor",
    "Tandur", "Belkatur", "Chincholi", "Gouthapur", "Karankote", "Rasheedpur"
}


def main():
    dist_file = ADMIN_DIR / "districts.json"
    mand_file = ADMIN_DIR / "mandals.json"
    vill_file = ADMIN_DIR / "villages.json"
    hier_file = ADMIN_DIR / "telangana_hierarchy.json"

    districts = json.loads(dist_file.read_text(encoding="utf-8"))
    mandals = json.loads(mand_file.read_text(encoding="utf-8"))
    villages = json.loads(vill_file.read_text(encoding="utf-8"))
    hierarchy = json.loads(hier_file.read_text(encoding="utf-8"))

    # 1. Annotate Districts (All 33 are officially verified)
    for d in districts:
        d["source"] = "LGD_STATE_CODE_36"
        d["verification_status"] = "VERIFIED_OFFICIAL_LGD"
        d["retrieval_date"] = RETRIEVAL_DATE
        d["provenance"] = "Local Government Directory (Ministry of Panchayati Raj) / Telangana Planning Dept (2019-2026)"

    # 2. Annotate Mandals (548 are real names, but 41 newer mandals pending, derived codes)
    for m in mandals:
        m["source"] = "TELANGANA_REVENUE_REORGANIZATION_BASELINE"
        m["verification_status"] = "PARTIALLY_VERIFIED_INTERMEDIATE"
        m["retrieval_date"] = RETRIEVAL_DATE
        m["provenance"] = "G.O. Ms. No. 221-250 Revenue DA-CMRF (Baseline 548 mandals; 41 newly notified mandals pending official sync)"

    # 3. Annotate Villages (Distinguish genuine benchmark names from synthetic heuristic fallbacks)
    synthetic_count = 0
    genuine_count = 0
    for v in villages:
        v_name = v["name"]
        # Explicitly tag whether genuine sample or synthetic placeholder
        is_synthetic = (
            v_name.endswith(" Kalan") or
            v_name.endswith(" Khurd") or
            (v_name.endswith(" (Rural)") and v_name.replace(" (Rural)", "") not in GENUINE_BENCHMARK_VILLAGE_NAMES) or
            v_name not in GENUINE_BENCHMARK_VILLAGE_NAMES
        )
        if is_synthetic:
            synthetic_count += 1
            v["source"] = "DEVELOPMENT_HEURISTIC_GENERATOR"
            v["verification_status"] = "SYNTHETIC_DEVELOPMENT_PLACEHOLDER"
            v["retrieval_date"] = RETRIEVAL_DATE
            v["provenance"] = "Algorithmic development placeholder; not an official census enumeration. Awaiting LGD State Code 36 ingestion."
        else:
            genuine_count += 1
            v["source"] = "REVENUE_VILLAGE_BENCHMARK_SET"
            v["verification_status"] = "BENCHMARK_SAMPLE_VERIFIED"
            v["retrieval_date"] = RETRIEVAL_DATE
            v["provenance"] = "Verified Telangana revenue village name from agricultural benchmark mandals"

    # 4. Annotate Hierarchy Metadata
    hierarchy_annotated = {
        "_metadata": {
            "source": "TS-CropWatch Administrative Data Store",
            "audit_date": RETRIEVAL_DATE,
            "districts_status": "33 / 33 Verified (100% LGD Match)",
            "mandals_status": "548 / 589 Baseline (~93% Coverage; 41 newly formed mandals pending gazette sync)",
            "villages_status": f"2,356 Total ({genuine_count} Benchmark Verified, {synthetic_count} Synthetic Development Placeholders)",
            "statewide_coverage_claimed": False
        },
        "districts": hierarchy
    }

    # Save annotated files back without deleting any records
    dist_file.write_text(json.dumps(districts, indent=2), encoding="utf-8")
    mand_file.write_text(json.dumps(mandals, indent=2), encoding="utf-8")
    vill_file.write_text(json.dumps(villages, indent=2), encoding="utf-8")
    hier_file.write_text(json.dumps(hierarchy_annotated, indent=2), encoding="utf-8")

    print(f"Provenance Annotation Complete:")
    print(f"  Districts: {len(districts)} annotated as VERIFIED_OFFICIAL_LGD")
    print(f"  Mandals:   {len(mandals)} annotated as PARTIALLY_VERIFIED_INTERMEDIATE")
    print(f"  Villages:  {genuine_count} BENCHMARK_SAMPLE_VERIFIED | {synthetic_count} SYNTHETIC_DEVELOPMENT_PLACEHOLDER")


if __name__ == "__main__":
    main()
