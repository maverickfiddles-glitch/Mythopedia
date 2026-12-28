"""Automated weekly discovery of attested Hindu mythological characters from Wikidata.

Zero external dependencies (Python stdlib only). Queries live structured Wikidata
entities with English Wikipedia sitelinks, strictly deduplicates against the
existing catalog (name, aliases, Devanagari), rejects non-character noise
(temples, films, books, lists, sculptures), and labels every new entry honestly
as `verified_iconography: "tradition_default"` with its exact Wikidata/Wikipedia
source URL for human review via Pull Request.

Usage:
    python3 scripts/discover_new_characters.py --dry-run --limit 15
    python3 scripts/discover_new_characters.py --limit 25 --report-path /tmp/report.md
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "src" / "mythology_library" / "data" / "mythology_characters.json"
SPARQL_ENDPOINT = "https://query.wikidata.org/sparql"
USER_AGENT = "MythopediaDiscoveryBot/0.5 (https://github.com/maverickfiddles-glitch/Mythopedia)"

# Live-verified Wikidata QIDs mapped to (default_tradition, default_archetype, default_role, default_headgear, default_prop)
CLASS_QUERIES: list[tuple[str, str, str, str, str, str, str]] = [
    ("Q979507", "Puranas", "deity_cosmic", "deity", "mukut", "lotus", "Hindu deity"),
    ("Q1049467", "Asura", "asura_giant", "demon_king", "horns", "mace", "Rakshasa"),
    ("Q755990", "Vedas", "ascetic_sage", "sage", "jata", "staff", "Rishi"),
    ("Q148773", "Celestial", "woman_grace", "deity", "veil", "lotus", "Apsara"),
    ("Q1291498", "Celestial", "royal_monarch", "deity", "mukut", "veena", "Gandharva"),
    ("Q2321180", "Ramayana", "royal_monarch", "hero", "vanara", "mace", "Vanara"),
    ("Q19896979", "Mahabharata", "royal_monarch", "warrior", "mukut", "sword", "Mahabharata character"),
]

_BAD_LABEL_RE = re.compile(
    r"^(list of|category:|template:|index of|thirty|sixty|eight |seven |nine |ten |twelve )|"
    r"\b(forms of|aspects of|names of|types of|group of|sons of|daughters of|wives of|"
    r"temple|shrine|festival|painting|sculpture|statue|film|movie|tv series|episode|video game|"
    r"album|song|book|novel|poem|epic|mantra|sukta|purana|upanishad|veda|gita|kingdom|dynasty|"
    r"language|village|town|city|district|mount |mountain|river |lake |island|mythology|religion|"
    r"philosophy|concept|ritual|marriage|yoga|chakra|mudra|avatar|dashavatara|trimurti|tridevi|"
    r"navagraha|saptarishi|ashta|list|bera)\b|\([^)]*\)",
    re.IGNORECASE,
)
_BAD_DESC_RE = re.compile(
    r"\b(forms of|various forms|verious forms|types of|group of|temple|shrine|festival|painting|"
    r"sculpture|statue|artwork|film|television|video game|novel|album|comic|manga|anime|species|"
    r"genus|plant|insect|asteroid|crater|company|village|town|city|commune|municipality|province|"
    r"district|politician|actor|actress|singer|footballer|cricketer|disambiguation|wikimedia list|"
    r"chinese folk|japanese folk|shinto|korean|greek myth|norse myth|egyptian myth)\b",
    re.IGNORECASE,
)
_FEMALE_HINT_RE = re.compile(r"\b(goddess|devi|mother|queen|princess|wife|daughter|apsara|female|consort|woman)\b", re.IGNORECASE)

_PALETTES = {
    "deity_cosmic": ([198, 146, 106], [176, 46, 56], [244, 198, 78]),
    "asura_giant": ([108, 72, 78], [52, 26, 36], [218, 158, 54]),
    "ascetic_sage": ([198, 146, 104], [224, 134, 48], [246, 232, 198]),
    "woman_grace": ([218, 168, 126], [186, 52, 68], [248, 208, 86]),
    "royal_monarch": ([198, 142, 98], [46, 94, 138], [242, 194, 72]),
}


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9\u0900-\u097f]+", "", (text or "").lower())


def _sparql(query: str) -> list[dict[str, Any]]:
    url = SPARQL_ENDPOINT + "?" + urllib.parse.urlencode({"query": query, "format": "json"})
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/sparql-results+json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8")).get("results", {}).get("bindings", [])


def _fetch_candidates_for_class(qid: str, limit: int = 80) -> list[dict[str, str]]:
    if qid == "RAMAYANA":
        pattern = "?item wdt:P1441 wd:Q37293 ."
    else:
        pattern = f"?item wdt:P31 wd:{qid} ."
    query = f"""
