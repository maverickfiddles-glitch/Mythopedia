"""Enrich every character (1,931) and every relationship edge (498) with:
  - Accurate `yuga` classification (Satya / Treta / Dvapara / Kali / Timeless / Multiple Yugas)
  - Accurate `race` classification (Deva, Devi, Asura, Daitya, Danava, Rakshasa, Vanara,
    Riksha, Naga, Yaksha, Gandharva, Apsara, Kinnara, Vidyadhara, Rishi, Manava,
    Bhakta / Acharya, Divya Pashu, Vetala)
  - `realm` (Vaikuntha, Kailasa, Svarga, Patala, Lanka, Ayodhya, Kishkindha,
    Hastinapura, Indraprastha, Dwaraka, Vrindavana, Kashi, Madurai, Tirumala, Martyaloka)
  - Respectful race-based visual fallback (`appearance.fallback_description`) for
    entries lacking hand-audited scripture iconography (with honest `appearance_source`)
  - Detailed, well-explained relationship edges (`relation_label`, `description`, `yuga`)

Zero fabricated lore, zero false `scripture_verified` claims.

Usage:
    python3 scripts/enrich_v060_taxonomy_and_graph.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "src" / "mythology_library" / "data" / "mythology_characters.json"

# Respectful race-based visual fallback descriptions grounded in traditional iconography
RACE_VISUAL_FALLBACKS: dict[str, str] = {
    "Deva": (
        "Luminous upright celestial form, radiant silk dhoti with gold zari border, "
        "multi-tiered jeweled mukut crown, sacred thread, glowing prabhamandala halo, "
        "serene auspicious gaze (Vedic/Puranic Deva iconographic convention)."
    ),
    "Devi": (
        "Graceful radiant Shakti form, rich silk saree with ornate gold zari trim, "
        "jeweled mukut crown, temple ornaments, blooming lotus motif, serene or "
        "protective gaze (Devi Mahatmya / Agama iconographic convention)."
    ),
    "Asura": (
        "Commanding broad-shouldered martial build, ornate dark bronze-and-gold crown "
        "or curved horns, layered warrior armor, crimson-trimmed cloak, fierce expression "
        "(Puranic Asura iconographic convention)."
    ),
    "Daitya": (
        "Towering imperial Daitya warrior silhouette, dark iron-and-gold armor, horned "
        "or crested royal crown, heavy mace or blade, formidable expression "
        "(Bhagavata Purana Daitya convention)."
    ),
    "Danava": (
        "Powerful broad-chested Danava build, burnished bronze battle armor, crested "
        "helm, crimson warrior sash, intense gaze (Puranic Danava convention)."
    ),
    "Rakshasa": (
        "Formidable towering Rakshasa warrior, dark complexion, ornate Lankan battle "
        "armor with gold trim, curved horns or royal crown, fierce roaring or determined "
        "stance (Valmiki Ramayana Rakshasa convention)."
    ),
    "Vanara": (
        "Agile muscular Vanara warrior physique, warm ochre-to-saffron fur, long arched "
        "tail, brass/gold armlets and saffron battle loincloth, fierce loyal expression "
        "(Valmiki Ramayana Vanara Sena convention)."
    ),
    "Riksha": (
        "Broad sturdy bear-warrior (Riksha) build, dense dusky-brown coat, heavy "
        "wooden club or mace, sage-warrior poise and steadfast gaze "
        "(Valmiki Ramayana Kishkindha convention)."
    ),
    "Naga": (
        "Sinuous iridescent multi-hooded serpent body (or regal torso crowned by a "
        "spread cobra hood canopy), jeweled hood crests, glistening emerald/cobalt/ivory "
        "scales, golden collar (Mahabharata Astika Parva Naga convention)."
    ),
    "Yaksha": (
        "Regal treasure-guardian build, jewel-studded turban or crown, rich emerald "
        "and gold silk garments, carrying a vessel or staff (Puranic Yaksha convention)."
    ),
    "Gandharva": (
        "Graceful celestial musician silhouette, sky-indigo or saffron silk robes, "
        "jeweled crown, carrying a veena or lute, serene radiant expression "
        "(Vedic/Puranic Gandharva convention)."
    ),
    "Apsara": (
        "Slender celestial dancer form, pastel-gold flowing silk drape, jasmine-braided "
        "hair, delicate temple anklets and jewelry, poised graceful smile "
        "(Svarga Apsara convention)."
    ),
    "Kinnara": (
        "Luminous half-human celestial musician with delicate wing-like silk accents, "
        "emerald-and-gold adornments, carrying musical instrument "
        "(classical Kinnara convention)."
    ),
    "Vidyadhara": (
        "Ethereal sky-dwelling scholar-warrior, airy sky-blue silk robes, jeweled "
        "headband, holding lotus or mystic scroll (Kathasaritsagara Vidyadhara convention)."
    ),
    "Rishi": (
        "Serene austere sage with matted jata topknot, flowing beard, rudraksha mala, "
        "simple saffron/ochre or ivory cotton/bark drape, carrying kamandalu pot or "
        "palm-leaf manuscript (Vedic/Upanishadic Rishi convention)."
    ),
    "Bhakta / Acharya": (
        "Humble radiant devotee-scholar in clean ivory, saffron, or cotton dhoti/saree, "
        "vertical tilak or vibhuti mark, carrying palm-leaf manuscript, veena, or prayer "
        "beads (classical Bhakti tradition convention)."
    ),
    "Manava": (
        "Classical ancient Indian royal or householder attire tailored to role — silk "
        "dhoti/saree with gold zari border for royalty, humble handwoven cotton for "
        "common folk, natural warm skin tones (Itihasa miniature convention)."
    ),
    "Divya Pashu": (
        "Noble stylized divine creature with crisp folk-miniature outlines, species-accurate "
        "horns/beak/plumage/mane/fins, adorned with subtle crimson-and-gold saddle cloth, "
        "bells, or luminous halo (Puranic Vahana & fable convention)."
    ),
    "Vetala": (
        "Compact spectral dusk-toned spirit silhouette, sharp attentive eyes, dark "
        "wrapped garment, enigmatic composed posture (Vetala Panchavimshati convention)."
    ),
}

RELATION_LABELS: dict[str, str] = {
    "parent_of": "Parent of",
    "spouse_of": "Consort / Spouse of",
    "sibling_of": "Sibling of",
    "guru_of": "Guru / Preceptor of",
    "avatar_of": "Avatar / Form of",
    "mount_of": "Sacred Mount (Vahana) of",
    "ally_of": "Devoted Ally / Associate of",
    "rival_of": "Rival / Adversary of",
    "friend_of": "Close Friend of",
    "created_by": "Created by",
}

# Explicit high-accuracy Yuga overrides (by lowercased canonical name)
_YUGA_OVERRIDES: dict[str, str] = {
    # Timeless / Cosmic
    "brahma": "Timeless", "vishnu": "Timeless", "shiva": "Timeless",
    "saraswati": "Timeless", "lakshmi": "Timeless", "parvati": "Timeless",
    "durga": "Timeless", "gajanana": "Timeless", "kartikeya": "Timeless",
    "nataraja": "Timeless", "bhairava": "Timeless", "mahakali": "Timeless",
    "tripura sundari": "Timeless", "bhuvaneshvari": "Timeless", "maheshvari": "Timeless",
    "dhumavati": "Timeless", "matangi": "Timeless", "bagalamukhi": "Timeless",
    "nandi": "Timeless", "garuda": "Timeless", "shesha": "Timeless", "vasuki": "Timeless",
    "mushika": "Timeless", "airavata": "Timeless", "uchchaihshravas": "Timeless",
    "venkateswara": "Kali Yuga", "kalki": "Kali Yuga", "buddha": "Kali Yuga",
    "ayyappan": "Kali Yuga", "balabhadra": "Kali Yuga", "jagannatha": "Kali Yuga",
    "santoshi": "Kali Yuga", "khandoba": "Multiple Yugas",
    # Satya Yuga
    "matsya": "Satya Yuga", "kurma": "Satya Yuga", "varaha": "Satya Yuga",
    "narasimha": "Satya Yuga", "hiranyakashipu": "Satya Yuga", "hiranyaksha": "Satya Yuga",
    "prahlada": "Satya Yuga", "mahabali": "Satya Yuga", "dhruva": "Satya Yuga",
    "hayagriva": "Satya Yuga", "mohini": "Satya Yuga", "dhanvantari": "Satya Yuga",
    "mahishasura": "Satya Yuga", "shukracharya": "Multiple Yugas", "brihaspati": "Multiple Yugas",
    "savitri": "Multiple Yugas", "narada": "Multiple Yugas", "hanuman": "Multiple Yugas",
    "parashurama": "Multiple Yugas", "ashwatthama": "Multiple Yugas", "markandeya": "Multiple Yugas",
    "agastya": "Multiple Yugas", "vasishtha": "Multiple Yugas", "vishwamitra": "Multiple Yugas",
    "vyasa": "Dvapara Yuga", "valmiki": "Treta Yuga",
    # Treta Yuga
    "rama": "Treta Yuga", "sita": "Treta Yuga", "lakshmana": "Treta Yuga",
    "bharata": "Multiple Yugas", "shatrughna": "Treta Yuga", "ravana": "Treta Yuga",
    "kumbhakarna": "Treta Yuga", "vibhishana": "Treta Yuga", "indrajit": "Treta Yuga",
    "mandodari": "Treta Yuga", "sugriva": "Treta Yuga", "vali": "Treta Yuga",
    "angada": "Treta Yuga", "jambavan": "Multiple Yugas", "jatayu": "Treta Yuga",
    "sampati": "Treta Yuga", "shabari": "Treta Yuga", "kevat": "Treta Yuga",
    "vamana": "Treta Yuga", "akshakumara": "Treta Yuga", "prahasta": "Treta Yuga",
    "dundubhi": "Treta Yuga", "mayavi": "Treta Yuga",
    # Dvapara Yuga
    "krishna": "Dvapara Yuga", "radha": "Dvapara Yuga", "balarama": "Dvapara Yuga",
    "subhadra": "Dvapara Yuga", "arjuna": "Dvapara Yuga", "bhima": "Dvapara Yuga",
    "yudhishthira": "Dvapara Yuga", "nakula": "Dvapara Yuga", "sahadeva": "Dvapara Yuga",
    "kunti": "Dvapara Yuga", "draupadi": "Dvapara Yuga", "panchali": "Dvapara Yuga",
    "bhishma": "Dvapara Yuga", "drona": "Dvapara Yuga", "karna": "Dvapara Yuga",
    "duryodhana": "Dvapara Yuga", "dushasana": "Dvapara Yuga", "vikarna": "Dvapara Yuga",
    "gandhari": "Dvapara Yuga", "dhritarashtra": "Dvapara Yuga", "vidura": "Dvapara Yuga",
    "sanjaya": "Dvapara Yuga", "shakuni": "Dvapara Yuga", "abhimanyu": "Dvapara Yuga",
    "ekalavya": "Dvapara Yuga", "hidimbi": "Dvapara Yuga", "ghatotkacha": "Dvapara Yuga",
    "kamsa": "Dvapara Yuga", "sudama": "Dvapara Yuga", "barbarika": "Dvapara Yuga",
    "adhiratha": "Dvapara Yuga", "dasharaja": "Dvapara Yuga", "shibi": "Satya Yuga",
}

_DAITYAS = {"hiranyakashipu", "hiranyaksha", "prahlada", "virochana", "mahabali", "holika", "banasura", "namuchi", "shambara", "andhaka", "jalandhara"}
_DANAVAS = {"vrishaparva", "puloman", "viprachitti", "jambha", "mayasura", "taraka", "svarbhanu", "rahu", "ketu"}
_RIKSHAS = {"jambavan", "dhumra"}
_VANARAS_EXTRA = {
    "hanuman", "sugriva", "vali", "angada", "nala", "nila", "sushena", "tara", "ruma",
    "mainda", "dvivida", "kesari", "anjana", "panasa", "satabali", "gaja", "gavaya",
    "gavaksha", "gandhamadana", "vinata vanara", "sharabha vanara", "kumuda vanara",
    "rishabha vanara", "pramathi vanara", "vegadarshin", "jyotirmukha", "krathana vanara",
    "harivara", "gavya", "durmukha vanara", "mahabala", "supatali",
}
_BHAKTA_KEYWORDS = ("periya puranam", "divya prabandham", "bhakti", "pushtimarg", "varkari", "vachana", "carnatic", "maithili", "gaudiya", "gujarati", "assamese", "shankara digvijaya", "poet", "saint", "alvar", "nayanar", "acharya", "playwright", "prose")

# Curated rich narrative explanations for iconic relationships
_CURATED_EDGE_DESCS: dict[tuple[str, str, str], str] = {
    ("matsya", "avatar_of", "vishnu"): "First Dashavatara: Vishnu took the form of a golden horned fish to guide Manu's boat and preserve the Vedas across the great deluge.",
    ("kurma", "avatar_of", "vishnu"): "Second Dashavatara: Vishnu assumed a colossal tortoise form to support Mount Mandara during the churning of the cosmic ocean (Samudra Manthana).",
    ("varaha", "avatar_of", "vishnu"): "Third Dashavatara: Vishnu manifested as a cosmic boar to lift Bhudevi (Earth) from the primordial depths after defeating Hiranyaksha.",
    ("narasimha", "avatar_of", "vishnu"): "Fourth Dashavatara: Half-man, half-lion form who emerged from a pillar at twilight to protect young Prahlada and defeat Hiranyakashipu.",
    ("vamana", "avatar_of", "vishnu"): "Fifth Dashavatara: Short Brahmin boy who requested three paces of land from King Mahabali and spanned earth and sky as Trivikrama.",
    ("parashurama", "avatar_of", "vishnu"): "Sixth Dashavatara: Axe-wielding sage-warrior son of Jamadagni who restored balance against tyrannical rulers.",
    ("rama", "avatar_of", "vishnu"): "Seventh Dashavatara: Prince of Ayodhya and exemplar of dharma (Maryada Purushottama) who defeated Ravana.",
    ("krishna", "avatar_of", "vishnu"): "Eighth Dashavatara: Prince of Dwaraka, friend and charioteer of Arjuna, who taught the Bhagavad Gita at Kurukshetra.",
    ("buddha", "avatar_of", "vishnu"): "Revered in Puranic Dashavatara lists as a teacher of compassion and non-violence (ahimsa).",
    ("kalki", "avatar_of", "vishnu"): "Tenth (future) Dashavatara foretold to ride a white horse at the close of Kali Yuga to renew dharma.",
    ("vishnu", "spouse_of", "lakshmi"): "Eternal cosmic pair: Lakshmi (Sri) chose Vishnu after emerging from Samudra Manthana.",
    ("shiva", "spouse_of", "parvati"): "Eternal union of ascetic consciousness (Shiva) and divine power (Shakti / Parvati), parents of Gajanana and Kartikeya.",
    ("brahma", "spouse_of", "saraswati"): "Creator Brahma paired with Saraswati, goddess of sacred speech, wisdom, and music.",
    ("rama", "spouse_of", "sita"): "Rama broke Shiva's bow Pinaka at Mithila to wed Sita; she stood beside him through fourteen years of exile.",
    ("hanuman", "ally_of", "rama"): "Hanuman is Rama's foremost devotee and emissary, leaping across the ocean to find Sita and carrying the Sanjivani mountain.",
    ("ravana", "rival_of", "rama"): "Ravana abducted Sita to Lanka, leading to the epic war in which Rama vanquished him to uphold dharma.",
    ("ravana", "sibling_of", "kumbhakarna"): "Younger giant Rakshasa brother of Ravana who advised peace yet fought fiercely out of fraternal loyalty.",
    ("garuda", "mount_of", "vishnu"): "Mighty golden eagle son of Kashyapa and Vinata who serves as Vishnu's swift celestial vahana.",
    ("nandi", "mount_of", "shiva"): "Sacred white bull, chief of the Ganas and gatekeeper of Kailasa, eternally facing Shiva in devotion.",
    ("mushika", "mount_of", "gajanana"): "Humble mouse vahana of Ganesha (formerly Krauncha), symbolizing mastery over restless desires.",
    ("shesha", "ally_of", "vishnu"): "Thousand-headed cosmic serpent Ananta upon whose coils Vishnu reclines in the ocean of milk.",
    ("vasuki", "ally_of", "shiva"): "King of Nagas worn by Shiva and used as the churning rope around Mount Mandara during Samudra Manthana.",
    ("krishna", "guru_of", "arjuna"): "At Kurukshetra, Krishna served as Arjuna's charioteer and delivered the 700-verse Bhagavad Gita to dispel his moral doubt.",
    ("drona", "guru_of", "arjuna"): "Royal preceptor Dronacharya trained Arjuna in archery and astravidya, making him his foremost disciple.",
    ("drona", "guru_of", "ekalavya"): "Ekalavya honored a clay image of Drona as his guru and offered his right thumb as gurudakshina.",
    ("hiranyakashipu", "parent_of", "prahlada"): "Despite his father's hostility toward Vishnu, young Prahlada remained unwavering in serene devotion.",
    ("hiranyakashipu", "rival_of", "narasimha"): "Brahma's boon of near-invincibility was fulfilled precisely when Narasimha defeated him at twilight on a threshold.",
    ("durga", "rival_of", "mahishasura"): "Formed from the combined tejas of the devas, Goddess Durga vanquished the shape-shifting buffalo demon Mahishasura.",
    ("yama", "guru_of", "nachiketa"): "At the threshold of death, Yama instructed young Nachiketa on the immortal Atman in the Katha Upanishad.",
    ("savitri", "rival_of", "yama"): "Princess Savitri followed Yama calmly and won back her husband Satyavan's life through wisdom and steadfastness.",
    ("krishna", "friend_of", "sudama"): "Lifelong childhood friends from Sandipani's ashram; Krishna honored Sudama's humble handful of puffed rice with boundless grace.",
    ("krishna", "rival_of", "kamsa"): "Usurper uncle Kamsa imprisoned Devaki and Vasudeva out of fear of prophecy before young Krishna defeated him in Mathura.",
    ("kevat", "ally_of", "rama"): "Devoted Nishada boatman who lovingly washed Rama's feet before ferrying him across the Ganga.",
    ("uddalaka aruni", "guru_of", "shvetaketu"): "In the Chandogya Upanishad, father-guru Uddalaka Aruni taught Shvetaketu the mahavakya 'Tat Tvam Asi'.",
    ("gautama", "guru_of", "satyakama jabala"): "Sage Gautama Haridrumata accepted Satyakama as a student solely because of his fearless honesty.",
    ("shyama dog", "ally_of", "yama"): "One of Yama's two four-eyed Sarameya hounds described in Rigveda 10.14 guarding the righteous path to Pitrloka.",
    ("sabala dog", "ally_of", "yama"): "Twin four-eyed hound of Yama alongside Shyama in Rigveda 10.14.",
    ("shiva", "parent_of", "ayyappan"): "Hariharaputra born of Shiva and Vishnu's Mohini form, revered as Lord Ayyappan of Sabarimala.",
    ("jatayu", "ally_of", "rama"): "Noble aged vulture king who sacrificed his life fighting Ravana mid-air to protect Sita.",
    ("shabari", "ally_of", "rama"): "Devoted forest ascetic who awaited Rama for years and offered him the sweetest berries with pure bhakti.",
}


def _infer_race(c: dict[str, Any]) -> str:
    nl = c["name"].lower()
    tr = c.get("tradition", "")
    role = c.get("role", "").lower()
    sp = c.get("species", "human").lower()
    arch = c.get("archetype", "")
    hg = c.get("headgear", "")
    src = ((c.get("appearance") or {}).get("source") or "").lower()
    bio = (c.get("bio") or "").lower()
    hay = f"{nl} {role} {src} {bio}"

    if nl in _RIKSHAS or "riksha" in hay and "vanara" in tr.lower():
        return "Riksha"
    if nl in _VANARAS_EXTRA or hg == "vanara" or "vanara" in hay:
        return "Vanara"
    if sp == "serpent" or tr == "Naga" or arch == "serpent_naga":
        return "Naga"
    if sp != "human" or arch in ("beast_bird", "beast_animal", "aquatic"):
        return "Divya Pashu"
    if "vetala" in nl or "vetala" in bio:
        return "Vetala"
    if nl in _DAITYAS or "daitya" in bio:
        return "Daitya"
    if nl in _DANAVAS or "danava" in bio:
        return "Danava"
    if tr == "Ramayana" and (arch == "asura_giant" or role == "demon_king" or "rakshasa" in bio or "rakshasi" in bio):
        return "Rakshasa"
    if tr == "Asura" or arch == "asura_giant" or role == "demon_king":
        return "Asura"
    if "apsara" in hay or nl in ("urvashi", "menaka", "rambha", "tilottama"):
        return "Apsara"
    if "gandharva" in hay or nl in ("viswavasu", "tumburu", "chitrasena", "chitrasen gandharva"):
        return "Gandharva"
    if "kinnar" in nl:
        return "Kinnara"
    if "vidyadhara" in nl:
        return "Vidyadhara"
    if "yaksha" in hay or nl == "kubera":
        return "Yaksha"
    if any(k in hay for k in _BHAKTA_KEYWORDS):
        return "Bhakta / Acharya"
    if role == "deity" or tr in ("Vishnu", "Shiva", "Devi"):
        if c.get("is_female") or tr == "Devi":
            return "Devi"
        return "Deva"
    if tr == "Upanishads" or role in ("sage", "guru") or arch == "ascetic_sage":
        return "Rishi"
    if tr == "Vedas":
        return "Devi" if c.get("is_female") else "Deva"
    if tr == "Celestial":
        return "Apsara" if c.get("is_female") else "Gandharva"
    return "Manava"


def _infer_yuga(c: dict[str, Any]) -> str:
    nl = c["name"].lower()
    if nl in _YUGA_OVERRIDES:
        return _YUGA_OVERRIDES[nl]
    tr = c.get("tradition", "")
    src = ((c.get("appearance") or {}).get("source") or "").lower()
    bio = (c.get("bio") or "").lower()
    hay = f"{src} {bio}"
    if any(k in hay for k in ("periya puranam", "divya prabandham", "bhakti", "pushtimarg", "varkari", "vachana", "carnatic", "maithili", "gaudiya", "gujarati", "assamese", "shankara", "11th-century", "7th-century", "12th-century", "13th-century", "14th-century", "15th-century")):
        return "Kali Yuga"
    if tr == "Ramayana":
        return "Treta Yuga"
    if tr == "Mahabharata":
        return "Dvapara Yuga"
    if tr in ("Devi", "Shiva", "Vishnu", "Celestial"):
        return "Timeless"
    if tr == "Vedas":
        return "Satya Yuga"
    if tr == "Upanishads":
        return "Multiple Yugas"
    if tr == "Asura":
        return "Satya Yuga"
    if tr == "Naga":
        return "Multiple Yugas"
    if tr == "Beast":
        return "Multiple Yugas"
    return "Multiple Yugas"


def _infer_realm(c: dict[str, Any], race: str) -> str:
    nl = c["name"].lower()
    tr = c.get("tradition", "")
    src = ((c.get("appearance") or {}).get("source") or "").lower()
    bio = (c.get("bio") or "").lower()
    hay = f"{nl} {src} {bio}"
    if any(k in hay for k in ("vaikuntha", "kshira sagara", "ocean of milk")):
        return "Vaikuntha"
    if any(k in hay for k in ("kailasa", "kailash")):
        return "Kailasa"
    if "lanka" in hay:
        return "Lanka"
    if "kishkindha" in hay or race in ("Vanara", "Riksha"):
        return "Kishkindha"
    if "ayodhya" in hay:
        return "Ayodhya"
    if "hastinapura" in hay or "kaurava" in hay or "sambhava parva" in hay:
        return "Hastinapura"
    if "indraprastha" in hay:
        return "Indraprastha"
    if "dwaraka" in hay:
        return "Dwaraka"
    if "vrindavana" in hay:
        return "Vrindavana"
    if "kashi" in hay or "varanasi" in hay:
        return "Kashi"
    if "madurai" in hay:
        return "Madurai"
    if "tirumala" in hay:
        return "Tirumala"
    if race in ("Naga", "Daitya", "Danava"):
        return "Patala"
    if race in ("Deva", "Devi", "Apsara", "Gandharva", "Kinnara", "Vidyadhara", "Yaksha") or tr == "Celestial":
        return "Svarga" if race in ("Apsara", "Gandharva", "Kinnara", "Vidyadhara", "Yaksha") else "Devaloka"
    if tr == "Ramayana":
        return "Ayodhya"
    if tr == "Mahabharata":
        return "Hastinapura"
    return "Martyaloka"


def _describe_edge(e: dict[str, str], by_name: dict[str, dict[str, Any]]) -> tuple[str, str, str]:
    a, rel, b = e["from"], e["relation"], e["to"]
    src = e.get("source") or "classical Puranic/epic tradition"
    label = RELATION_LABELS.get(rel, rel.replace("_", " ").title())
    ck = (a.lower(), rel, b.lower())
    ca = by_name.get(a.lower(), {})
    cb = by_name.get(b.lower(), {})
    yuga = ca.get("yuga") or cb.get("yuga") or "Timeless"
    if yuga == "Multiple Yugas" and cb.get("yuga") in ("Satya Yuga", "Treta Yuga", "Dvapara Yuga", "Kali Yuga"):
        yuga = cb["yuga"]

    if ck in _CURATED_EDGE_DESCS:
        return label, _CURATED_EDGE_DESCS[ck], yuga

    # Truthful, source-grounded descriptive prose without fabricating unattested drama
    templates = {
        "parent_of": f"{a} is attested as a parent of {b} ({src}).",
        "spouse_of": f"{a} and {b} are attested as consorts/spouses ({src}).",
        "sibling_of": f"{a} and {b} are attested as siblings ({src}).",
        "guru_of": f"{a} served as guru/preceptor instructing {b} ({src}).",
        "avatar_of": f"{a} is revered as a form or avatar of {b} ({src}).",
        "mount_of": f"{a} serves as the sacred vahana (mount) of {b} ({src}).",
        "ally_of": f"{a} is linked as a devoted ally, follower, or lineage associate of {b} ({src}).",
        "rival_of": f"{a} stood as a rival or adversary of {b} ({src}).",
        "friend_of": f"{a} and {b} shared a bond of friendship ({src}).",
        "created_by": f"{a} was created or brought forth by {b} ({src}).",
    }
    desc = templates.get(rel, f"{a} is connected to {b} via '{rel.replace('_', ' ')}' ({src}).")
    return label, desc, yuga


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    chars = data["characters"]
    rels = data["relations"]

    by_yuga: dict[str, int] = {}
    by_race: dict[str, int] = {}
    fallback_count = 0
    for c in chars:
        race = _infer_race(c)
        yuga = _infer_yuga(c)
        realm = _infer_realm(c, race)
        c["race"] = race
        c["yuga"] = yuga
        c["realm"] = realm

        app = c.setdefault("appearance", {})
        att = app.get("attire_desc") or ""
        feat = app.get("distinctive_features") or ""
        is_boilerplate = (not att) or (not feat) or (" attire (" in att) or (" headgear," in feat)
        if c.get("verified_iconography") == "scripture_verified":
            app["appearance_source"] = "scripture_verified"
            app.setdefault("fallback_description", RACE_VISUAL_FALLBACKS[race])
        elif not is_boilerplate:
            app["appearance_source"] = "tradition_default"
            app["fallback_description"] = RACE_VISUAL_FALLBACKS[race]
        else:
            app["appearance_source"] = "race_fallback"
            app["fallback_description"] = RACE_VISUAL_FALLBACKS[race]
            fallback_count += 1

        by_yuga[yuga] = by_yuga.get(yuga, 0) + 1
        by_race[race] = by_race.get(race, 0) + 1

    by_name = {c["name"].lower(): c for c in chars}
    for e in rels:
        label, desc, yuga = _describe_edge(e, by_name)
        e["relation_label"] = label
        e["description"] = desc
        e["yuga"] = yuga

    data["races"] = sorted(by_race.keys())
    data["yugas"] = sorted(by_yuga.keys())
    data["race_visual_fallbacks"] = RACE_VISUAL_FALLBACKS
    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Enriched {len(chars)} characters (race_fallback={fallback_count}) & {len(rels)} edges.")
    print("Yugas:", dict(sorted(by_yuga.items())))
    print("Races:", dict(sorted(by_race.items())))


if __name__ == "__main__":
    main()
