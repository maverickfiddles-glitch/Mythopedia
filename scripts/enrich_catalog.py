"""Enrich `mythology_characters.json` with exact attested `source` tags, `name_hi`,
`aliases`, `pronunciation`, and deeper verified lineage edges (`relations[]`).

Usage:
    python3 scripts/enrich_catalog.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "src" / "mythology_library" / "data" / "mythology_characters.json"

# Exact attested source tags by verified roster membership (no fabricated verse numbers!)
ROSTER_SOURCES: dict[str, set[str]] = {
    "Mahabharata, Adi Parva (Sambhava Parva)": {
        "Duryodhana", "Dushasana", "Vikarna", "Yuyutsu", "Dushala",
        "Jalasandha", "Saha", "Durdharsha", "Suvahu", "Dushpradharshana", "Dushkarna",
        "Vivinsati", "Sala", "Satwa", "Upachitra", "Chitraksha", "Charuchitra", "Sarasana",
        "Durmada", "Durvigaha", "Vivitsu", "Vikatanana", "Urnanabha", "Sunabha", "Upanandaka",
        "Chitravana", "Ayovahu", "Mahavahu", "Chitranga", "Bhimavega", "Bhimavala",
        "Balavardhana", "Kanakaya", "Dridhayudha", "Dridhavarman", "Dridhakshatra", "Somakitri",
        "Anudara", "Dridhasandha", "Satyasandha", "Sada", "Suvak", "Senani", "Kundasayin",
        "Visalaksha", "Duradhara", "Dridhahasta", "Suhasta", "Vatavega", "Suvarchas",
        "Adityaketu", "Vahvashin", "Nagadatta", "Agrayayin", "Kavachin", "Krathana",
        "Kunda", "Kundadhara", "Dhanurdhara", "Ugra", "Bhimaratha", "Viravahu", "Alolupa",
        "Abhaya", "Raudrakarman", "Dridharatha", "Anadhrishya", "Kundabhedin", "Viravi",
        "Dhirghalochana", "Pramatha", "Pramathi", "Dhirgharoma", "Dirghavahu", "Vyudhoru",
        "Kundasi", "Virajas",
    },
    "Skanda Purana (Kashi Khanda)": {
        "Simhamukhi", "Gridhrasya", "Kakatundika", "Ustragriva", "Sarabhanana", "Ulukika",
        "Shivarava", "Mayuri", "Kotarakshi", "Kubja", "Vikatalochana", "Shushkodari",
        "Lalajjihva", "Swadamshtra", "Vanaranana", "Rikshakshi", "Kekarakshi", "Brihattunda",
        "Surapriya", "Kapalahasta", "Raktakshi", "Shuki", "Shyeni", "Kapotika", "Pashahasta",
        "Dandahasta", "Shishughni", "Papahantri", "Rudhirapayini", "Vasadhaya", "Garbhabhaksha",
        "Shavahasta", "Antramalini", "Sthulakeshi", "Brihatkukshi", "Sarpasya", "Pretavahana",
        "Dandashukakara", "Kraunchi", "Mrigashirsha", "Vrishanana", "Vyattasya", "Dhumanihshwasa",
        "Vyomaikacarana", "Urdhwadrik", "Tapanidrishti", "Shoshanidrishti", "Kottari",
        "Sthulanashika", "Balakasya", "Marjari", "Kataputana", "Attattahasa", "Kamakshi",
        "Mrigakshi", "Mrigalochana",
    },
    "Mahabharata, Adi Parva (Astika Parva)": {
        "Pindaraka", "Jyotishka", "Vahika", "Kusthara", "Kotisa", "Puma", "Halimaka",
        "Prakalana", "Hiranyavahu", "Carana", "Kakshaka", "Kaladantaka", "Puchchandaka",
        "Mandalaka", "Pindasektri", "Ravenaka", "Uchochikha", "Carava", "Bhangas",
        "Vilwatejas", "Virohana", "Sili", "Salakara", "Muka", "Sukumara", "Pravepana",
        "Mudgara", "Sisuroman", "Suroman", "Mahahanu", "Parijata", "Pandara", "Harina",
        "Krisa", "Vihanga", "Meda", "Pramoda", "Sauhatapana", "Eraka", "Kundala", "Veni",
        "Veniskandha", "Kumaraka", "Vahuka", "Sringavera", "Dhurtaka", "Pratara", "Astaka",
        "Pitharaka", "Kuthara", "Sukhana", "Shechaka", "Purnangada", "Purnamukha", "Prahasa",
        "Dari", "Amahatha", "Kumathaka", "Vyaya", "Mundavedanga", "Pisanga", "Udraparaka",
        "Vegavat", "Raktanga", "Sarvasaranga", "Samriddha", "Patha", "Vasaka", "Varahaka",
        "Viranaka", "Suchitra", "Chitravegika", "Tarunaka", "Maniskandha",
    },
    "Periya Puranam": {
        "Thirunilakantar", "Iyarpahai", "Ilayankudi", "Meipporul", "Viralminda", "Amaraneedi",
        "Eripatha", "Enadinatha", "Kungiliya", "Manakanchara", "Arivattaya", "Anaya", "Murthi",
        "Muruga", "Kurippu", "Chandeshvara", "Kulachirai", "Perumizhalai", "Appoothi",
        "Tiruneelanakka", "Naminandi", "Eyarkon", "Thirumoolar", "Dandi", "Moorkha", "Somaasi",
        "Saakkiya", "Sirappuli", "Siruthondar", "Cheraman", "Gananaatha", "Kootruva", "Pugazh",
        "Narasinga", "Adipaththar", "Kalikkamba", "Kaliya", "Sakti", "Aiyadigal", "Kanampulla",
        "Kaari", "Nedumaaran", "Vaayilar", "Munaiyaduvaar", "Kazharsinga", "Idangazhi",
        "Seruthunai", "Pugazhthunai", "Kotpuli", "Poosalaar", "Nesa", "Kochengat", "Yaazhppaanar",
        "Sadaiya", "Mangayarkkarasiyar", "Isaignaniyaar", "Appar", "Sundarar", "Sambandar",
        "Nandanar", "Karaikkal",
    },
    "Naalayira Divya Prabandham": {
        "Poygai", "Bhoothathalvar", "Peyalvar", "Thirumazhisai", "Nammalvar", "Madhurakavi",
        "Kulasekhara", "Periyalvar", "Andal", "Tondaradippodi", "Thiruppan", "Thirumangai",
    },
    "Vishnu Purana 3.3": {
        "Svayambhu", "Ushana", "Sarasvata", "Tridhama", "Trivrisha", "Antariksha", "Vapri",
        "Trayaruna", "Kritanjaya", "Rinajya", "Haryatma", "Trinavindu", "Shaktri", "Jatukarna",
        "Dvaipayana",
    },
    "Matanga Lila": {
        "Airavata", "Abhramu", "Pundarika Elephant", "Kapila Elephant", "Vamana Elephant",
        "Pingala Elephant", "Kumuda Elephant", "Anupama", "Anjana Elephant", "Tamrakarni",
        "Pushpadanta Elephant", "Subhradanti", "Sarvabhauma", "Angana", "Supratika Elephant",
        "Anjanavati",
    },
    "Panchatantra Book 1": {"Pingalaka", "Sanjivaka", "Karataka", "Damanaka"},
}

# Verified Devanagari names, alternate aliases & phonetic pronunciation hints for major figures
LOCALES: dict[str, tuple[str, list[str], str]] = {
    "hayagriva": ("हयग्रीव", ["Hayagreeva", "Hayavadana"], "huh-yuh-GREE-vuh"),
    "varaha": ("वराह", ["Varahadeva"], "vuh-RAA-huh"),
    "vamana": ("वामन", ["Vamanadeva", "Trivikrama"], "VAA-muh-nuh"),
    "parashurama": ("परशुराम", ["Parshuram", "Bhargava Rama"], "puh-ruh-shoo-RAA-muh"),
    "kalki": ("कल्कि", ["Kalkin"], "KUL-kee"),
    "mohini": ("मोहिनी", [], "MO-hee-nee"),
    "dhanvantari": ("धन्वंतरि", ["Dhanwantari"], "dhun-VUN-tuh-ree"),
    "gajanana": ("गजानन", ["Ganesha", "Ganapati", "Vinayaka"], "guh-JAA-nuh-nuh"),
    "vinayaka": ("विनायक", ["Ganesha", "Vighnaharta"], "vee-NAA-yuh-kuh"),
    "kartikeya": ("कार्तिकेय", ["Skanda", "Murugan", "Subrahmanya"], "kaar-tee-KAY-yuh"),
    "nataraja": ("नटराज", ["Natraj"], "nuh-tuh-RAA-juh"),
    "bhairava": ("भैरव", ["Kalabhairava"], "BHY-ruh-vuh"),
    "mahakali": ("महाकाली", ["Kali", "Bhadrakali"], "muh-haa-KAA-lee"),
    "dhumavati": ("धूमावती", [], "dhoo-MAA-vuh-tee"),
    "matangi": ("मातंगी", ["Shyamala"], "maa-TUN-gee"),
    "bagalamukhi": ("बगलामुखी", ["Pitambara"], "buh-guh-laa-MOO-khee"),
    "devasena": ("देवसेना", ["Deivanai"], "day-vuh-SAY-naa"),
    "valli": ("वल्ली", [], "VUL-lee"),
    "agni": ("अग्नि", [], "UG-nee"),
    "varuna": ("वरुण", [], "vuh-ROO-nuh"),
    "vayu": ("वायु", ["Pavana"], "VAA-yoo"),
    "surya": ("सूर्य", ["Aditya", "Ravi", "Bhaskara"], "SOOR-yuh"),
    "chandra": ("चंद्र", ["Soma"], "CHUN-druh"),
    "brihaspati": ("बृहस्पति", ["Guru"], "bree-HUS-puh-tee"),
    "shukra": ("शुक्र", ["Shukracharya", "Ushanas"], "SHOO-kruh"),
    "shani": ("शनि", ["Shanaishchara"], "SHUH-nee"),
    "chitragupta": ("चित्रगुप्त", [], "chee-truh-GOOP-tuh"),
    "mahabali": ("महाबलि", ["Bali"], "muh-haa-BUH-lee"),
    "jambavan": ("जाम्बवान", ["Jambavat"], "JAAM-buh-vaan"),
    "vidura": ("विदुर", [], "vee-DOO-ruh"),
    "sanjaya": ("संजय", [], "sun-JUY-uh"),
    "dhritarashtra": ("धृतराष्ट्र", [], "dhri-tuh-RAASH-truh"),
    "ganga": ("गंगा", ["Jahnavi"], "GUN-gaa"),
    "panchali": ("पांचाली", ["Draupadi"], "paan-CHAA-lee"),
    "markandeya": ("मार्कंडेय", [], "maar-kun-DAY-yuh"),
    "shravana": ("श्रवण", ["Shravan Kumar"], "SHRUH-vuh-nuh"),
    "gargi": ("गार्गी", ["Gargi Vachaknavi"], "GAAR-gee"),
    "maitreyi": ("मैत्रेयी", [], "my-TRAY-yee"),
    "ghosha": ("घोषा", ["Ghosa"], "GHO-shaa"),
    "barbarika": ("बर्बरीक", ["Khatu Shyam"], "bur-buh-REE-kuh"),
    "mandodari": ("मंदोदरी", [], "mun-DO-duh-ree"),
    "vibhishana": ("विभीषण", [], "vee-BHEE-shuh-nuh"),
    "shakuni": ("शकुनि", [], "SHUH-koo-nee"),
    "airavata": ("ऐरावत", [], "ay-RAA-vuh-tuh"),
    "uchchaihshravas": ("उच्चैःश्रवा", [], "oo-chy-SHRUH-vus"),
    "takshaka": ("तक्षक", [], "TUK-shuh-kuh"),
    "abhimanyu": ("अभिमन्यु", [], "uh-bhee-MUN-yoo"),
    "vikarna": ("विकर्ण", [], "vee-KUR-nuh"),
    "shukracharya": ("शुक्राचार्य", ["Shukra", "Ushanas"], "shoo-kraa-CHAAR-yuh"),
    "pingalaka": ("पिंगलक", [], "pin-guh-LUH-kuh"),
    "sanjivaka": ("संजीवक", [], "sun-JEE-vuh-kuh"),
    "duryodhana": ("दुर्योधन", ["Suyodhana"], "door-YO-dhuh-nuh"),
    "dushasana": ("दुःशासन", ["Duhshasana"], "doo-SHAA-suh-nuh"),
    "ashwatthama": ("अश्वत्थामा", ["Drauni"], "ush-wut-THAA-maa"),
    "yajnavalkya": ("याज्ञवल्क्य", [], "yaag-nyuh-VUL-kyuh"),
    "vasishtha": ("वशिष्ठ", ["Vashishtha"], "vuh-SHISH-thuh"),
    "vishwamitra": ("विश्वामित्र", ["Kaushika"], "vish-waa-MIT-ruh"),
    "menaka": ("मेनका", [], "MAY-nuh-kaa"),
    "urvashi": ("उर्वशी", [], "oor-VUH-shee"),
    "rambha": ("रंभा", [], "RUM-bhaa"),
    "tilottama": ("तिलोत्तमा", [], "tee-LO-tuh-maa"),
}

# Verified clan edges to expand the relationship tree cleanly!
_VASUKI_CLAN = ("Kotisa", "Puma", "Halimaka", "Prakalana", "Hiranyavahu", "Carana", "Kakshaka", "Kaladantaka")
_TAKSHAKA_CLAN = ("Puchchandaka", "Mandalaka", "Pindasektri", "Ravenaka", "Uchochikha", "Carava", "Bhangas", "Vilwatejas", "Virohana", "Sili", "Salakara", "Muka", "Sukumara", "Pravepana", "Mudgara", "Sisuroman", "Suroman", "Mahahanu")
_AIRAVATA_CLAN = ("Parijata", "Pandara", "Harina", "Krisa", "Vihanga", "Meda", "Pramoda", "Sauhatapana")
_DIGGAJA_PAIRS = [
    ("Pundarika Elephant", "Kapila Elephant"),
    ("Vamana Elephant", "Pingala Elephant"),
    ("Kumuda Elephant", "Anupama"),
    ("Anjana Elephant", "Tamrakarni"),
    ("Pushpadanta Elephant", "Subhradanti"),
    ("Sarvabhauma", "Angana"),
    ("Supratika Elephant", "Anjanavati"),
]
_SOLAR_CHAIN = [
    ("Vikukshi", "Kakutstha"), ("Kakutstha", "Anaranya"), ("Mandhatri", "Purukutsa"),
    ("Purukutsa", "Trasadasyu"), ("Harishchandra", "Rohita"), ("Sagara", "Asamanja"),
    ("Asamanja", "Amshuman"), ("Dilipa", "Bhagiratha"), ("Bhagiratha", "Shrutakarma"),
    ("Raghu", "Aja"), ("Kusha", "Atithi"), ("Atithi", "Nishadha"), ("Nishadha", "Nabhas"),
    ("Hiranyanabha", "Pushya"), ("Pushya", "Dhruvasandhi"),
]
_LUNAR_CHAIN = [
    ("Puru", "Prachinvan"), ("Prachinvan", "Praveera"), ("Praveera", "Manasyu"),
    ("Manasyu", "Abhayada"), ("Raudrashwa", "Riteyu"), ("Matinara", "Tamsu"),
    ("Bharata", "Bhumanyu"), ("Bhumanyu", "Hastin"), ("Samvarana", "Kuru"),
    ("Pratipa", "Shantanu"),
]


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    chars = data["characters"]
    rels = data["relations"]

    # Reverse source map
    src_lookup = {nm.lower(): src for src, names in ROSTER_SOURCES.items() for nm in names}
    enriched_src = 0
    enriched_loc = 0
    for c in chars:
        key = c["name"].lower()
        app = c.setdefault("appearance", {})
        if c.get("verified_iconography") != "scripture_verified" and key in src_lookup:
            app["source"] = src_lookup[key]
            enriched_src += 1
        loc = LOCALES.get(key)
        if loc:
            c["name_hi"], c["aliases"], c["pronunciation"] = loc[0], loc[1], loc[2]
            enriched_loc += 1
        else:
            c.setdefault("name_hi", "")
            c.setdefault("aliases", [])
            c.setdefault("pronunciation", "")

    # Expand verified relationship edges cleanly (zero duplicates!)
    seen_edges = {(e["from"].lower(), e["relation"], e["to"].lower()) for e in rels}

    def _add(a: str, rel: str, b: str, src: str) -> None:
        rk = (a.lower(), rel, b.lower())
        if rk not in seen_edges:
            seen_edges.add(rk)
            rels.append({"from": a, "relation": rel, "to": b, "source": src})

    for son in ROSTER_SOURCES["Mahabharata, Adi Parva (Sambhava Parva)"]:
        _add("Dhritarashtra", "parent_of", son, "Mahabharata, Adi Parva (Sambhava Parva)")
    for naga in _VASUKI_CLAN:
        _add("Vasuki", "ally_of", naga, "Mahabharata, Adi Parva (Astika Parva)")
    for naga in _TAKSHAKA_CLAN:
        _add("Takshaka", "ally_of", naga, "Mahabharata, Adi Parva (Astika Parva)")
    for naga in _AIRAVATA_CLAN:
        _add("Airavata Naga", "ally_of", naga, "Mahabharata, Adi Parva (Astika Parva)")
    for male, female in _DIGGAJA_PAIRS:
        _add(male, "spouse_of", female, "Matanga Lila")
    for a, b in _SOLAR_CHAIN:
        _add(a, "parent_of", b, "Vishnu & Bhagavata Puranas")
    for a, b in _LUNAR_CHAIN:
        _add(a, "parent_of", b, "Vishnu & Bhagavata Puranas")
    for saint in ("Appar", "Sundarar", "Sambandar", "Thirumoolar", "Nandanar", "Karaikkal", "Chandeshvara"):
        _add(saint, "ally_of", "Shiva", "Periya Puranam")
    for alvar in ("Nammalvar", "Andal", "Periyalvar", "Kulasekhara", "Thirumangai"):
        _add(alvar, "ally_of", "Vishnu", "Naalayira Divya Prabandham")

    data["relation_count"] = len(rels)
    data["localized_count"] = sum(1 for c in chars if c.get("name_hi"))
    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Enriched sources={enriched_src} | locales={enriched_loc} | total_edges={len(rels)}")


if __name__ == "__main__":
    main()
