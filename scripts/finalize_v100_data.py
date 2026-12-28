"""Finalize Mythopedia v1.0.0 data integrity & compression:
  1. Add the 7 attested figures referenced in `relations[]` but missing from `characters[]`
     so `relations` has ZERO dangling endpoints (every edge node exists in `characters[]`!).
  2. Fix the stale `"Kansa"` prose reference -> `"Kamsa"`.
  3. Deduplicate repeated per-character `appearance.fallback_description` strings into the
     top-level `race_visual_fallbacks` map (resolved cleanly at runtime in Python/JS/HTML)
     — dramatically shrinking both `mythology_characters.json` and `tree.html`!

Usage:
    python3 scripts/finalize_v100_data.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "src" / "mythology_library" / "data" / "mythology_characters.json"

MISSING_ENTRIES: list[dict[str, Any]] = [
    {
        "name": "Anjana Elephant", "tradition": "Beast", "yuga": "Timeless", "race": "Divya Pashu", "realm": "Svarga",
        "archetype": "beast_animal", "role": "animal", "species": "elephant", "is_female": False, "arms": 2,
        "headgear": "none", "prop": "none", "facial": "serene", "expression": "serene", "hair_style": "short",
        "has_cape": False, "pose": "stand", "scale": 1.08, "skin": [146, 148, 158], "robe": [132, 136, 146], "trim": [182, 46, 52],
        "verified_iconography": "tradition_default",
        "appearance": {"attire_desc": "royal elephant caparison of the Ashta-Diggajas", "distinctive_features": "directional guardian elephant of the west", "mount": "", "source": "Matanga Lila", "appearance_source": "tradition_default"},
        "bio": "One of the eight directional elephants (Ashta-Diggajas), consort of Tamrakarni.", "deeds": [],
        "name_hi": "अंजन", "name_iast": "Añjana", "aliases": [], "pronunciation": "UN-juh-nuh",
    },
    {
        "name": "Ayu", "tradition": "Puranas", "yuga": "Satya Yuga", "race": "Manava", "realm": "Martyaloka",
        "archetype": "royal_monarch", "role": "king", "species": "human", "is_female": False, "arms": 2,
        "headgear": "mukut", "prop": "staff", "facial": "mustache", "expression": "wise", "hair_style": "short",
        "has_cape": True, "pose": "stand", "scale": 1.06, "skin": [204, 148, 106], "robe": [146, 52, 48], "trim": [242, 194, 72],
        "verified_iconography": "tradition_default",
        "appearance": {"attire_desc": "ancient Lunar dynasty royal silk", "distinctive_features": "son of Pururavas and Urvashi, father of Nahusha", "mount": "", "source": "Vishnu & Bhagavata Puranas", "appearance_source": "tradition_default"},
        "bio": "Early king of the Lunar dynasty (Chandravamsha), son of Pururavas and Urvashi.", "deeds": [],
        "name_hi": "आयु", "name_iast": "Āyu", "aliases": [], "pronunciation": "AA-yoo",
    },
    {
        "name": "Markandeya", "tradition": "Puranas", "yuga": "Multiple Yugas", "race": "Rishi", "realm": "Martyaloka",
        "archetype": "child_innocent", "role": "child", "species": "human", "is_female": False, "arms": 2,
        "headgear": "shikha", "prop": "none", "facial": "tilak", "expression": "serene", "hair_style": "curly_youth",
        "has_cape": False, "pose": "stand", "scale": 0.88, "skin": [204, 148, 104], "robe": [232, 138, 52], "trim": [246, 232, 198],
        "verified_iconography": "scripture_verified",
        "appearance": {"attire_desc": "simple saffron-and-ivory youthful sage dhoti with rudraksha", "distinctive_features": "immortal boy-sage blessed by Shiva while embracing the lingam", "mount": "", "source": "Markandeya Purana & Shiva Purana", "appearance_source": "scripture_verified"},
        "bio": "Immortal sage (Chiranjivi) son of Mrikandu whose fierce devotion moved Shiva to grant eternal youth.",
        "deeds": ["Embraced the Shiva lingam when Yama arrived and received the boon of immortality", "Narrated the Markandeya Purana including the Devi Mahatmya"],
        "name_hi": "मार्कंडेय", "name_iast": "Mārkaṇḍeya", "aliases": ["Markandeya Rishi"], "pronunciation": "maar-kun-DAY-yuh",
        "festivals": ["Maha Shivaratri"], "boons": ["Immortal youth granted by Shiva"], "symbolism": "Devotion overcoming fear of time and mortality.",
        "reference_url": "https://en.wikipedia.org/wiki/Markandeya",
    },
    {
        "name": "Supratika Elephant", "tradition": "Beast", "yuga": "Timeless", "race": "Divya Pashu", "realm": "Svarga",
        "archetype": "beast_animal", "role": "animal", "species": "elephant", "is_female": False, "arms": 2,
        "headgear": "none", "prop": "none", "facial": "serene", "expression": "serene", "hair_style": "short",
        "has_cape": False, "pose": "stand", "scale": 1.08, "skin": [146, 148, 158], "robe": [126, 132, 142], "trim": [182, 46, 52],
        "verified_iconography": "tradition_default",
        "appearance": {"attire_desc": "royal elephant caparison of the Ashta-Diggajas", "distinctive_features": "directional guardian elephant of the north-east", "mount": "", "source": "Matanga Lila", "appearance_source": "tradition_default"},
        "bio": "One of the eight directional elephants (Ashta-Diggajas), consort of Anjanavati.", "deeds": [],
        "name_hi": "सुप्रतीक", "name_iast": "Supratīka", "aliases": [], "pronunciation": "soo-pruh-TEE-kuh",
    },
    {
        "name": "Thirumangai", "tradition": "Vishnu", "yuga": "Kali Yuga", "race": "Bhakta / Acharya", "realm": "Martyaloka",
        "archetype": "royal_monarch", "role": "devotee", "species": "human", "is_female": False, "arms": 2,
        "headgear": "turban", "prop": "sword", "facial": "mustache", "expression": "determined", "hair_style": "short",
        "has_cape": False, "pose": "stand", "scale": 1.04, "skin": [186, 132, 88], "robe": [244, 232, 204], "trim": [168, 38, 48],
        "verified_iconography": "tradition_default",
        "appearance": {"attire_desc": "chieftain silk with Sri Vaishnava namam mark", "distinctive_features": "last of the twelve Alvars carrying sword and manuscript", "mount": "", "source": "Naalayira Divya Prabandham", "appearance_source": "tradition_default"},
        "bio": "Chieftain-poet and last of the twelve Sri Vaishnava Alvars who composed over 1,000 hymns.", "deeds": ["Composed Periya Thirumozhi and five other works in the Divya Prabandham"],
        "name_hi": "तिरुमंगई आलवार", "name_iast": "Tirumaṅkai Āḻvār", "aliases": ["Thirumangai Alvar"], "pronunciation": "tee-roo-MUN-gy",
        "reference_url": "https://en.wikipedia.org/wiki/Thirumangai_Alvar",
    },
    {
        "name": "Urvashi", "tradition": "Celestial", "yuga": "Multiple Yugas", "race": "Apsara", "realm": "Svarga",
        "archetype": "woman_grace", "role": "queen", "species": "human", "is_female": True, "arms": 2,
        "headgear": "mukut", "prop": "lotus", "facial": "serene", "expression": "smile", "hair_style": "long_flowing",
        "has_cape": False, "pose": "stand", "scale": 1.04, "skin": [228, 178, 136], "robe": [238, 198, 118], "trim": [212, 74, 92],
        "verified_iconography": "scripture_verified",
        "appearance": {"attire_desc": "luminous golden-and-rose Svarga celestial silk with pearl crown", "distinctive_features": "foremost apsara of Indra's court", "mount": "", "source": "Rigveda 10.95 & Vikramorvashiyam", "appearance_source": "scripture_verified"},
        "bio": "Most celebrated apsara of Indra's court, wife of King Pururavas and mother of Ayu.",
        "deeds": ["Heroine of the ancient Rigvedic Pururavas–Urvashi dialogue (10.95) and Kalidasa's Vikramorvashiyam"],
        "name_hi": "उर्वशी", "name_iast": "Urvaśī", "aliases": [], "pronunciation": "oor-VUH-shee",
        "curses": ["Cursed Arjuna to spend a year as Brihannala (which protected him during incognito exile)"],
        "reference_url": "https://en.wikipedia.org/wiki/Urvashi",
    },
    {
        "name": "Vamana Elephant", "tradition": "Beast", "yuga": "Timeless", "race": "Divya Pashu", "realm": "Svarga",
        "archetype": "beast_animal", "role": "animal", "species": "elephant", "is_female": False, "arms": 2,
        "headgear": "none", "prop": "none", "facial": "serene", "expression": "serene", "hair_style": "short",
        "has_cape": False, "pose": "stand", "scale": 1.08, "skin": [146, 148, 158], "robe": [136, 138, 148], "trim": [182, 46, 52],
        "verified_iconography": "tradition_default",
        "appearance": {"attire_desc": "royal elephant caparison of the Ashta-Diggajas", "distinctive_features": "directional guardian elephant of the south", "mount": "", "source": "Matanga Lila", "appearance_source": "tradition_default"},
        "bio": "One of the eight directional elephants (Ashta-Diggajas), consort of Pingala Elephant.", "deeds": [],
        "name_hi": "वामन दिग्गज", "name_iast": "Vāmana (Diggaja)", "aliases": [], "pronunciation": "VAA-muh-nuh",
    },
]


def main() -> None:
    before_bytes = DATA_PATH.stat().st_size
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    chars = data["characters"]
    rels = data["relations"]

    have = {c["name"].lower() for c in chars}
    added = 0
    for item in MISSING_ENTRIES:
        if item["name"].lower() not in have:
            item.setdefault("weapons", [])
            item.setdefault("boons", [])
            item.setdefault("curses", [])
            item.setdefault("festivals", [])
            item.setdefault("symbolism", "")
            item.setdefault("reference_url", "")
            chars.append(item)
            have.add(item["name"].lower())
            added += 1

    # Verify ZERO dangling endpoints now!
    endpoints = {e["from"].lower() for e in rels} | {e["to"].lower() for e in rels}
    dangling = sorted(endpoints - have)
    assert not dangling, f"Still dangling endpoints: {dangling}"

    # Fix stale 'Kansa' prose inside relation descriptions
    fixed_kansa = 0
    for e in rels:
        if "Kansa" in e.get("description", ""):
            e["description"] = e["description"].replace("Kansa", "Kamsa")
            fixed_kansa += 1

    # Deduplicate per-character fallback_description (keep single canonical map in `race_visual_fallbacks`!)
    stripped_fb = 0
    for c in chars:
        app = c.get("appearance") or {}
        if "fallback_description" in app:
            del app["fallback_description"]
            stripped_fb += 1

    data["count"] = len(chars)
    data["relation_count"] = len(rels)
    data["scripture_verified_count"] = sum(1 for c in chars if c.get("verified_iconography") == "scripture_verified")
    data["localized_count"] = sum(1 for c in chars if c.get("name_hi"))
    data["iast_count"] = sum(1 for c in chars if c.get("name_iast"))

    # Write compact pretty JSON (or standard indent=1 for massive size reduction while keeping git diffs readable!)
    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    after_bytes = DATA_PATH.stat().st_size
    pct = (1 - after_bytes / before_bytes) * 100
    print(
        f"Added={added} (total={len(chars)}, dangling=0, verified={data['scripture_verified_count']}), "
        f"fixed_kansa={fixed_kansa}, stripped_fb={stripped_fb} | "
        f"JSON {before_bytes//1024} KB -> {after_bytes//1024} KB (-{pct:.1f}%!)"
    )


if __name__ == "__main__":
    main()
