"""Lossless deduplication of exact alias-as-primary duplicate records in Mythopedia.

Preserves all unique aliases, deeds, weapons, boons, curses, festivals,
and fills any missing bio / name_hi / name_iast / symbolism / reference_url
on the canonical record. Rewires relation edges cleanly, dropping self-loops
and duplicate edges. Also keeps distinct figures separate (e.g. Vasudeva,
father of Krishna, is NOT merged into Vishnu).
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "src" / "mythology_library" / "data" / "mythology_characters.json"

# Distinct entities whose name happens to overlap with a deity epithet
DO_NOT_MERGE = {
    ("Vishnu", "Vasudeva"),
}

# Explicit canonical -> duplicate overrides (to break cycles/chains cleanly)
EXPLICIT_MERGES: list[tuple[str, str]] = [
    ("Shukracharya", "Shukra"),
    ("Gajanana", "Vinayaka"),
    ("Gajanana", "Vighnaharta"),
    # Verified phonetic / spelling duplicates (20 pairs)
    ("Shambara", "Sambara"),
    ("Shankhachuda", "Sankhachuda"),
    ("Gandaberunda", "Gandabherunda"),
    ("Vishwavasu", "Viswavasu"),
    ("Bhuvaneshvari", "Bhuvaneshwari"),
    ("Medha", "Meda"),
    ("Nila", "Neela"),
    ("Shatanika", "Satanika"),
    ("Shrutakarma", "Srutakarma"),
    ("Shrutasena", "Srutasena"),
    ("Shvetaketu", "Svetaketu"),
    ("Ajamida", "Ajameedha"),
    ("Bhuta", "Bhootha"),
    ("Kalmashapada", "Kalmasapada"),
    ("Sudama", "Sudhama"),
    ("Thirumangai", "Tirumangai"),
    ("Vishvasaha", "Visvasaha"),
    ("Venkateswara", "Venkateshwara"),
    ("Tripura Sundari", "Tripurasundari"),
    ("Vidyadhara", "Vidya Dhara"),
    # Verified same-species near-duplicate beasts (3 pairs)
    ("Hamsa", "Hamsa Bird"),
    ("Jatayu", "Jatayu Hero"),
    ("Supratika Elephant", "Supratika"),
]


def _merge_list(dst: list[str], src: list[str], exclude_lower: set[str] | None = None) -> list[str]:
    out = list(dst or [])
    seen = {x.strip().lower() for x in out if x}
    if exclude_lower:
        seen |= exclude_lower
    for item in src or []:
        s = str(item).strip()
        if s and s.lower() not in seen:
            out.append(s)
            seen.add(s.lower())
    return out


def _merge_into(canon: dict, dup: dict) -> None:
    canon_l = canon["name"].lower()
    # Add duplicate's primary name + aliases into canonical aliases
    canon["aliases"] = _merge_list(canon.get("aliases") or [], [dup["name"], *(dup.get("aliases") or [])], {canon_l})
    # Fill missing scalar metadata without overwriting canonical curated values
    for fld in ("name_hi", "name_iast", "pronunciation", "symbolism", "reference_url"):
        if not canon.get(fld) and dup.get(fld):
            canon[fld] = dup[fld]
    if len(dup.get("bio") or "") > len(canon.get("bio") or "") + 25 and not canon.get("bio"):
        canon["bio"] = dup["bio"]
    # Upgrade iconography status if duplicate had scripture_verified
    if canon.get("verified_iconography") != "scripture_verified" and dup.get("verified_iconography") == "scripture_verified":
        canon["verified_iconography"] = "scripture_verified"
        c_app = canon.setdefault("appearance", {})
        d_app = dup.get("appearance") or {}
        if c_app.get("appearance_source") != "scripture_verified" and d_app.get("appearance_source") == "scripture_verified":
            c_app["appearance_source"] = "scripture_verified"
            for af in ("attire_desc", "distinctive_features", "mount", "source"):
                if not c_app.get(af) and d_app.get(af):
                    c_app[af] = d_app[af]
    # Merge unique list fields
    for lf in ("deeds", "weapons", "boons", "curses", "festivals"):
        canon[lf] = _merge_list(canon.get(lf) or [], dup.get(lf) or [])


def main() -> int:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    chars = data["characters"]
    rels = data["relations"]
    by_name = {c["name"]: c for c in chars}

    # Remove false-positive epithet alias ("Vasudeva" on Vishnu) so Krishna's father stays distinct
    if "Vishnu" in by_name:
        by_name["Vishnu"]["aliases"] = [
            a for a in (by_name["Vishnu"].get("aliases") or []) if a.lower() != "vasudeva"
        ]

    # Build merge plan: canonical -> duplicate
    merges: list[tuple[str, str]] = list(EXPLICIT_MERGES)
    planned_dups = {d for _, d in merges}
    by_lower = {c["name"].lower(): c for c in chars}
    for c in chars:
        if c["name"] in planned_dups:
            continue
        for a in list(c.get("aliases") or []):
            other = by_lower.get(a.strip().lower())
            if not other or other["name"] == c["name"]:
                continue
            if (c["name"], other["name"]) in DO_NOT_MERGE or (other["name"], c["name"]) in DO_NOT_MERGE:
                continue
            if other["name"] in planned_dups or c["name"] in planned_dups:
                continue
            if (other["name"], c["name"]) in merges:
                continue
            merges.append((c["name"], other["name"]))
            planned_dups.add(other["name"])

    # Apply merges & record rename map
    rename: dict[str, str] = {}
    for canon_nm, dup_nm in merges:
        if canon_nm in by_name and dup_nm in by_name:
            _merge_into(by_name[canon_nm], by_name[dup_nm])
            rename[dup_nm.lower()] = canon_nm

    drop_set = {d.lower() for _, d in merges if d in by_name}
    new_chars = [c for c in chars if c["name"].lower() not in drop_set]

    # Rewire relations and deduplicate (including symmetric duplicates)
    new_rels = []
    seen_sym: set[tuple[str, str, str]] = set()
    for r in rels:
        fr = rename.get(r["from"].lower(), r["from"])
        to = rename.get(r["to"].lower(), r["to"])
        if fr.lower() == to.lower():
            continue
        key = (min(fr.lower(), to.lower()), max(fr.lower(), to.lower()), r["relation"])
        if key in seen_sym:
            continue
        seen_sym.add(key)
        nr = dict(r)
        nr["from"] = fr
        nr["to"] = to
        new_rels.append(nr)

    data["characters"] = new_chars
    data["relations"] = new_rels
    data["count"] = len(new_chars)
    data["scripture_verified_count"] = sum(1 for c in new_chars if c.get("verified_iconography") == "scripture_verified")
    data["with_deeds_count"] = sum(1 for c in new_chars if c.get("deeds"))
    data["relation_count"] = len(new_rels)
    data["localized_count"] = sum(1 for c in new_chars if c.get("name_hi"))
    data["iast_count"] = sum(1 for c in new_chars if c.get("name_iast"))

    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Merged {len(drop_set)} alias-duplicate records: {len(chars)} -> {len(new_chars)} characters, {len(rels)} -> {len(new_rels)} relations.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
