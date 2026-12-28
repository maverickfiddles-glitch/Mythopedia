"""Multi-source automated weekly discovery of Hindu mythological characters.

Queries TWO independent structured public sources (zero external dependencies):
  1. **Wikidata SPARQL** (structured deity/rakshasa/rishi/apsara/gandharva/vanara/epic QIDs)
  2. **English Wikipedia Category API** (curated categories + REST summaries + Hindi links)

Classifies every proposed entry honestly with `yuga`, `race`, `realm`, and a
race-based visual fallback (`appearance_source: "race_fallback"`), deduplicates
across ALL sources and the existing catalog (name, aliases, Devanagari), and
writes a rich Markdown table for Pull Request review (never pushes directly to main).

Usage:
    python3 scripts/discover_new_characters.py --dry-run --limit 20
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
ENWIKI_API = "https://en.wikipedia.org/w/api.php"
ENWIKI_SUMMARY = "https://en.wikipedia.org/api/rest_v1/page/summary/"
USER_AGENT = "MythopediaDiscoveryBot/0.6 (https://github.com/maverickfiddles-glitch/Mythopedia)"

# Import shared race fallbacks cleanly when available
sys.path.insert(0, str(ROOT / "scripts"))
try:
    from enrich_v060_taxonomy_and_graph import RACE_VISUAL_FALLBACKS, _infer_race, _infer_realm, _infer_yuga
except Exception:
    RACE_VISUAL_FALLBACKS = {}
    _infer_race = lambda c: "Manava"  # noqa: E731
    _infer_yuga = lambda c: "Multiple Yugas"  # noqa: E731
    _infer_realm = lambda c, r: "Martyaloka"  # noqa: E731

CLASS_QUERIES: list[tuple[str, str, str, str, str, str, str]] = [
    ("Q979507", "Puranas", "deity_cosmic", "deity", "mukut", "lotus", "Hindu deity"),
    ("Q1049467", "Asura", "asura_giant", "demon_king", "horns", "mace", "Rakshasa"),
    ("Q755990", "Vedas", "ascetic_sage", "sage", "jata", "staff", "Rishi"),
    ("Q148773", "Celestial", "woman_grace", "deity", "veil", "lotus", "Apsara"),
    ("Q1291498", "Celestial", "royal_monarch", "deity", "mukut", "veena", "Gandharva"),
    ("Q2321180", "Ramayana", "royal_monarch", "hero", "vanara", "mace", "Vanara"),
    ("Q19896979", "Mahabharata", "royal_monarch", "warrior", "mukut", "sword", "Mahabharata character"),
    ("RAMAYANA", "Ramayana", "royal_monarch", "warrior", "mukut", "bow", "Ramayana character"),
]

WIKI_CATEGORIES: list[tuple[str, str, str, str, str, str, str]] = [
    ("Category:Hindu_goddesses", "Devi", "deity_cosmic", "deity", "mukut", "lotus", "Hindu goddess"),
    ("Category:Asuras", "Asura", "asura_giant", "demon_king", "horns", "mace", "Asura"),
    ("Category:Vanaras", "Ramayana", "royal_monarch", "hero", "vanara", "mace", "Vanara"),
    ("Category:Nagas", "Naga", "serpent_naga", "serpent", "none", "none", "Naga"),
    ("Category:Vedic_deities", "Vedas", "deity_cosmic", "deity", "mukut", "lotus", "Vedic deity"),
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
    r"chinese folk|japanese folk|shinto|korean|greek myth|norse myth|egyptian myth|buddhism|buddhist|"
    r"legendary place|fictional location|ape-like creature|cryptid|bigfoot|himalayan folklore)\b",
    re.IGNORECASE,
)
_HINDU_CONTEXT_RE = re.compile(
    r"\b(hindu|vedic|puran|sanskrit|mahabharata|ramayana|shiva|vishnu|brahma|devi|krishna|rama|"
    r"hanuman|shani|indra|surya|asura|daitya|danava|rakshasa|vanara|naga|apsara|gandharva|rishi|"
    r"sage|goddess|deity|god of|goddess of|consort of|son of|daughter of|epic)\b",
    re.IGNORECASE,
)
_FEMALE_HINT_RE = re.compile(r"\b(goddess|devi|mother|queen|princess|wife|daughter|apsara|female|consort|woman)\b", re.IGNORECASE)

_PALETTES = {
    "deity_cosmic": ([198, 146, 106], [176, 46, 56], [244, 198, 78]),
    "asura_giant": ([108, 72, 78], [52, 26, 36], [218, 158, 54]),
    "ascetic_sage": ([198, 146, 104], [224, 134, 48], [246, 232, 198]),
    "woman_grace": ([218, 168, 126], [186, 52, 68], [248, 208, 86]),
    "royal_monarch": ([198, 142, 98], [46, 94, 138], [242, 194, 72]),
    "serpent_naga": ([68, 118, 92], [42, 92, 74], [236, 186, 68]),
}


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9\u0900-\u097f]+", "", (text or "").lower())


def _get_json(url: str, accept: str = "application/json") -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": accept})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _fetch_wikidata(qid: str, limit: int = 80) -> list[dict[str, str]]:
    pattern = "?item wdt:P1441 wd:Q37293 ." if qid == "RAMAYANA" else f"?item wdt:P31 wd:{qid} ."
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
    url = SPARQL_ENDPOINT + "?" + urllib.parse.urlencode({"query": query, "format": "json"})
    rows = _get_json(url, accept="application/sparql-results+json").get("results", {}).get("bindings", [])
    out = []
    for r in rows:
        item_uri = r["item"]["value"]
        hi_raw = re.sub(r"\s*\([^)]*\)\s*", " ", r.get("hiLabel", {}).get("value", "")).strip()
        hi = re.sub(r"\s+", " ", hi_raw) if re.search(r"[\u0900-\u097f]", hi_raw) else ""
        out.append({
            "provider": "Wikidata",
            "id": item_uri.rsplit("/", 1)[-1],
            "name": r["itemLabel"]["value"].strip(),
            "desc": r.get("itemDescription", {}).get("value", "").strip(),
            "hi": hi,
            "url": r["enwiki"]["value"].strip(),
        })
    return out


def _fetch_wikipedia_category(category: str, limit: int = 40) -> list[dict[str, str]]:
    params = {
        "action": "query", "list": "categorymembers", "cmtitle": category,
        "cmtype": "page", "cmlimit": str(limit), "format": "json",
    }
    url = ENWIKI_API + "?" + urllib.parse.urlencode(params)
    members = _get_json(url).get("query", {}).get("categorymembers", [])
    out = []
    for m in members:
        title = m.get("title", "").strip()
        if not title or ":" in title:
            continue
        out.append({
            "provider": "Wikipedia",
            "id": category,
            "name": title,
            "desc": "",
            "hi": "",
            "url": f"https://en.wikipedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}",
        })
    return out


def _hydrate_wiki_summary(cand: dict[str, str]) -> bool:
    """Fetch Wikipedia REST extract for category hits lacking a description."""
    if cand["desc"]:
        return True
    try:
        slug = urllib.parse.quote(cand["name"].replace(" ", "_"))
        data = _get_json(ENWIKI_SUMMARY + slug)
        desc = (data.get("description") or data.get("extract") or "").strip()
        cand["desc"] = re.sub(r"\s+", " ", desc)[:220]
        return bool(cand["desc"])
    except Exception:
        return False


def _is_good_candidate(name: str, desc: str) -> bool:
    if not name or len(name) < 3 or len(name) > 36 or len(name.split()) > 3:
        return False
    if not re.fullmatch(r"[A-Za-z][A-Za-z '\-]+", name):
        return False
    if _BAD_LABEL_RE.search(name):
        return False
    if desc and (_BAD_DESC_RE.search(desc) or not re.search(r"[A-Za-z]", desc) or not _HINDU_CONTEXT_RE.search(desc)):
        return False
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
    if is_female and archetype not in ("deity_cosmic", "woman_grace", "asura_giant", "serpent_naga"):
        archetype = "woman_grace"
        headgear = "veil"
        prop = "lotus"
        if role in ("warrior", "king", "hero"):
            role = "queen"
    skin, robe, trim = _PALETTES.get(archetype, _PALETTES["royal_monarch"])
    digest = hashlib.sha256(cand["name"].encode("utf-8")).digest()
    robe_v = [max(24, min(235, robe[i] + (digest[i] % 33) - 16)) for i in range(3)]
    src = f"{cand['provider']} ({cand['id']}) / {cand['url']}"
    rec = {
        "name": cand["name"],
        "tradition": "Devi" if (is_female and kind_label in ("Hindu deity", "Hindu goddess")) else tradition,
        "archetype": archetype,
        "role": role,
        "species": "serpent" if archetype == "serpent_naga" else "human",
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
            "distinctive_features": desc or f"Attested {kind_label} indexed via {cand['provider']}.",
            "mount": "",
            "source": src,
            "appearance_source": "race_fallback",
            "fallback_description": "",
        },
        "bio": desc,
        "deeds": [],
        "name_hi": cand["hi"],
        "aliases": [],
        "pronunciation": "",
    }
    race = _infer_race(rec)
    rec["race"] = race
    rec["yuga"] = _infer_yuga(rec)
    rec["realm"] = _infer_realm(rec, race)
    rec["appearance"]["fallback_description"] = RACE_VISUAL_FALLBACKS.get(race, "")
    return rec


def _write_report(path: Path, proposed: list[dict[str, Any]]) -> None:
    lines = [
        "### Weekly Multi-Source Character Discovery (Review Before Merge)",
        "",
        f"Found **{len(proposed)}** unique attested candidates across **Wikidata SPARQL** and **Wikipedia Categories** (all marked `tradition_default` / `race_fallback` until hand-audited).",
        "",
        "| Name | Devanagari | Yuga | Race | Realm | Tradition | Source |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for c in proposed:
        src = c["appearance"]["source"].replace("|", "/")
        lines.append(
            f"| **{c['name']}** | {c.get('name_hi') or '—'} | {c['yuga']} | {c['race']} | "
            f"{c['realm']} | {c['tradition']} | {src} |"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Multi-source discovery via Wikidata + Wikipedia categories.")
    parser.add_argument("--limit", type=int, default=25, help="Max new characters to propose per run.")
    parser.add_argument("--dry-run", action="store_true", help="Print proposed candidates without modifying JSON.")
    parser.add_argument("--report-path", type=str, default="", help="Optional Markdown report path for PR body.")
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
    sources: list[tuple[str, str, str, str, str, str, str, str]] = [
        *[("wikidata", *q) for q in CLASS_QUERIES],
        *[("wikipedia", *q) for q in WIKI_CATEGORIES],
    ]
    per_source_cap = max(2, (args.limit + len(sources) - 1) // len(sources))

    for kind, key, trad, arch, role, hg, prop, label in sources:
        if len(proposed) >= args.limit:
            break
        try:
            rows = _fetch_wikidata(key, limit=80) if kind == "wikidata" else _fetch_wikipedia_category(key, limit=40)
        except Exception as exc:
            print(f"[warn] {kind} fetch failed for {key}: {exc}", file=sys.stderr)
            continue
        added_here = 0
        for cand in rows:
            if len(proposed) >= args.limit or added_here >= per_source_cap:
                break
            cand["name"] = re.sub(r"\s+", " ", cand["name"]).strip()
            if not _is_good_candidate(cand["name"], cand["desc"]):
                continue
            nk = _norm(cand["name"])
            if not nk or nk in seen_norm:
                continue
            if cand["hi"] and _norm(cand["hi"]) in seen_norm:
                continue
            if kind == "wikipedia":
                if not _hydrate_wiki_summary(cand):
                    continue
                if not _is_good_candidate(cand["name"], cand["desc"]):
                    continue
            elif not cand["desc"] or len(cand["desc"]) < 4:
                continue
            seen_norm.add(nk)
            if cand["hi"]:
                seen_norm.add(_norm(cand["hi"]))
            proposed.append(_build_entry(cand, trad, arch, role, hg, prop, label))
            added_here += 1

    if args.report_path:
        _write_report(Path(args.report_path), proposed)

    if args.dry_run:
        print(f"[dry-run] Would add {len(proposed)} new characters across Wikidata + Wikipedia:")
        for c in proposed:
            print(
                f"  + {c['name']:22} | {c['yuga']:14} | {c['race']:11} | "
                f"{c['realm']:11} | {c['appearance']['source'].split(' / ')[0]}"
            )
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
    print(f"Added {len(proposed)} new candidates (total={len(chars)}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