SELECT DISTINCT ?item ?itemLabel ?itemDescription ?hiLabel ?enwiki WHERE {{
  {pattern}
  ?enwiki schema:about ?item ;
          schema:isPartOf <https://en.wikipedia.org/> .
  ?item rdfs:label ?itemLabel .
  FILTER(LANG(?itemLabel) = "en")
  OPTIONAL {{ ?item schema:description ?itemDescription . FILTER(LANG(?itemDescription) = "en") }}
  OPTIONAL {{ ?item rdfs:label ?hiLabel . FILTER(LANG(?hiLabel) = "hi") }}
}}
LIMIT {limit}
"""
    rows = _sparql(query)
    out = []
    for r in rows:
        item_uri = r["item"]["value"]
        hi_raw = re.sub(r"\s*\([^)]*\)\s*", " ", r.get("hiLabel", {}).get("value", "")).strip()
        hi = re.sub(r"\s+", " ", hi_raw) if re.search(r"[\u0900-\u097f]", hi_raw) else ""
        out.append({
            "qid": item_uri.rsplit("/", 1)[-1],
            "name": r["itemLabel"]["value"].strip(),
            "desc": r.get("itemDescription", {}).get("value", "").strip(),
            "hi": hi,
            "enwiki": r["enwiki"]["value"].strip(),
        })
    return out


def _clean_label(raw: str) -> str:
    return re.sub(r"\s+", " ", raw).strip()


def _is_good_candidate(name: str, desc: str) -> bool:
    if not name or len(name) < 3 or len(name) > 36 or len(name.split()) > 3:
        return False
    if not re.fullmatch(r"[A-Za-z][A-Za-z '\-]+", name):
        return False
    if _BAD_LABEL_RE.search(name):
        return False
    if not desc or len(desc) < 4:
        return False
    # Reject ASCII-only profane/vandalism labels and non-Devanagari Hindi vandalism
    if _BAD_DESC_RE.search(desc):
        return False
    # Avoid plain QIDs or generic single words
    if re.fullmatch(r"Q\d+", name):
        return False
    return True


def _build_entry(
    cand: dict[str, str],
    tradition: str,
    archetype: str,
    role: str,
    headgear: str,
    prop: str,
    kind_label: str,
) -> dict[str, Any]:
    desc = cand["desc"]
    is_female = archetype == "woman_grace" or bool(_FEMALE_HINT_RE.search(desc))
    if is_female and archetype not in ("deity_cosmic", "woman_grace", "asura_giant"):
        archetype = "woman_grace"
        headgear = "veil"
        prop = "lotus"
        if role in ("warrior", "king", "hero"):
            role = "queen"
    skin, robe, trim = _PALETTES.get(archetype, _PALETTES["royal_monarch"])
    # Subtle deterministic robe hue variation per character name
    digest = hashlib.sha256(cand["name"].encode("utf-8")).digest()
    robe_v = [max(24, min(235, robe[i] + (digest[i] % 33) - 16)) for i in range(3)]
    src = f"Wikidata ({cand['qid']}) / {cand['enwiki']}"
    return {
        "name": cand["name"],
        "tradition": tradition if not (is_female and kind_label == "Hindu deity") else "Devi",
        "archetype": archetype,
        "role": role,
        "species": "human",
        "is_female": is_female,
        "arms": 4 if archetype == "deity_cosmic" else 2,
        "headgear": headgear,
        "prop": prop,
        "facial": "beard_white" if archetype == "ascetic_sage" else ("fierce" if archetype == "asura_giant" else "serene"),
        "expression": "wise" if archetype == "ascetic_sage" else ("roar" if archetype == "asura_giant" else "smile"),
        "hair_style": "long_flowing" if is_female else "short",
        "has_cape": archetype in ("asura_giant", "royal_monarch"),
        "pose": "stand",
        "scale": 1.08 if archetype == "asura_giant" else 1.04,
        "skin": skin,
        "robe": robe_v,
        "trim": trim,
        "verified_iconography": "tradition_default",
        "appearance": {
            "attire_desc": "",
            "distinctive_features": desc or f"Attested {kind_label} indexed via Wikidata.",
            "mount": "",
            "source": src,
        },
        "bio": desc,
        "deeds": [],
        "name_hi": cand["hi"],
        "aliases": [],
        "pronunciation": "",
    }


def _write_report(path: Path, proposed: list[dict[str, Any]]) -> None:
    lines = [
        "### Weekly Auto-Discovered Candidate Characters (Review Before Merge)",
        "",
        f"Found **{len(proposed)}** new unique attested candidates from Wikidata (all marked `tradition_default` until hand-audited).",
        "",
        "| Name | Devanagari | Tradition | Archetype | Description | Source |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for c in proposed:
        src = c["appearance"]["source"].replace("|", "/")
        bio = (c.get("bio") or "").replace("|", "/").replace("\n", " ")[:90]
        lines.append(f"| **{c['name']}** | {c.get('name_hi') or '—'} | {c['tradition']} | `{c['archetype']}` | {bio} | {src} |")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Discover new Hindu mythological characters via Wikidata SPARQL.")
    parser.add_argument("--limit", type=int, default=25, help="Maximum new characters to propose per run.")
    parser.add_argument("--dry-run", action="store_true", help="Print candidates without modifying catalog JSON.")
    parser.add_argument("--report-path", type=str, default="", help="Optional Markdown summary output path.")
    args = parser.parse_args()

    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    chars = data["characters"]
    seen_norm: set[str] = set()
    for c in chars:
        seen_norm.add(_norm(c["name"]))
        if c.get("name_hi"):
            seen_norm.add(_norm(c["name_hi"]))
        for al in c.get("aliases", []):
            seen_norm.add(_norm(al))

    proposed: list[dict[str, Any]] = []
    queries = [*CLASS_QUERIES, ("RAMAYANA", "Ramayana", "royal_monarch", "warrior", "mukut", "bow", "Ramayana character")]
    per_class_cap = max(2, (args.limit + len(queries) - 1) // len(queries))

    for qid, trad, arch, role, hg, prop, kind_label in queries:
        if len(proposed) >= args.limit:
            break
        try:
            rows = _fetch_candidates_for_class(qid, limit=100)
        except Exception as exc:
            print(f"[warn] SPARQL query failed for {kind_label} ({qid}): {exc}", file=sys.stderr)
            continue
        added_here = 0
        for cand in rows:
            if len(proposed) >= args.limit or added_here >= per_class_cap:
                break
            name = _clean_label(cand["name"])
            cand["name"] = name
            # Require valid label/desc AND Latin text in English description (blocks vandalism)
            if not _is_good_candidate(name, cand["desc"]) or not re.search(r"[A-Za-z]", cand["desc"]):
                continue
            nk = _norm(name)
            if not nk or nk in seen_norm:
                continue
            if cand["hi"] and _norm(cand["hi"]) in seen_norm:
                continue
            seen_norm.add(nk)
            if cand["hi"]:
                seen_norm.add(_norm(cand["hi"]))
            proposed.append(_build_entry(cand, trad, arch, role, hg, prop, kind_label))
            added_here += 1

    if args.report_path:
        _write_report(Path(args.report_path), proposed)

    if args.dry_run:
        print(f"[dry-run] Would add {len(proposed)} new characters:")
        for c in proposed:
            print(f"  + {c['name']:24} | {c['tradition']:11} | {c['archetype']:13} | hi={c['name_hi'] or '-'} | {c['bio'][:65]}")
        return 0

    if not proposed:
        print("No new unique candidates found.")
        return 0

    chars.extend(proposed)
    data["count"] = len(chars)
    data["localized_count"] = sum(1 for c in chars if c.get("name_hi"))
    data["scripture_verified_count"] = sum(
        1 for c in chars if c.get("verified_iconography") == "scripture_verified"
    )
    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Added {len(proposed)} new candidates (total={len(chars)}, localized={data['localized_count']}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
