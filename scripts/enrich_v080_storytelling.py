"""Enrich Mythopedia v0.8.0 with structured storytelling metadata for reels & research:
  - `weapons`: canonical divine weapons/implements
  - `boons`: attested boons granted or bestowed
  - `curses`: attested curses received or given
  - `festivals`: major associated Indian festivals
  - `symbolism`: concise traditional iconographic meaning
  - `reference_url`: verified public Wikipedia/reference link (never fabricated)

Usage:
    python3 scripts/enrich_v080_storytelling.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "src" / "mythology_library" / "data" / "mythology_characters.json"

STORY_DATA: dict[str, dict[str, Any]] = {
    "vishnu": {
        "weapons": ["Sudarshana Chakra", "Kaumodaki (mace)", "Panchajanya (conch)", "Sharnga (bow)", "Nandaka (sword)"],
        "festivals": ["Vaikuntha Ekadashi", "Anant Chaturdashi"],
        "symbolism": "Cosmic preservation, balance, and compassionate order (dharma).",
        "reference_url": "https://en.wikipedia.org/wiki/Vishnu",
    },
    "shiva": {
        "weapons": ["Trishula", "Pinaka (bow)", "Pashupatastra", "Damaru (drum)"],
        "boons": ["Grants Pashupatastra to Arjuna", "Grants immortality boon to Markandeya"],
        "festivals": ["Maha Shivaratri", "Shravana Somavara"],
        "symbolism": "Dissolution of illusion, stillness in meditation, and renewal.",
        "reference_url": "https://en.wikipedia.org/wiki/Shiva",
    },
    "brahma": {
        "weapons": ["Brahmastra", "Brahmashirsha"],
        "boons": ["Granted near-invincibility to Hiranyakashipu", "Granted boons to Ravana and Mahishasura"],
        "symbolism": "Creative intelligence and the fourfold Vedic knowledge.",
        "reference_url": "https://en.wikipedia.org/wiki/Brahma",
    },
    "durga": {
        "weapons": ["Trishula", "Sudarshana Chakra", "Khadga (sword)", "Shankha", "Gada", "Bow & Arrows"],
        "festivals": ["Navaratri", "Durga Puja", "Vijayadashami"],
        "symbolism": "Unconquerable protective Shakti triumphing over chaos and ego.",
        "reference_url": "https://en.wikipedia.org/wiki/Durga",
    },
    "lakshmi": {
        "festivals": ["Diwali (Lakshmi Puja)", "Varalakshmi Vratam", "Sharad Purnima"],
        "symbolism": "Auspicious abundance, purity (lotus), and spiritual grace.",
        "reference_url": "https://en.wikipedia.org/wiki/Lakshmi",
    },
    "saraswati": {
        "festivals": ["Vasant Panchami", "Ayudha Puja (Saraswati Puja)"],
        "symbolism": "Pure wisdom, clarity of speech, learning, and sacred music.",
        "reference_url": "https://en.wikipedia.org/wiki/Saraswati",
    },
    "parvati": {
        "festivals": ["Teej", "Gauri Habba", "Navaratri"],
        "symbolism": "Steadfast devotion, harmony, and nurturing power.",
        "reference_url": "https://en.wikipedia.org/wiki/Parvati",
    },
    "gajanana": {
        "weapons": ["Pasha (noose)", "Ankusha (goad)", "Broken tusk"],
        "boons": ["Declared Prathama Pujya (worshipped first before all rites)"],
        "festivals": ["Ganesh Chaturthi", "Sankashti Chaturthi"],
        "symbolism": "Removal of obstacles, wisdom, humility (mouse vahana), and fresh beginnings.",
        "reference_url": "https://en.wikipedia.org/wiki/Ganesha",
    },
    "kartikeya": {
        "weapons": ["Vel (divine spear)"],
        "festivals": ["Thaipusam", "Skanda Sashti"],
        "symbolism": "Youthful courage, discernment, and mastery over negative impulses.",
        "reference_url": "https://en.wikipedia.org/wiki/Kartikeya",
    },
    "rama": {
        "weapons": ["Kodanda (bow)", "Brahmastra"],
        "festivals": ["Rama Navami", "Diwali", "Vijayadashami"],
        "symbolism": "Upright conduct, compassion, and steadfast adherence to dharma.",
        "reference_url": "https://en.wikipedia.org/wiki/Rama",
    },
    "sita": {
        "festivals": ["Sita Navami", "Vivaha Panchami"],
        "symbolism": "Resilience, dignity, fidelity, and kinship with the earth (Bhumi).",
        "reference_url": "https://en.wikipedia.org/wiki/Sita",
    },
    "hanuman": {
        "weapons": ["Gada (mace)"],
        "boons": ["Immortal Chiranjivi; immune to Brahma's astras upon honoring them"],
        "curses": ["Temporarily forgot his immense strength until reminded by Jambavan"],
        "festivals": ["Hanuman Jayanti"],
        "symbolism": "Selfless bhakti, fearless service, strength tempered by humility.",
        "reference_url": "https://en.wikipedia.org/wiki/Hanuman",
    },
    "krishna": {
        "weapons": ["Sudarshana Chakra", "Kaumodaki (mace)", "Panchajanya (conch)", "Sharnga (bow)"],
        "curses": ["Gandhari's lament regarding the eventual fall of the Yadava clan"],
        "festivals": ["Janmashtami", "Govardhan Puja", "Holi"],
        "symbolism": "Joyful wisdom, divine friendship, and detached action (Nishkama Karma).",
        "reference_url": "https://en.wikipedia.org/wiki/Krishna",
    },
    "radha": {
        "festivals": ["Radhashtami", "Holi (Lathmar Holi)"],
        "symbolism": "Pure unconditional love and devotion (prema-bhakti).",
        "reference_url": "https://en.wikipedia.org/wiki/Radha",
    },
    "ravana": {
        "weapons": ["Chandrahasa (sword)"],
        "boons": ["Invincible to gods, gandharvas, and asuras (omitted humans and vanaras)"],
        "curses": ["Nalakuvara's curse against forcing any unwilling woman; Nandi's warning of monkeys"],
        "symbolism": "Immense scholarship undone by pride and uncontrolled desire.",
        "reference_url": "https://en.wikipedia.org/wiki/Ravana",
    },
    "kumbhakarna": {
        "weapons": ["Iron mace", "Trident"],
        "boons": ["Tricked by Saraswati into asking for eternal sleep (nidra) instead of rule (indratva)"],
        "symbolism": "Tragic loyalty outweighing personal counsel.",
        "reference_url": "https://en.wikipedia.org/wiki/Kumbhakarna",
    },
    "arjuna": {
        "weapons": ["Gandiva (bow)", "Pashupatastra", "Anjalika", "Devadatta (conch)"],
        "boons": ["Received divine arms from Shiva, Indra, and the Dikpalas"],
        "curses": ["Urvashi's curse to spend a year as Brihannala (turned into a blessing in exile)"],
        "symbolism": "Single-pointed focus, honest inquiry, and disciplined mastery.",
        "reference_url": "https://en.wikipedia.org/wiki/Arjuna",
    },
    "karna": {
        "weapons": ["Vijaya (bow)", "Vasavi Shakti (one-use spear)", "Natural Kavacha & Kundala"],
        "curses": ["Parashurama's curse to forget the Brahmastra incantation; earth-wheel curse"],
        "symbolism": "Boundless generosity and dignity amid complex loyalties.",
        "reference_url": "https://en.wikipedia.org/wiki/Karna",
    },
    "bhishma": {
        "weapons": ["Bow", "Praswapa"],
        "boons": ["Iccha-mrityu (power to choose the exact moment of his own death)"],
        "symbolism": "Unwavering oath, duty, and elder statesmanship.",
        "reference_url": "https://en.wikipedia.org/wiki/Bhishma",
    },
    "bhima": {
        "weapons": ["Heavy iron/gold gada (mace)"],
        "boons": ["Immense strength from consuming Naga nectar in Nagaloka"],
        "symbolism": "Protective strength and fierce loyalty to family.",
        "reference_url": "https://en.wikipedia.org/wiki/Bhima",
    },
    "draupadi": {
        "festivals": ["Draupadi Amman fire-walking festivals (South India)"],
        "symbolism": "Courage, sharp intellect, and unyielding dignity.",
        "reference_url": "https://en.wikipedia.org/wiki/Draupadi",
    },
    "gandhari": {
        "boons": ["Shiva's boon of a hundred sons"],
        "curses": ["Curse uttered in grief in the Stri Parva"],
        "symbolism": "Devotion, endurance, and the tragic human cost of war.",
        "reference_url": "https://en.wikipedia.org/wiki/Gandhari_(Mahabharata)",
    },
    "ashwatthama": {
        "weapons": ["Narayanastra", "Brahmashirsha", "Sword"],
        "curses": ["Condemned by Krishna to wander without his forehead jewel"],
        "symbolism": "Vengeance unbound by dharma.",
        "reference_url": "https://en.wikipedia.org/wiki/Ashwatthama",
    },
    "ekalavya": {
        "weapons": ["Wooden/reed bow and arrows"],
        "symbolism": "Self-directed mastery and extraordinary devotion to a teacher.",
        "reference_url": "https://en.wikipedia.org/wiki/Ekalavya",
    },
    "narasimha": {
        "weapons": ["Claws", "Sudarshana Chakra", "Gada"],
        "festivals": ["Narasimha Jayanti"],
        "symbolism": "Fierce divine protection transcending mortal loopholes and fear.",
        "reference_url": "https://en.wikipedia.org/wiki/Narasimha",
    },
    "hiranyakashipu": {
        "boons": ["Could not be slain by man or beast, indoors or out, day or night, earth or sky"],
        "symbolism": "Hubris attempting to outwit cosmic order.",
        "reference_url": "https://en.wikipedia.org/wiki/Hiranyakashipu",
    },
    "prahlada": {
        "boons": ["Protected unscathed from fire, poison, and cliffs; ruled righteously"],
        "symbolism": "Unshakeable childlike faith amidst adversity.",
        "reference_url": "https://en.wikipedia.org/wiki/Prahlada",
    },
    "mahabali": {
        "festivals": ["Onam", "Balipratipada"],
        "boons": ["Granted annual return to visit his beloved subjects during Onam"],
        "symbolism": "Generosity and humility even at the height of sovereign power.",
        "reference_url": "https://en.wikipedia.org/wiki/Mahabali",
    },
    "vamana": {
        "festivals": ["Vamana Jayanti", "Onam"],
        "symbolism": "Infinite transcendence concealed within humble simplicity.",
        "reference_url": "https://en.wikipedia.org/wiki/Vamana",
    },
    "parashurama": {
        "weapons": ["Parashu (divine battle-axe)", "Vijaya (bow)"],
        "boons": ["Immortal Chiranjivi; received Parashu from Shiva"],
        "festivals": ["Parashurama Jayanti", "Akshaya Tritiya"],
        "symbolism": "Fierce discipline restoring balance when power turns tyrannical.",
        "reference_url": "https://en.wikipedia.org/wiki/Parashurama",
    },
    "hayagriva": {
        "symbolism": "Pure intellect, sacred knowledge, and recovery of the lost Vedas.",
        "reference_url": "https://en.wikipedia.org/wiki/Hayagriva",
    },
    "varaha": {
        "weapons": ["Tusks", "Sudarshana Chakra", "Gada"],
        "festivals": ["Varaha Jayanti"],
        "symbolism": "Courageous upliftment of the earth from cosmic chaos.",
        "reference_url": "https://en.wikipedia.org/wiki/Varaha",
    },
    "matsya": {
        "festivals": ["Matsya Jayanti"],
        "symbolism": "Guidance and preservation of knowledge through turbulent change.",
        "reference_url": "https://en.wikipedia.org/wiki/Matsya",
    },
    "kurma": {
        "festivals": ["Kurma Jayanti"],
        "symbolism": "Steady inward endurance upholding monumental effort.",
        "reference_url": "https://en.wikipedia.org/wiki/Kurma",
    },
    "indra": {
        "weapons": ["Vajra (thunderbolt)", "Rainbow bow (Indradhanush)"],
        "symbolism": "Sovereign energy, storms, rain, and vitality.",
        "reference_url": "https://en.wikipedia.org/wiki/Indra",
    },
    "yama": {
        "weapons": ["Danda (staff of justice)", "Kala-pasha (noose)"],
        "festivals": ["Yamadwitiya (Bhai Dooj)", "Dhanteras (Yama Deepam)"],
        "symbolism": "Impartial justice, mortality, and teacher of immortality to Nachiketa.",
        "reference_url": "https://en.wikipedia.org/wiki/Yama_(Hinduism)",
    },
    "surya": {
        "festivals": ["Makar Sankranti", "Chhath Puja", "Ratha Saptami"],
        "symbolism": "Radiance, truth, health, and the steady rhythm of time.",
        "reference_url": "https://en.wikipedia.org/wiki/Surya",
    },
    "shani": {
        "festivals": ["Shani Jayanti"],
        "symbolism": "Discipline, patience, and impartial karmic accountability.",
        "reference_url": "https://en.wikipedia.org/wiki/Shani",
    },
    "nachiketa": {
        "boons": ["Three boons from Yama culminating in Brahmavidya (knowledge of Atman)"],
        "symbolism": "Fearless youthful inquiry seeking truth beyond fleeting pleasure.",
        "reference_url": "https://en.wikipedia.org/wiki/Nachiketa",
    },
    "savitri": {
        "boons": ["Restored Satyavan's life, her father-in-law's sight/kingdom, and heirs"],
        "festivals": ["Vat Savitri Vrat"],
        "symbolism": "Calm intelligence and steadfast devotion outwitting despair.",
        "reference_url": "https://en.wikipedia.org/wiki/Savitri_and_Satyavan",
    },
    "venkateswara": {
        "weapons": ["Sudarshana Chakra", "Shankha"],
        "festivals": ["Tirumala Brahmotsavam", "Vaikuntha Ekadashi"],
        "symbolism": "Refuge and compassion in the Kali Yuga.",
        "reference_url": "https://en.wikipedia.org/wiki/Venkateswara",
    },
    "meenakshi": {
        "festivals": ["Chithirai Thiruvizha (Meenakshi Thirukalyanam)"],
        "symbolism": "Fearless queenly grace and divine partnership.",
        "reference_url": "https://en.wikipedia.org/wiki/Meenakshi",
    },
    "annapurna": {
        "festivals": ["Annapurna Jayanti"],
        "symbolism": "Bountiful nourishment for both body and spirit.",
        "reference_url": "https://en.wikipedia.org/wiki/Annapurna_(goddess)",
    },
    "ayyappan": {
        "weapons": ["Bow & arrows"],
        "festivals": ["Makaravilakku", "Mandala Pooja"],
        "symbolism": "Self-restraint, unity (Hariharaputra), and harmony with nature.",
        "reference_url": "https://en.wikipedia.org/wiki/Ayyappan",
    },
    "khandoba": {
        "weapons": ["Khanda (broad sword)"],
        "festivals": ["Champa Shashthi"],
        "symbolism": "Guardian valor protecting devotees and rural dharma.",
        "reference_url": "https://en.wikipedia.org/wiki/Khandoba",
    },
    "adi shankara": {
        "festivals": ["Shankara Jayanti"],
        "symbolism": "Non-dual clarity (Advaita Vedanta) harmonizing devotion and inquiry.",
        "reference_url": "https://en.wikipedia.org/wiki/Adi_Shankara",
    },
    "garuda": {
        "boons": ["Granted freedom for his mother Vinata and immortality by Vishnu"],
        "symbolism": "Swift devotion, vigilance, and mastery over poisonous tendencies.",
        "reference_url": "https://en.wikipedia.org/wiki/Garuda",
    },
    "nandi": {
        "symbolism": "Steadfast dharma, patient listening, and selfless service.",
        "reference_url": "https://en.wikipedia.org/wiki/Nandi_(bull)",
    },
    "vasuki": {
        "symbolism": "Hidden vital energy harnessed constructively for collective good.",
        "reference_url": "https://en.wikipedia.org/wiki/Vasuki",
    },
    "mahishasura": {
        "boons": ["Believed no male deity or mortal could vanquish him"],
        "symbolism": "Stubborn ignorance and shifting arrogance overcome by Durga.",
        "reference_url": "https://en.wikipedia.org/wiki/Mahishasura",
    },
}


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    chars = data["characters"]
    enriched = 0
    for c in chars:
        patch = STORY_DATA.get(c["name"].lower(), {})
        c["weapons"] = patch.get("weapons", c.get("weapons", []))
        c["boons"] = patch.get("boons", c.get("boons", []))
        c["curses"] = patch.get("curses", c.get("curses", []))
        c["festivals"] = patch.get("festivals", c.get("festivals", []))
        c["symbolism"] = patch.get("symbolism", c.get("symbolism", ""))
        # Preserve Wikidata/Wikipedia URL automatically if present in appearance.source
        src = (c.get("appearance") or {}).get("source", "")
        if patch.get("reference_url"):
            c["reference_url"] = patch["reference_url"]
        elif "https://" in src:
            c["reference_url"] = "https://" + src.split("https://", 1)[1].split()[0]
        else:
            c["reference_url"] = c.get("reference_url", "")
        if patch:
            enriched += 1

    data["story_enriched_count"] = enriched
    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Enriched storytelling fields on {enriched} key profiles (all {len(chars)} carry normalized schema).")


if __name__ == "__main__":
    main()
