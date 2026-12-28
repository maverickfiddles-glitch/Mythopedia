"""Add v0.5.0 grand attested expansion across all 6 requested categories:
  1. Missing Vedic/Puranic gods & regional deities
  2. Beloved goddesses & the 32 missing Chausath (64) Yoginis
  3. Sacred river goddesses
  4. Missing asuras, danavas & Ravana's generals
  5. Attested Vanara Sena heroes (Valmiki Ramayana)
  6. Significant humans & mythical creatures / divine hounds / vahanas

Strictly unique, genuinely attested entries — zero fake names, zero Sahasranama padding,
zero fabricated verse numbers.

Usage:
    python3 scripts/add_v050_grand_catalog.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "src" / "mythology_library" / "data" / "mythology_characters.json"


def _e(
    name: str,
    tradition: str,
    archetype: str,
    role: str,
    *,
    species: str = "human",
    is_female: bool = False,
    arms: int = 2,
    headgear: str = "mukut",
    prop: str = "none",
    facial: str = "serene",
    expression: str = "serene",
    hair_style: str = "short",
    has_cape: bool = False,
    pose: str = "stand",
    scale: float = 1.04,
    skin: list[int],
    robe: list[int],
    trim: list[int],
    verified: str = "tradition_default",
    attire_desc: str = "",
    features: str = "",
    mount: str = "",
    source: str,
    bio: str = "",
    deeds: list[str] | None = None,
    name_hi: str = "",
    aliases: list[str] | None = None,
    pronunciation: str = "",
) -> dict[str, Any]:
    return {
        "name": name,
        "tradition": tradition,
        "archetype": archetype,
        "role": role,
        "species": species,
        "is_female": is_female,
        "arms": arms,
        "headgear": headgear,
        "prop": prop,
        "facial": facial,
        "expression": expression,
        "hair_style": hair_style,
        "has_cape": has_cape,
        "pose": pose,
        "scale": scale,
        "skin": skin,
        "robe": robe,
        "trim": trim,
        "verified_iconography": verified,
        "appearance": {
            "attire_desc": attire_desc,
            "distinctive_features": features,
            "mount": mount,
            "source": source,
        },
        "bio": bio,
        "deeds": deeds or [],
        "name_hi": name_hi,
        "aliases": aliases or [],
        "pronunciation": pronunciation,
    }


NEW_ENTRIES: list[dict[str, Any]] = [
    # ------------------------------------------------------------------
    # 1. Missing Vedic & Puranic Gods / Regional Deities
    # ------------------------------------------------------------------
    _e("Dhata", "Vedas", "deity_cosmic", "deity", arms=4, prop="lotus", skin=[236, 192, 128], robe=[238, 178, 54], trim=[248, 224, 138], attire_desc="golden solar silk", features="one of the Dwadasha Adityas presiding over order and creation", source="Rigveda & Mahabharata (Adi Parva)", name_hi="धाता"),
    _e("Vivasvan", "Vedas", "deity_cosmic", "deity", arms=4, prop="chakra", skin=[242, 174, 68], robe=[228, 118, 36], trim=[252, 224, 112], attire_desc="radiant dawn-gold chariot robes", features="solar Aditya, father of Yama, Yami, and Vaivasvata Manu", source="Rigveda & Bhagavad Gita 4.1", name_hi="विवस्वान"),
    _e("Dhara", "Vedas", "deity_cosmic", "deity", prop="staff", skin=[198, 148, 108], robe=[128, 92, 58], trim=[228, 178, 72], attire_desc="earth-toned Vedic vestments", features="one of the Ashta Vasus associated with earth", source="Mahabharata (Adi Parva)", name_hi="धरा"),
    _e("Ahas", "Vedas", "deity_cosmic", "deity", prop="lantern", skin=[228, 188, 134], robe=[248, 232, 184], trim=[234, 176, 56], attire_desc="bright daylight ivory silk", features="one of the Ashta Vasus embodying day", source="Mahabharata (Adi Parva)", name_hi="अहस्"),
    _e("Anala", "Vedas", "deity_cosmic", "deity", prop="lantern", skin=[228, 124, 58], robe=[186, 52, 34], trim=[252, 208, 86], attire_desc="flame-crimson Vedic robes", features="one of the Ashta Vasus embodying sacred fire", source="Mahabharata (Adi Parva)", name_hi="अनल"),
    _e("Ekapada", "Shiva", "deity_cosmic", "deity", headgear="jata", prop="trishul", skin=[174, 182, 198], robe=[206, 118, 48], trim=[246, 236, 214], attire_desc="ascetic ash-marked form", features="one-footed Vedic-Rudra aspect among the Ekadasha Rudras", source="Rigveda & Vishnu Purana", name_hi="एकपाद"),
    _e("Harana", "Shiva", "deity_cosmic", "deity", headgear="jata", prop="trishul", skin=[166, 174, 194], robe=[192, 92, 42], trim=[244, 226, 188], attire_desc="ascetic saffron drape", features="one of the eleven Rudras in Puranic lists", source="Matsya Purana", name_hi="हरण"),
    _e("Ishvara", "Shiva", "deity_cosmic", "deity", headgear="jata", prop="trishul", skin=[162, 176, 198], robe=[218, 122, 42], trim=[248, 238, 218], attire_desc="tiger-skin and vibhuti", features="sovereign Rudra aspect symbolizing cosmic lordship", source="Shiva Purana", name_hi="ईश्वर"),
    _e(
        "Balabhadra", "Vishnu", "royal_monarch", "deity",
        prop="mace", expression="smile", scale=1.08,
        skin=[244, 238, 226], robe=[48, 92, 158], trim=[246, 204, 82],
        verified="scripture_verified",
        attire_desc="deep blue silk vestments of the Puri Jagannatha triad",
        features="white-faced elder brother in the sacred Jagannatha triad with plough and mace",
        source="Skanda Purana (Purushottama Kshetra Mahatmya)",
        bio="Elder brother of Jagannatha and Subhadra worshiped in the Puri temple triad.",
        deeds=["Presides alongside Jagannatha and Subhadra during the annual Ratha Yatra"],
        name_hi="बलभद्र", aliases=["Balarama Puri"], pronunciation="buh-luh-BHUD-ruh",
    ),
    _e(
        "Venkateswara", "Vishnu", "deity_cosmic", "deity",
        arms=4, prop="chakra", expression="serene", scale=1.08,
        skin=[58, 62, 78], robe=[242, 188, 52], trim=[186, 38, 48],
        verified="scripture_verified",
        attire_desc="gold-bordered yellow silk with Tirupati white-red namam mark",
        features="dark standing form of Vishnu at Tirumala holding conch and chakra with varada mudra",
        source="Varaha Purana & Bhavishya Purana (Venkatachala Mahatmya)",
        bio="Revered form of Vishnu presiding on the seven hills of Tirumala (Seshachalam).",
        deeds=["Descended in Kali Yuga to grant refuge and grace to devotees at Tirumala"],
        name_hi="वेंकटेश्वर", aliases=["Balaji", "Srinivasa", "Tirupati Balaji"], pronunciation="ven-kuh-TAYSH-wuh-ruh",
    ),
    _e(
        "Khandoba", "Shiva", "royal_monarch", "deity",
        prop="sword", facial="mustache", expression="determined", has_cape=True, scale=1.08,
        skin=[196, 138, 86], robe=[236, 186, 42], trim=[158, 34, 42],
        verified="scripture_verified",
        attire_desc="turmeric-gold (bhandara) warrior garments and royal crown",
        features="fierce Deccan form of Shiva as guardian king riding a horse with khanda sword",
        mount="Horse",
        source="Malhari Mahatmya (Brahmanda Purana tradition)",
        bio="Fierce form of Shiva (Martanda Bhairava) widely revered in Maharashtra and Karnataka.",
        deeds=["Defeated the demon brothers Mani and Malla to protect sages"],
        name_hi="खंडोबा", aliases=["Malhari", "Martanda Bhairava"], pronunciation="khun-DO-baa",
    ),
    _e("Nara", "Vishnu", "ascetic_sage", "sage", headgear="jata", prop="bow", expression="serene", scale=1.06, skin=[188, 136, 92], robe=[238, 224, 192], trim=[218, 162, 54], attire_desc="hermitage bark-and-cotton robes at Badarikashrama", features="twin sage with Narayana Rishi, earlier birth of Arjuna", source="Mahabharata & Bhagavata Purana", bio="Ancient sage twin of Narayana Rishi practicing eternal penance at Badarikashrama.", name_hi="नर"),

    # ------------------------------------------------------------------
    # 2. Beloved Goddesses & 32 Missing Chausath (64) Yoginis
    # ------------------------------------------------------------------
    _e(
        "Meenakshi", "Devi", "deity_cosmic", "deity",
        is_female=True, arms=2, prop="lotus", expression="smile", hair_style="braid_flowers", scale=1.06,
        skin=[108, 158, 118], robe=[42, 132, 82], trim=[248, 208, 82],
        verified="scripture_verified",
        attire_desc="emerald-green Madurai silk saree with temple gold ornaments and parrot",
        features="emerald-hued queen goddess of Madurai with fish-shaped eyes",
        source="Tiruvilayadal Puranam & Tamil Sangam-Agama tradition",
        bio="Warrior princess and patron goddess of Madurai, form of Parvati wedded to Sundareswarar (Shiva).",
        deeds=["Ruled Madurai righteously before meeting Shiva on Mount Kailasa"],
        name_hi="मीनाक्षी", aliases=["Minakshi"], pronunciation="mee-NAAK-shee",
    ),
    _e(
        "Vishalakshi", "Devi", "deity_cosmic", "deity",
        is_female=True, arms=4, prop="lotus", expression="smile", hair_style="long_flowing", scale=1.06,
        skin=[228, 174, 126], robe=[184, 34, 54], trim=[248, 212, 88],
        verified="scripture_verified",
        attire_desc="Banarasi crimson-gold silk saree",
        features="wide-eyed Shakti Peetha goddess presiding in Kashi",
        source="Skanda Purana (Kashi Khanda)",
        bio="Presiding Shakti Peetha form of Devi in Varanasi (Kashi).",
        name_hi="विशालाक्षी", pronunciation="vee-shaa-LAAK-shee",
    ),
    _e(
        "Annapurna", "Devi", "deity_cosmic", "deity",
        is_female=True, arms=2, prop="pot", expression="smile", hair_style="long_flowing", scale=1.06,
        skin=[226, 172, 124], robe=[194, 46, 52], trim=[248, 208, 82],
        verified="scripture_verified",
        attire_desc="crimson-saffron silk saree adorned with gold jewelry",
        features="compassionate goddess of nourishment holding jeweled bowl and ladle",
        source="Skanda Purana (Kashi Khanda) & Annapurna Stotram",
        bio="Form of Parvati who nourishes the universe, especially revered in Kashi.",
        deeds=["Offered alms of food to Shiva himself as cosmic reminder of sustenance"],
        name_hi="अन्नपूर्णा", pronunciation="un-nuh-POOR-naa",
    ),
    _e("Santoshi", "Devi", "woman_grace", "deity", is_female=True, prop="lotus", expression="smile", hair_style="long_flowing", scale=1.04, skin=[228, 178, 134], robe=[218, 52, 68], trim=[248, 208, 84], attire_desc="vermilion-and-gold silk saree", features="goddess of contentment and peace", source="20th-century North Indian devotional tradition", name_hi="संतोषी माता", aliases=["Santoshi Mata"]),
    _e("Sheetala", "Devi", "woman_grace", "deity", is_female=True, prop="pot", expression="serene", hair_style="long_flowing", scale=1.04, skin=[224, 174, 132], robe=[238, 118, 42], trim=[248, 232, 198], attire_desc="neem-and-saffron drape", features="cooling goddess holding water pot, neem leaves, and broom", mount="Donkey", source="Skanda Purana & regional folk tradition", name_hi="शीतला", aliases=["Shitala"]),
    _e("Mariamman", "Devi", "deity_cosmic", "deity", is_female=True, arms=4, prop="trishul", expression="determined", hair_style="long_flowing", scale=1.06, skin=[216, 152, 98], robe=[178, 34, 46], trim=[248, 208, 76], attire_desc="crimson Tamil temple silk with neem garland", features="fierce-yet-protective South Indian goddess of rain and healing", source="South Indian Agama & regional Tamil tradition", name_hi="मारियम्मन"),
    _e("Niladevi", "Devi", "woman_grace", "deity", is_female=True, prop="lotus", expression="smile", hair_style="long_flowing", scale=1.04, skin=[172, 146, 184], robe=[46, 62, 128], trim=[244, 206, 86], attire_desc="indigo-blue silk saree with gold trim", features="third consort of Vishnu alongside Sri and Bhu in Sri Vaishnava tradition", source="Sri Vaishnava Agamas & Divya Prabandham", name_hi="नीलादेवी", aliases=["Nila Devi"]),
    *[
        _e(
            nm, "Devi", "deity_cosmic", "deity",
            is_female=True, arms=4, prop=pr, expression="determined", hair_style="long_flowing", scale=1.04,
            skin=[208, 148, 108], robe=rb, trim=[242, 196, 76],
            attire_desc="crimson-ochre Shakta yogini vestments with gold ornaments",
            features=f"attested Yogini from the Chausath (64) Yogini Shakta tradition",
            source="Chausath Yogini roster (Agni/Skanda Purana & temple traditions)",
            name_hi=hi,
        )
        for nm, pr, rb, hi in [
            ("Bahurupa", "trishul", [158, 34, 48], "बहुरूपा"),
            ("Varuni", "pot", [46, 98, 138], "वारुणी"),
            ("Kshemankari", "lotus", [176, 52, 48], "क्षेमंकरी"),
            ("Ranavira", "sword", [138, 28, 38], "रणवीरा"),
            ("Vanaramukhi", "mace", [168, 86, 38], "वानरमुखी"),
            ("Vaidyarupa", "pot", [58, 124, 78], "वैद्यरूपा"),
            ("Charchika", "trishul", [98, 34, 46], "चर्चिका"),
            ("Betali", "sword", [76, 32, 54], "बेताली"),
            ("Vrishabhanana", "trishul", [148, 42, 46], "वृषभानना"),
            ("Jwala Kamini", "lantern", [198, 68, 34], "ज्वाला कामिनी"),
            ("Ghatavaraha", "pot", [132, 68, 48], "घटवराह"),
            ("Karakali", "sword", [64, 34, 48], "कराकाली"),
            ("Birupa", "trishul", [112, 38, 52], "विरूपा"),
            ("Kauveri", "pot", [168, 122, 42], "कौवेरी"),
            ("Bhaluka", "mace", [108, 68, 46], "भालुका"),
            ("Biraja", "chakra", [184, 38, 54], "बिरजा"),
            ("Karkari", "pot", [146, 58, 42], "कर्करी"),
            ("Vinayaki", "lotus", [186, 86, 46], "विनायकी"),
            ("Virakumari", "sword", [158, 34, 44], "वीरकुमारी"),
            ("Kamyani", "lotus", [192, 54, 74], "काम्यानी"),
            ("Ghatabari", "pot", [122, 72, 48], "घटबारी"),
            ("Stuti", "veena", [218, 142, 54], "स्तुति"),
            ("Narayani", "chakra", [176, 36, 48], "नारायणी"),
            ("Samudri", "conch", [42, 108, 146], "समुद्री"),
            ("Jwala Mukhi", "lantern", [204, 62, 32], "ज्वालामुखी"),
            ("Agneyi", "lantern", [196, 58, 34], "आग्नेयी"),
            ("Chandrakanti", "lotus", [218, 224, 238], "चंद्रकांति"),
            ("Vayuvega", "sword", [68, 124, 138], "वायुवेगा"),
            ("Murati", "trishul", [142, 42, 48], "मुरती"),
            ("Sarvamangala", "lotus", [188, 38, 54], "सर्वमंगला"),
            ("Suryaputri", "chakra", [218, 122, 38], "सूर्यपुत्री"),
            ("Vayuvina", "veena", [62, 118, 142], "वायुवीणा"),
        ]
    ],

    # ------------------------------------------------------------------
    # 3. Sacred River Goddesses
    # ------------------------------------------------------------------
    *[
        _e(
            nm, "Puranas", "woman_grace", "deity",
            is_female=True, headgear="veil", prop="pot", expression="serene", hair_style="long_flowing", scale=1.02,
            skin=[218, 178, 142], robe=rb, trim=[244, 212, 102],
            attire_desc="flowing river-silk saree carrying a sacred kalasha",
            features=f"personified sacred river goddess {nm}",
            source=src, name_hi=hi,
        )
        for nm, rb, src, hi in [
            ("Sharayu", [58, 128, 154], "Valmiki Ramayana & Padma Purana", "सरयू"),
            ("Tapi", [46, 108, 142], "Mahabharata & Kurma Purana", "तापी"),
            ("Mahi", [62, 132, 148], "Skanda Purana", "माही"),
            ("Brahmaputra", [52, 98, 146], "Kalika Purana", "ब्रह्मपुत्र"),
            ("Alaknanda", [72, 146, 178], "Skanda Purana (Kedara Khanda)", "अलकनंदा"),
            ("Bhagirathi", [68, 142, 174], "Mahabharata & Ramayana", "भागीरथी"),
            ("Kshipra", [58, 122, 158], "Skanda Purana (Avanti Khanda)", "क्षिप्रा"),
            ("Sabarmati", [64, 134, 152], "Padma Purana", "साबरमती"),
        ]
    ],

    # ------------------------------------------------------------------
    # 4. Missing Asuras, Danavas & Ravana's Army
    # ------------------------------------------------------------------
    *[
        _e(
            nm, tr, "asura_giant", "demon_king",
            headgear="horns", prop=pr, facial="fierce", expression="roar", has_cape=True, scale=1.12,
            skin=[106, 68, 76], robe=[52, 26, 36], trim=[218, 156, 54],
            attire_desc="dark obsidian-and-bronze war armor", features=ft, source=src, name_hi=hi,
        )
        for nm, tr, pr, ft, src, hi in [
            ("Jambha", "Asura", "mace", "Danava king defeated by Indra in Puranic battles", "Bhagavata Purana & Harivamsa", "जंभ"),
            ("Arbuda", "Asura", "mace", "Rigvedic serpent-asura struck down by Indra", "Rigveda", "अर्बुद"),
            ("Taraka", "Asura", "sword", "eldest of the three Tripurasura brothers", "Shiva Purana & Matsya Purana", "तारक"),
            ("Mayavi", "Asura", "mace", "son of Maya slain by Vali in the cave duel", "Valmiki Ramayana (Kishkindha Kanda)", "मायावी"),
            ("Dundubhi", "Asura", "mace", "colossal buffalo-formed asura slain by Vali", "Valmiki Ramayana (Kishkindha Kanda)", "दुंदुभि"),
            ("Dantavaktra", "Mahabharata", "mace", "king of Karusha and ally of Shishupala defeated by Krishna", "Bhagavata Purana (Skandha 10)", "दंतवक्त्र"),
            ("Vajramushti", "Ramayana", "mace", "fierce Rakshasa general of Lanka slain by Sugriva", "Valmiki Ramayana (Yuddha Kanda)", "वज्रमुष्टि"),
            ("Akshakumara", "Ramayana", "sword", "young warrior son of Ravana slain by Hanuman in Ashoka Vatika", "Valmiki Ramayana (Sundara Kanda)", "अक्षकुमार"),
            ("Vajradamshtra", "Ramayana", "sword", "tusked Rakshasa commander of Ravana slain by Angada", "Valmiki Ramayana (Yuddha Kanda)", "वज्रदंष्ट्र"),
            ("Yajnakopa", "Ramayana", "mace", "Rakshasa warrior in Ravana's host", "Valmiki Ramayana (Yuddha Kanda)", "यज्ञकोप"),
            ("Suparshva", "Ramayana", "sword", "counselor of Ravana urging restraint in Yuddha Kanda", "Valmiki Ramayana (Yuddha Kanda)", "सुपार्श्व"),
            ("Prahasta", "Ramayana", "mace", "commander-in-chief of Ravana's army slain by Nila", "Valmiki Ramayana (Yuddha Kanda)", "प्रहस्त"),
        ]
    ],

    # ------------------------------------------------------------------
    # 5. Attested Vanara Sena Heroes (Valmiki Ramayana)
    # ------------------------------------------------------------------
    *[
        _e(
            nm, "Ramayana", "royal_monarch", "hero",
            headgear="vanara", prop=pr, expression="determined", scale=sc,
            skin=sk, robe=rb, trim=[244, 198, 74],
            attire_desc="saffron-and-bronze Vanara battle loincloth with golden armlets",
            features=ft,
            source="Valmiki Ramayana (Kishkindha & Yuddha Kandas)",
            name_hi=hi,
        )
        for nm, pr, sc, sk, rb, ft, hi in [
            ("Panasa", "mace", 1.08, [206, 126, 56], [164, 58, 38], "mighty Vanara general commanding legions of Kishkindha", "पनस"),
            ("Satabali", "mace", 1.06, [198, 122, 58], [148, 68, 38], "Vanara commander sent north in the search for Sita", "शतबली"),
            ("Dhumra", "mace", 1.10, [132, 108, 92], [116, 48, 38], "veteran Riksha (bear) commander, brother of Jambavan", "धूम्र"),
            ("Gaja", "mace", 1.10, [186, 118, 56], [154, 62, 42], "elephant-strong Vanara hero of the Rama Setu army", "गज"),
            ("Vinata Vanara", "staff", 1.05, [208, 134, 64], [176, 76, 38], "swift Vanara scout sent east by Sugriva", "विनत"),
            ("Sharabha Vanara", "mace", 1.08, [192, 116, 52], [142, 46, 36], "fierce Vanara general fighting in Lanka", "शरभ"),
            ("Kumuda Vanara", "mace", 1.06, [202, 128, 62], [168, 72, 44], "Vanara chief of the lotus-bannered battalion", "कुमुद"),
            ("Rishabha Vanara", "mace", 1.10, [188, 114, 52], [152, 54, 38], "bull-strong Vanara commander in Yuddha Kanda", "ऋषभ"),
            ("Pramathi Vanara", "mace", 1.06, [196, 124, 58], [146, 62, 36], "Vanara lieutenant leading vanguard troops", "प्रमाथी"),
            ("Vegadarshin", "staff", 1.04, [212, 138, 68], [164, 78, 42], "fleet-footed Vanara messenger and scout", "वेगदर्शी"),
            ("Jyotirmukha", "mace", 1.06, [216, 142, 58], [178, 66, 36], "radiant-faced Vanara warrior in Rama's host", "ज्योतिर्मुख"),
            ("Krathana Vanara", "mace", 1.08, [184, 112, 52], [138, 52, 36], "fearless Vanara soldier of Kishkindha", "क्रथन"),
            ("Harivara", "mace", 1.06, [204, 128, 58], [162, 68, 38], "noble Vanara warrior guarding the camp", "हरिवर"),
            ("Gavya", "mace", 1.08, [194, 118, 54], [156, 58, 38], "Vanara general leading southern brigades", "गव्य"),
            ("Durmukha Vanara", "mace", 1.06, [182, 114, 56], [144, 54, 36], "redoubtable Vanara hero facing Samunnata", "दुर्मुख"),
            ("Mahabala", "mace", 1.12, [196, 118, 52], [158, 48, 38], "great-strength Vanara warrior of Kishkindha", "महाबल"),
            ("Supatali", "staff", 1.04, [208, 136, 66], [166, 74, 42], "Vanara officer assisting bridge logistics", "सुपतालि"),
        ]
    ],

    # ------------------------------------------------------------------
    # 6. Significant Humans
    # ------------------------------------------------------------------
    _e(
        "Kevat", "Ramayana", "everyday_role", "devotee",
        headgear="turban", prop="staff", facial="mustache", expression="smile", scale=1.02,
        skin=[172, 118, 76], robe=[196, 142, 74], trim=[98, 136, 148],
        verified="scripture_verified",
        attire_desc="humble ochre boatman dhoti and cotton turban",
        features="ferryman carrying wooden oar on the banks of Ganga",
        source="Ramcharitmanas (Ayodhya Kanda) & Ramayana tradition",
        bio="Devoted boatman who insisted on washing Rama's feet before ferrying him across the Ganga.",
        deeds=["Washed Rama's feet with humble devotion before crossing the sacred river"],
        name_hi="केवट", pronunciation="KAY-vut",
    ),
    _e("Adhiratha", "Mahabharata", "everyday_role", "devotee", headgear="turban", prop="staff", facial="mustache", expression="wise", scale=1.02, skin=[188, 134, 92], robe=[216, 182, 126], trim=[146, 86, 46], attire_desc="dignified Anga charioteer tunic", features="adoptive father of Karna who raised him with Radha", source="Mahabharata (Adi Parva)", name_hi="अधिरथ"),
    _e("Dasharaja", "Mahabharata", "everyday_role", "king", headgear="turban", prop="staff", facial="beard_white", expression="wise", scale=1.04, skin=[178, 126, 86], robe=[136, 104, 72], trim=[218, 174, 72], attire_desc="chieftain drape of the fisher-folk", features="Nishada/Dasha chieftain and adoptive father of Satyavati", source="Mahabharata (Adi Parva)", name_hi="दाशराज"),
    _e("Bhoja", "Puranas", "royal_monarch", "king", prop="scroll", expression="wise", scale=1.06, skin=[198, 144, 102], robe=[168, 46, 52], trim=[244, 198, 72], attire_desc="Paramara imperial silk of Dhara", features="celebrated scholar-king patron of Sanskrit arts and architecture", source="Classical Sanskrit tradition (Bhoja Prabandha)", bio="11th-century Paramara king famed in folklore and Sanskrit literature for wisdom and patronage.", name_hi="भोज", aliases=["Raja Bhoja"]),

    # ------------------------------------------------------------------
    # 7. Other Mythical Creatures, Divine Hounds & Cosmic Symbols
    # ------------------------------------------------------------------
    _e(
        "Mushika", "Shiva", "beast_animal", "animal",
        species="deer", headgear="none", scale=0.84,
        skin=[138, 128, 126], robe=[124, 114, 112], trim=[218, 168, 62],
        verified="scripture_verified",
        attire_desc="small ornamented mouse vahana with golden bell collar",
        features="humble mouse mount of Ganesha symbolizing conquered desire (originally Krauncha)",
        source="Ganesha Purana & Mudgala Purana",
        bio="Sacred vahana of Ganesha symbolizing mastery over restless desires.",
        name_hi="मूषक", aliases=["Mushaka", "Krauncha"], pronunciation="MOO-shuh-kuh",
    ),
    _e("Shyama Dog", "Vedas", "beast_animal", "animal", species="dog", headgear="none", scale=0.98, skin=[58, 56, 66], robe=[46, 44, 54], trim=[228, 174, 58], attire_desc="sleek dark hound with golden collar", features="four-eyed dark hound of Yama guarding the path to Pitrloka", source="Rigveda 10.14.10–11", bio="One of the two four-eyed Sarameya hounds of Yama.", name_hi="श्याम"),
    _e("Sabala Dog", "Vedas", "beast_animal", "animal", species="dog", headgear="none", scale=0.98, skin=[168, 124, 78], robe=[148, 106, 64], trim=[228, 174, 58], attire_desc="brindled tawny hound with golden collar", features="four-eyed spotted hound of Yama, twin of Shyama", source="Rigveda 10.14.10–11", bio="Twin of Shyama among Yama's four-eyed hounds.", name_hi="शबल"),
    _e("Viswavasu", "Celestial", "royal_monarch", "deity", prop="veena", expression="smile", scale=1.04, skin=[216, 168, 124], robe=[92, 68, 146], trim=[244, 204, 86], attire_desc="celestial indigo Gandharva silk", features="chief Gandharva singer and master of music", source="Rigveda & Mahabharata", name_hi="विश्वावसु"),
    _e("Kinnari", "Celestial", "woman_grace", "deity", is_female=True, prop="veena", expression="smile", hair_style="long_flowing", scale=1.02, skin=[222, 174, 132], robe=[78, 138, 118], trim=[244, 204, 82], attire_desc="emerald celestial musician drape", features="half-human half-bird/horse celestial musician of Kubera's hills", source="Puranic & Buddhist-Hindu classical lore", name_hi="किन्नरी"),
    _e("Vidyadhara", "Celestial", "royal_monarch", "deity", prop="lotus", expression="smile", scale=1.04, skin=[218, 168, 126], robe=[68, 98, 152], trim=[246, 208, 88], attire_desc="sky-blue airy celestial robes", features="sky-dwelling bearer of mystic wisdom and arts", source="Mahabharata & Kathasaritsagara", name_hi="विद्याधर"),
    _e("Vetala", "Puranas", "asura_giant", "demon_king", headgear="horns", prop="none", facial="fierce", expression="determined", scale=1.00, skin=[122, 116, 128], robe=[56, 48, 62], trim=[206, 162, 68], attire_desc="dusky spectral wrap", features="enigmatic spirit of the Vetala Panchavimshati famed for philosophical riddles", source="Vetala Panchavimshati (Kathasaritsagara)", name_hi="वेताल"),
    _e("Chakora", "Beast", "beast_bird", "bird", species="dove", headgear="none", scale=0.96, skin=[228, 224, 238], robe=[178, 162, 198], trim=[242, 198, 88], attire_desc="moonlight-silver plumage", features="mythical partridge said to subsist on moonlight", source="Classical Sanskrit poetry & Puranas", name_hi="चकोर"),
    _e("Chataka", "Beast", "beast_bird", "bird", species="eagle", headgear="none", scale=0.94, skin=[72, 86, 112], robe=[58, 98, 134], trim=[238, 212, 136], attire_desc="monsoon-blue and silver feathers", features="mythical bird said to drink only raindrops from the Svati constellation", source="Classical Sanskrit poetry & Puranas", name_hi="चातक"),
]

NEW_RELATIONS: list[tuple[str, str, str, str]] = [
    ("Mushika", "mount_of", "Gajanana", "Ganesha Purana"),
    ("Shyama Dog", "ally_of", "Yama", "Rigveda 10.14"),
    ("Sabala Dog", "ally_of", "Yama", "Rigveda 10.14"),
    ("Shyama Dog", "sibling_of", "Sabala Dog", "Rigveda 10.14"),
    ("Meenakshi", "avatar_of", "Parvati", "Tiruvilayadal Puranam"),
    ("Vishalakshi", "avatar_of", "Parvati", "Skanda Purana (Kashi Khanda)"),
    ("Annapurna", "avatar_of", "Parvati", "Skanda Purana (Kashi Khanda)"),
    ("Niladevi", "spouse_of", "Vishnu", "Sri Vaishnava Agamas"),
    ("Venkateswara", "avatar_of", "Vishnu", "Varaha Purana"),
    ("Balabhadra", "sibling_of", "Jagannatha", "Skanda Purana"),
    ("Balabhadra", "sibling_of", "Subhadra", "Skanda Purana"),
    ("Khandoba", "avatar_of", "Shiva", "Malhari Mahatmya"),
    ("Alaknanda", "ally_of", "Ganga", "Skanda Purana"),
    ("Bhagirathi", "ally_of", "Ganga", "Mahabharata"),
    ("Sharayu", "ally_of", "Rama", "Valmiki Ramayana"),
    ("Dundubhi", "sibling_of", "Mayavi", "Valmiki Ramayana"),
    ("Ravana", "parent_of", "Akshakumara", "Valmiki Ramayana"),
    ("Ravana", "ally_of", "Prahasta", "Valmiki Ramayana"),
    ("Ravana", "ally_of", "Vajramushti", "Valmiki Ramayana"),
    ("Ravana", "ally_of", "Vajradamshtra", "Valmiki Ramayana"),
    ("Ravana", "ally_of", "Suparshva", "Valmiki Ramayana"),
    ("Kevat", "ally_of", "Rama", "Ramcharitmanas"),
    ("Adhiratha", "parent_of", "Karna", "Mahabharata"),
    ("Dasharaja", "parent_of", "Satyavati", "Mahabharata"),
    *[
        (v, "ally_of", "Sugriva", "Valmiki Ramayana (Kishkindha & Yuddha Kandas)")
        for v in (
            "Panasa", "Satabali", "Dhumra", "Gaja", "Vinata Vanara", "Sharabha Vanara",
            "Kumuda Vanara", "Rishabha Vanara", "Pramathi Vanara", "Vegadarshin",
            "Jyotirmukha", "Krathana Vanara", "Harivara", "Gavya", "Durmukha Vanara",
            "Mahabala", "Supatali",
        )
    ],
]


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    chars = data["characters"]
    rels = data["relations"]

    existing = {c["name"].lower() for c in chars}
    existing_aliases = {a.lower() for c in chars for a in c.get("aliases", [])}
    added_chars = 0
    for item in NEW_ENTRIES:
        nl = item["name"].lower()
        if nl in existing or nl in existing_aliases:
            continue
        chars.append(item)
        existing.add(nl)
        added_chars += 1

    seen_edges = {(e["from"].lower(), e["relation"], e["to"].lower()) for e in rels}
    added_edges = 0
    for a, r, b, src in NEW_RELATIONS:
        key = (a.lower(), r, b.lower())
        if key not in seen_edges:
            seen_edges.add(key)
            rels.append({"from": a, "relation": r, "to": b, "source": src})
            added_edges += 1

    data["count"] = len(chars)
    data["relation_count"] = len(rels)
    data["localized_count"] = sum(1 for c in chars if c.get("name_hi"))
    data["scripture_verified_count"] = sum(
        1 for c in chars if c.get("verified_iconography") == "scripture_verified"
    )
    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Added chars={added_chars} (total={len(chars)}, verified={data['scripture_verified_count']}, "
        f"localized={data['localized_count']}) | added_edges={added_edges} (total_edges={len(rels)})"
    )


if __name__ == "__main__":
    main()
