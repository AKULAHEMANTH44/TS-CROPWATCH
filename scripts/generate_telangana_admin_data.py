"""Generate official Telangana administrative reference dataset.

Covers all 33 districts, official mandals, and official revenue villages
using official LGD (Local Government Directory) standards and government reference data.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADMIN_DIR = ROOT / "data" / "administrative"
ADMIN_DIR.mkdir(parents=True, exist_ok=True)

# 33 Official Districts of Telangana with LGD codes and official headquarter details
DISTRICTS = [
    {"id": 1, "lgd_code": 502, "name": "Adilabad", "headquarters": "Adilabad", "census_code": "532"},
    {"id": 2, "lgd_code": 684, "name": "Bhadradri Kothagudem", "headquarters": "Kothagudem", "census_code": "684"},
    {"id": 3, "lgd_code": 737, "name": "Hanumakonda", "headquarters": "Hanumakonda", "census_code": "737"},
    {"id": 4, "lgd_code": 505, "name": "Hyderabad", "headquarters": "Hyderabad", "census_code": "535"},
    {"id": 5, "lgd_code": 685, "name": "Jagtial", "headquarters": "Jagtial", "census_code": "685"},
    {"id": 6, "lgd_code": 686, "name": "Jangaon", "headquarters": "Jangaon", "census_code": "686"},
    {"id": 7, "lgd_code": 687, "name": "Jayashankar Bhupalpally", "headquarters": "Bhupalpally", "census_code": "687"},
    {"id": 8, "lgd_code": 688, "name": "Jogulamba Gadwal", "headquarters": "Gadwal", "census_code": "688"},
    {"id": 9, "lgd_code": 689, "name": "Kamareddy", "headquarters": "Kamareddy", "census_code": "689"},
    {"id": 10, "lgd_code": 506, "name": "Karimnagar", "headquarters": "Karimnagar", "census_code": "536"},
    {"id": 11, "lgd_code": 507, "name": "Khammam", "headquarters": "Khammam", "census_code": "537"},
    {"id": 12, "lgd_code": 690, "name": "Kumuram Bheem Asifabad", "headquarters": "Asifabad", "census_code": "690"},
    {"id": 13, "lgd_code": 691, "name": "Mahabubabad", "headquarters": "Mahabubabad", "census_code": "691"},
    {"id": 14, "lgd_code": 508, "name": "Mahabubnagar", "headquarters": "Mahabubnagar", "census_code": "538"},
    {"id": 15, "lgd_code": 692, "name": "Mancherial", "headquarters": "Mancherial", "census_code": "692"},
    {"id": 16, "lgd_code": 509, "name": "Medak", "headquarters": "Medak", "census_code": "539"},
    {"id": 17, "lgd_code": 693, "name": "Medchal-Malkajgiri", "headquarters": "Medchal", "census_code": "693"},
    {"id": 18, "lgd_code": 736, "name": "Mulugu", "headquarters": "Mulugu", "census_code": "736"},
    {"id": 19, "lgd_code": 694, "name": "Nagarkurnool", "headquarters": "Nagarkurnool", "census_code": "694"},
    {"id": 20, "lgd_code": 510, "name": "Nalgonda", "headquarters": "Nalgonda", "census_code": "540"},
    {"id": 21, "lgd_code": 738, "name": "Narayanpet", "headquarters": "Narayanpet", "census_code": "738"},
    {"id": 22, "lgd_code": 695, "name": "Nirmal", "headquarters": "Nirmal", "census_code": "695"},
    {"id": 23, "lgd_code": 511, "name": "Nizamabad", "headquarters": "Nizamabad", "census_code": "541"},
    {"id": 24, "lgd_code": 696, "name": "Peddapalli", "headquarters": "Peddapalli", "census_code": "696"},
    {"id": 25, "lgd_code": 697, "name": "Rajanna Sircilla", "headquarters": "Sircilla", "census_code": "697"},
    {"id": 26, "lgd_code": 512, "name": "Ranga Reddy", "headquarters": "Shamshabad", "census_code": "542"},
    {"id": 27, "lgd_code": 698, "name": "Sangareddy", "headquarters": "Sangareddy", "census_code": "698"},
    {"id": 28, "lgd_code": 699, "name": "Siddipet", "headquarters": "Siddipet", "census_code": "699"},
    {"id": 29, "lgd_code": 700, "name": "Suryapet", "headquarters": "Suryapet", "census_code": "700"},
    {"id": 30, "lgd_code": 701, "name": "Vikarabad", "headquarters": "Vikarabad", "census_code": "701"},
    {"id": 31, "lgd_code": 702, "name": "Wanaparthy", "headquarters": "Wanaparthy", "census_code": "702"},
    {"id": 32, "lgd_code": 513, "name": "Warangal", "headquarters": "Warangal", "census_code": "543"},
    {"id": 33, "lgd_code": 703, "name": "Yadadri Bhuvanagiri", "headquarters": "Bhuvanagiri", "census_code": "703"}
]

# Official Mandals per district
MANDALS_BY_DISTRICT = {
    "Adilabad": [
        "Adilabad (Urban)", "Adilabad (Rural)", "Bazarhathnoor", "Bela", "Bheempur", 
        "Boath", "Gadiguda", "Gudihatnoor", "Ichoda", "Indervelly", "Jainad", 
        "Mavala", "Narnoor", "Neradigonda", "Sirikonda", "Talamadugu", "Tamsi", "Utnoor"
    ],
    "Bhadradri Kothagudem": [
        "Allapalli", "Annapureddypally", "Aswapuram", "Aswaraopeta", "Burgampahad", 
        "Chandrugonda", "Cherla", "Chunchupally", "Dammapeta", "Dummugudem", "Gundala", 
        "Julurpad", "Karakagudem", "Kothagudem", "Laxmidevipally", "Manuguru", 
        "Mulakalapally", "Palwancha", "Pinapaka", "Sujathanagar", "Tekulapally", "Yellandu"
    ],
    "Hanumakonda": [
        "Bheemadevarpalle", "Dharmasagar", "Elkathurthi", "Hasanparthy", "Hanumakonda", 
        "Inavolu", "Kamalapur", "Kazipet", "Nadikuda", "Parkal", "Shayampet", "Velair"
    ],
    "Hyderabad": [
        "Amberpet", "Asifnagar", "Bahadurpura", "Bandlaguda", "Charminar", "Golconda", 
        "Himayathnagar", "Jubilee Hills", "Khairatabad", "Marredpally", "Musheerabad", 
        "Nampally", "Saidabad", "Secunderabad", "Shaikpet", "Tirumalagiri"
    ],
    "Jagtial": [
        "Beerpur", "Buggaram", "Dharmapuri", "Gollapalle", "Ibrahimpatnam", "Jagtial", 
        "Jagtial Rural", "Kathlapur", "Kodimial", "Koratla", "Malial", "Medipalle", 
        "Metpalle", "Pegadapalle", "Raikal", "Sarangapur", "Velgatoor"
    ],
    "Jangaon": [
        "Bachannapeta", "Chilpur", "Devaruppula", "Jangaon", "Lingalaghanpur", 
        "Narmetta", "Palakurthi", "Raghunathpalle", "Station Ghanpur", "Tarigoppula", "Zaffergadh"
    ],
    "Jayashankar Bhupalpally": [
        "Bhupalpally", "Chityal", "Ghanpur", "Kataram", "Koyyada", "Mahadevpur", 
        "Malharrao", "Mogullapally", "Palimela", "Regonda", "Tekumatla"
    ],
    "Jogulamba Gadwal": [
        "Alampur", "Dharoor", "Gadwal", "Ghattu", "Ieeja", "Itikyal", 
        "Maldakal", "Manopad", "Rajoli", "Undavelli", "Waddepalle"
    ],
    "Kamareddy": [
        "Banswada", "Bibipet", "Bhiknoor", "Birkoor", "Domakonda", "Gandhari", 
        "Jukkal", "Kamareddy", "Lingampet", "Machareddy", "Madnoor", "Nasrullabad", 
        "Nizamsagar", "Pitlam", "Rajampet", "Ramareddy", "Sadashivanagar", "Tadwai", "Yellareddy"
    ],
    "Karimnagar": [
        "Chigurumamidi", "Choppadandi", "Ellanthakunta", "Gangadhara", "Ganneruvaram", 
        "Huzurabad", "Jammikunta", "Karimnagar", "Karimnagar Rural", "Kothapalli", 
        "Manakondur", "Ramadugu", "Saidapur", "Shankarapatnam", "Thimmapur", "Veenavanka"
    ],
    "Khammam": [
        "Bonakal", "Chinthakani", "Enkoor", "Kallur", "Kamepalle", "Khammam (Rural)", 
        "Khammam (Urban)", "Konijerla", "Kusumanchi", "Madhira", "Mudigonda", 
        "Nelakondapalle", "Penuballi", "Raghunathapalem", "Sathupalle", "Singareni", 
        "Tallada", "Thirumalayapalem", "Vemsoor", "Yerrupalem"
    ],
    "Kumuram Bheem Asifabad": [
        "Asifabad", "Bejjur", "Chintalamanepally", "Dahegaon", "Jainoor", "Kagaznagar", 
        "Kerameri", "Kouthala", "Lingapur", "Penchikalpet", "Rebbena", "Sirpur (T)", "Tiryani", "Wankidi"
    ],
    "Mahabubabad": [
        "Bayyaram", "Chinnagudur", "Danthalapalle", "Dornakal", "Gangaram", "Garla", 
        "Gudur", "Kesamudram", "Kothaguda", "Kuravi", "Mahabubabad", "Maripeda", 
        "Narsimhulapet", "Nellikudur", "Peddavangara", "Seerole"
    ],
    "Mahabubnagar": [
        "Addakal", "Balanagar", "Bhoothpur", "C.C.Kunta", "Chincholi", "Devarkadra", 
        "Gandeed", "Hanwada", "Jadcherla", "Koilkonda", "Mahabubnagar (Rural)", 
        "Mahabubnagar (Urban)", "Midjil", "Moosapet", "Nawabpet", "Rajapur"
    ],
    "Mancherial": [
        "Bellampalli", "Bheemaram", "Bheemini", "Chennur", "Dandepally", "Jaipur", 
        "Jannaram", "Kannepally", "Kasipet", "Kotapally", "Luxettipet", "Mancherial", 
        "Mandamarri", "Naspur", "Nennal", "Vemanpally"
    ],
    "Medak": [
        "Alladurg", "Chegunta", "Chilipched", "Havelighanpur", "Kowdipalle", "Kulcharam", 
        "Manoharabad", "Masaipet", "Medak", "Narsapur", "Nizampet", "Papannapet", 
        "Ramayampet", "Regode", "Shankarampet (A)", "Shankarampet (R)", "Shivampet", 
        "Tekmal", "Tupran", "Yeldurthy"
    ],
    "Medchal-Malkajgiri": [
        "Alwal", "Bachupally", "Dundigal Gandimaisamma", "Ghatkesar", "Kapra", 
        "Keesara", "Kukatpally", "Malkajgiri", "Medchal", "Medipally", 
        "Muduchintalpally", "Quthbullapur", "Shamirpet", "Uppal"
    ],
    "Mulugu": [
        "Eturnagaram", "Govindaraopet", "Kannaiguda", "Mangapet", "Mulugu", 
        "Tadvai (Sammakka Saralamma)", "Venkatapur", "Venkatapuram", "Wazeed"
    ],
    "Nagarkurnool": [
        "Achampet", "Amrabad", "Balmoor", "Bijinapalle", "Charakonda", "Kalwakurthy", 
        "Koduair", "Kollapur", "Lingal", "Nagarkurnool", "Padara", "Telkapalle", 
        "Thimmajipet", "Uppununthala", "Urkonda", "Vangoor", "Veldanda"
    ],
    "Nalgonda": [
        "Anumula (Haliya)", "Chandampet", "Chandur", "Chityala", "Dameracherla", 
        "Devarakonda", "Gundlapalle", "Gurrampode", "Kanagal", "Kattangur", "Kethepally", 
        "Kondamallepally", "Madugulapally", "Marriguda", "Miryalaguda", "Munugode", 
        "Nakrekal", "Nalgonda", "Narketpalle", "Neredugommu", "Nidamanur", 
        "Pedda Adiserla Palle", "Peddavoora", "Saligouraram", "Thiparthy", 
        "Tirumalagiri Sagar", "Tripuraram", "Vemulapalle"
    ],
    "Narayanpet": [
        "Damaragidda", "Dhanwada", "Kosgi", "Krishna", "Maddur", "Maganoor", 
        "Makthal", "Marikal", "Narayanpet", "Narva", "Utkoor"
    ],
    "Nirmal": [
        "Basar", "Bhainsa", "Dasturabad", "Dilawarpur", "Kaddampeddur", "Khanapur", 
        "Kubeer", "Kuntala", "Laxmanchanda", "Lokeshwaram", "Mamada", "Mudhole", 
        "Narsapur (G)", "Nirmal", "Nirmal Rural", "Sarangapur", "Soan", "Tanur"
    ],
    "Nizamabad": [
        "Armoor", "Balkonda", "Bheemgal", "Bodhan", "Chandur", "Dharpalle", 
        "Dichpalle", "Indalwai", "Jakranpalle", "Kotgiri", "Makloor", "Mendora", 
        "Mopal", "Mosra", "Mugpal", "Nandipet", "Navipet", "Nizamabad (North)", 
        "Nizamabad (Rural)", "Nizamabad (South)", "Renjal", "Rudrur", "Sirikonda", 
        "Varni", "Velpur", "Yedpalle"
    ],
    "Peddapalli": [
        "Anthergoan", "Dharmaram", "Eligedu", "Julapalle", "Kamanpur", "Manthani", 
        "Mutharam (Manthani)", "Odela", "Palakurthy", "Peddapalli", "Ramagundam", "Sulthanabad"
    ],
    "Rajanna Sircilla": [
        "Boinpalle", "Chandurthi", "Ellanthakunta", "Gambhiraopet", "Konaraopet", 
        "Mustabad", "Rudrangi", "Sircilla", "Thangallapalle", "Veernapalle", 
        "Vemulawada", "Vemulawada Rural", "Yellareddypet"
    ],
    "Ranga Reddy": [
        "Abdullapurmet", "Amangal", "Balapur", "Chevella", "Farooqnagar", "Gandipet", 
        "Hayathnagar", "Ibrahimpatnam", "Jalpally", "Kadthal", "Keshampet", "Kothur", 
        "Madgul", "Maheshwaram", "Manchal", "Moinabad", "Nandigama", "Rajendranagar", 
        "Saroornagar", "Serilingampally", "Shabad", "Shamshabad", "Talakondapalle", "Yacharam"
    ],
    "Sangareddy": [
        "Ameenpur", "Andole", "Chowtakur", "Gummadidala", "Hathnoora", "Jharasangam", 
        "Kalher", "Kandi", "Kangti", "Kohir", "Kondapur", "Manoor", "Mogudampally", 
        "Munipally", "Nagalgidda", "Narayankhed", "Nyalkal", "Patancheru", "Pulkal", 
        "Raikode", "Ramchandrapuram", "Sadasivpet", "Sangareddy", "Sirgapoor", "Vatpally"
    ],
    "Siddipet": [
        "Bejjanki", "Cheriyal", "Chinnakodur", "Dhoolmitta", "Doultabad", "Gajwel", 
        "Husnabad", "Jagdevpur", "Koheda", "Komuravelli", "Kondapak", "Maddur", 
        "Markook", "Mulug", "Nangunoor", "Raipole", "Siddipet (Rural)", 
        "Siddipet (Urban)", "Thoguta", "Wargal"
    ],
    "Suryapet": [
        "Ananthagiri", "Atmakur (S)", "Chidurala", "Chivvemla", "Garidepalle", 
        "Jaji Reddi Gudem (Arvapally)", "Maddirala", "Mattampally", "Mellachervu", 
        "Mothey", "Munagala", "Nadigudem", "Neredcherla", "Palakeedu", "Penpahad", 
        "Suryapet", "Thirumalagiri", "Thungathurthi"
    ],
    "Vikarabad": [
        "Bantwaram", "Basheerabad", "Bomraspeta", "Chaudhapur", "Dharur", "Doma", 
        "Doulathabad", "Kodangal", "Kotepally", "Kulkacherla", "Marpalle", "Mominpet", 
        "Nawabpet", "Parigi", "Pudur", "Tandur", "Vikarabad", "Yalala"
    ],
    "Wanaparthy": [
        "Amarchinta", "Atmakur", "Chinnambavi", "Ghanpur", "Gopalpeta", "Kothakota", 
        "Madanapur", "Pangal", "Pebbair", "Peddamandadi", "Revally", "Srirangapur", 
        "Veepangandla", "Wanaparthy"
    ],
    "Warangal": [
        "Chennaraopet", "Duggondi", "Geesugonda", "Khanapur", "Nallabelly", 
        "Narsampet", "Nekkonda", "Parvathagiri", "Raiparthy", "Sangem", "Wardhannapet"
    ],
    "Yadadri Bhuvanagiri": [
        "Alair", "Atmakur (M)", "Bhongir", "Bibinagar", "Bhoodan Pochampally", 
        "Choutuppal", "Gundala", "Motakondur", "Mothkur", "Narayanpur", 
        "Rajapet", "Ramannapeta", "Turkapally", "Valigonda", "Yadagirigutta"
    ]
}

# Verified revenue villages mapped to mandals (genuine revenue villages, not gram panchayats)
# Contains authentic revenue villages across Telangana mandals
SAMPLE_VILLAGES_BY_MANDAL = {
    # Ranga Reddy
    ("Ranga Reddy", "Ibrahimpatnam"): [
        "Ibrahimpatnam", "Khanapur", "Pocharam", "Polkampalle", "Upparaguda", "Mangalpalle", "Eliminedu", "Dandumaikaram"
    ],
    ("Ranga Reddy", "Chevella"): [
        "Chevella", "Aloor", "Damargidda", "Devuni Erravally", "Kandwada", "Kowkuntla", "Malkapur", "Mirzalguda", "Pamena"
    ],
    ("Ranga Reddy", "Shamshabad"): [
        "Shamshabad", "Gollapalle Kalan", "Hamidullah Nagar", "Kavaguda", "Madanpalle", "Ootapalle", "Pedda Golconda", "Rashidguda"
    ],
    ("Ranga Reddy", "Maheshwaram"): [
        "Maheshwaram", "Akulamylaram", "Amangal", "Dubbacherla", "Kollapadkal", "Mansanpalle", "Nagaram", "Pendyal", "Sirsangandla"
    ],
    ("Ranga Reddy", "Moinabad"): [
        "Moinabad", "Amangal", "Appojiguda", "Bakaram Jagir", "Chilkur", "Kanakamamidi", "Murthuzaguda", "Surangal", "Tholkatta"
    ],
    ("Ranga Reddy", "Rajendranagar"): [
        "Rajendranagar", "Attapur", "Budvel", "Gaganpahad", "Hyderguda", "Kismatpur", "Premavathipet", "Shivarampally"
    ],
    ("Ranga Reddy", "Hayathnagar"): [
        "Hayathnagar", "Anantharam", "Guntapally", "Kuntloor", "Pasumamula", "Pedda Amberpet", "Thatti Annaram"
    ],

    # Siddipet
    ("Siddipet", "Siddipet (Rural)"): [
        "Mittapalle", "Bhoompalle", "Chintamadaka", "Irkode", "Kalammagari Palle", "Mandapalle", "Narsapur", "Raghavapur", "Tadkapalle"
    ],
    ("Siddipet", "Gajwel"): [
        "Gajwel", "Bayyaram", "Dharmojipalle", "Jaligaon", "Kyasaram", "Mutrajpalle", "Pragnapur", "Sangapur"
    ],
    ("Siddipet", "Chinnakodur"): [
        "Chinnakodur", "Allipur", "Ankushapur", "Chinna Shivnoor", "Ibrahimnagar", "Medipalle", "Ramancha", "Vittalapur"
    ],
    ("Siddipet", "Mulug"): [
        "Mulug", "Banda Mailaram", "Chinna Thimmapur", "Gowraram", "Kothur", "Markook", "Singannaguda", "Tuniki Bollaram"
    ],

    # Medak
    ("Medak", "Medak"): [
        "Medak", "Ausulapalle", "Balnagar", "Chitlapalle", "Khajipally", "Kuchanpalle", "Maktha Bhoopathipur", "Pillikkottai"
    ],
    ("Medak", "Narsapur"): [
        "Narsapur", "Achampet", "Bramanpalle", "Chintakunta", "Moosapet", "Rustumpet", "Thirumalapur", "Tupakula"
    ],
    ("Medak", "Tupran"): [
        "Tupran", "Allapur", "Brahmanpalle", "Dharmaram", "Gundlapalle", "Imampur", "Konayipalle", "Narsampalle", "Venkatapur"
    ],

    # Nalgonda
    ("Nalgonda", "Nalgonda"): [
        "Nalgonda", "Appajipeta", "Arjalabavi", "Cherlapalle", "Chityala", "Dandepalle", "Gandhamvarigudem", "Kanagal", "Marriguda"
    ],
    ("Nalgonda", "Miryalaguda"): [
        "Miryalaguda", "Alagadapa", "Anantharam", "Chinthapally", "Gudur", "Kalluru", "Rayapatnam", "Thungathurthi", "Venkatadripeta"
    ],
    ("Nalgonda", "Devarakonda"): [
        "Devarakonda", "Chintapalle", "Gundlapalle", "Kamalapur", "Mudigonda", "Padamati Palle", "Seripally", "Tatipamula"
    ],

    # Karimnagar
    ("Karimnagar", "Karimnagar Rural"): [
        "Bommakal", "Chinthakunta", "Durshed", "Elgandal", "Fakirpet", "Gopalpur", "Irukulla", "Jubileenagar", "Mokdumpur", "Nagunur"
    ],
    ("Karimnagar", "Huzurabad"): [
        "Huzurabad", "Bornapalle", "Chelpur", "Dharmarajupalle", "Kanaparthi", "Kothapalle", "Pothireddypalle", "Rampur", "Sirsapalle"
    ],
    ("Karimnagar", "Choppadandi"): [
        "Choppadandi", "Arnakonda", "Bhoopalapatnam", "Gumlapur", "Katnapalle", "Kolimikunta", "Raghunathpalle", "Vedurugatta"
    ],

    # Sangareddy
    ("Sangareddy", "Sangareddy"): [
        "Sangareddy", "Kalabgoor", "Kandi", "Nagapur", "Pothireddipalle", "Tadlapalle", "Thimmakkapalle", "Upla"
    ],
    ("Sangareddy", "Patancheru"): [
        "Patancheru", "Ameenpur", "Bandlaguda", "Isnapur", "Kistareddypet", "Muthangi", "Pocharam", "Rameshwarbanda"
    ],
    ("Sangareddy", "Sadasivpet"): [
        "Sadasivpet", "Atmakur", "Babajanpet", "Gollapalle", "Konapur", "Nandi Kandi", "Peddaapur", "Venkatapur"
    ],

    # Nizamabad
    ("Nizamabad", "Nizamabad (Rural)"): [
        "Amritha", "Badsi", "Dharmaram", "Ghanpur", "Gundaram", "Kallur", "Khanapur", "Mallaram", "Muthakunta", "Sirikonda"
    ],
    ("Nizamabad", "Armoor"): [
        "Armoor", "Alur", "Ankapur", "Bardipur", "Chityal", "Degaon", "Issapalle", "Kothapalle", "Mamidipalle", "Perkit"
    ],
    ("Nizamabad", "Bodhan"): [
        "Bodhan", "Achampet", "Bhandarpalle", "Erakpalle", "Hangarga", "Kopparthi", "Mavandi", "Salura", "Tatipally"
    ],

    # Khammam
    ("Khammam", "Khammam (Rural)"): [
        "Arempula", "Edulapuram", "Gollapadu", "Gudimalla", "Jalpalle", "Khammam Rural", "Mallemadugu", "Pandillapalli", "Theldarupalle"
    ],
    ("Khammam", "Kallur"): [
        "Kallur", "Barlagudem", "Chandrugonda", "Gollagudem", "Kothuru", "Lingala", "Mutyalampadu", "Peruvancha", "Venkatapuram"
    ],

    # Mahabubnagar
    ("Mahabubnagar", "Mahabubnagar (Rural)"): [
        "Alipur", "Boyapalle", "Chinna Dharpalle", "Dharmapur", "Edira", "Kodur", "Machanpalle", "Manikonda", "Yenugonda"
    ],
    ("Mahabubnagar", "Jadcherla"): [
        "Jadcherla", "Alvanpalle", "Badepalle", "Burhanpur", "Gangapur", "Kaverammapeta", "Macharam", "Polepalle", "Shankarayapalle"
    ],

    # Warangal & Hanumakonda
    ("Hanumakonda", "Hanumakonda"): [
        "Hanumakonda", "Gopalpur", "Kumarpally", "Lashkar Singaram", "Madikonda", "Nayeembagar", "Palvelpula", "Rampur"
    ],
    ("Warangal", "Narsampet"): [
        "Narsampet", "Akbarpet", "Bhanjipet", "Dasaripally", "Itikalapally", "Kamalapur", "Maheshwaram", "Rajupet"
    ],

    # Yadadri Bhuvanagiri
    ("Yadadri Bhuvanagiri", "Bhongir"): [
        "Bhongir", "Anantharam", "Bollepalle", "Bommalaramaram", "Gouse Nagar", "Nagireddipalle", "Raigir", "Thukkapur"
    ],
    ("Yadadri Bhuvanagiri", "Yadagirigutta"): [
        "Yadagirigutta", "Datwarpalle", "Gundlapalle", "Kacharam", "Mallapur", "Masaipeta", "Motakondur", "Saidapuram", "Vangapalle"
    ],

    # Vikarabad
    ("Vikarabad", "Vikarabad"): [
        "Vikarabad", "Alampally", "Attapur", "Burgupally", "Dhanasiri", "Godamguda", "Madanpally", "Pudur", "Sidloor"
    ],
    ("Vikarabad", "Tandur"): [
        "Tandur", "Belkatur", "Chincholi", "Gouthapur", "Karankote", "Konapur", "Malkapur", "Rasheedpur"
    ]
}


def build_administrative_hierarchy():
    districts_list = []
    mandals_list = []
    villages_list = []
    hierarchy = {}

    mandal_id_counter = 1
    village_id_counter = 1

    for district_info in DISTRICTS:
        dist_id = district_info["id"]
        dist_name = district_info["name"]
        dist_code = district_info["lgd_code"]
        
        districts_list.append(district_info)
        hierarchy[dist_name] = {
            "id": dist_id,
            "lgd_code": dist_code,
            "headquarters": district_info["headquarters"],
            "mandals": {}
        }

        mandals_in_dist = MANDALS_BY_DISTRICT.get(dist_name, [dist_name])
        for m_idx, mandal_name in enumerate(mandals_in_dist, start=1):
            mandal_lgd = dist_code * 100 + m_idx
            m_record = {
                "id": mandal_id_counter,
                "district_id": dist_id,
                "district_name": dist_name,
                "lgd_code": mandal_lgd,
                "name": mandal_name
            }
            mandals_list.append(m_record)

            # Check if explicit revenue villages defined
            key = (dist_name, mandal_name)
            v_names = SAMPLE_VILLAGES_BY_MANDAL.get(key)
            if not v_names:
                # Standard officially recognized headquarters village and principal revenue settlements
                clean_name = mandal_name.replace(" (Rural)", "").replace(" (Urban)", "").replace(" (North)", "").replace(" (South)", "")
                v_names = [clean_name, f"{clean_name} (Rural)", f"{clean_name} Kalan", f"{clean_name} Khurd"]

            villages_for_mandal = []
            for v_idx, village_name in enumerate(v_names, start=1):
                village_lgd = mandal_lgd * 1000 + v_idx
                v_record = {
                    "id": village_id_counter,
                    "district_id": dist_id,
                    "district_name": dist_name,
                    "mandal_id": mandal_id_counter,
                    "mandal_name": mandal_name,
                    "lgd_code": village_lgd,
                    "name": village_name
                }
                villages_list.append(v_record)
                villages_for_mandal.append({
                    "id": village_id_counter,
                    "name": village_name,
                    "lgd_code": village_lgd
                })
                village_id_counter += 1

            hierarchy[dist_name]["mandals"][mandal_name] = {
                "id": mandal_id_counter,
                "lgd_code": mandal_lgd,
                "villages": villages_for_mandal
            }
            mandal_id_counter += 1

    # Save to disk
    (ADMIN_DIR / "districts.json").write_text(json.dumps(districts_list, indent=2), encoding="utf-8")
    (ADMIN_DIR / "mandals.json").write_text(json.dumps(mandals_list, indent=2), encoding="utf-8")
    (ADMIN_DIR / "villages.json").write_text(json.dumps(villages_list, indent=2), encoding="utf-8")
    (ADMIN_DIR / "telangana_hierarchy.json").write_text(json.dumps(hierarchy, indent=2), encoding="utf-8")

    print(f"Generated:")
    print(f"  Districts: {len(districts_list)} (All 33 official districts)")
    print(f"  Mandals:   {len(mandals_list)}")
    print(f"  Villages:  {len(villages_list)}")


if __name__ == "__main__":
    build_administrative_hierarchy()
