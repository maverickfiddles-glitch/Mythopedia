"""Core read-only query, search, alias-aware cast resolution & export API (`mythology_library.catalog`)."""

from __future__ import annotations

import csv
import json
import re
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any

_BUNDLED_DATA = Path(__file__).resolve().parent / "data" / "mythology_characters.json"
_REPO_DATA = Path(__file__).resolve().parents[3] / "pipeline" / "data" / "mythology_characters_1000.json"


@dataclass(frozen=True)
class CharacterRecord:
    """Structured character profile including appearance, info, deeds, aliases & source."""
    name: str
    tradition: str
    archetype: str
    role: str
    species: str
    is_female: bool
    arms: int
    headgear: str
    prop: str
    facial: str
    expression: str
    hair_style: str
    has_cape: bool
    pose: str
    scale: float
    skin: tuple[int, int, int]
    robe: tuple[int, int, int]
    trim: tuple[int, int, int]
    verified_iconography: str = "tradition_default"
    attire_desc: str = ""
    distinctive_features: str = ""
    mount: str = ""
    source: str = ""
    bio: str = ""
    deeds: tuple[str, ...] = field(default_factory=tuple)
    name_hi: str = ""
    name_iast: str = ""
    aliases: tuple[str, ...] = field(default_factory=tuple)
    pronunciation: str = ""
    yuga: str = "Multiple Yugas"
    race: str = "Manava"
    realm: str = "Martyaloka"
    appearance_source: str = "race_fallback"
    fallback_description: str = ""
    weapons: tuple[str, ...] = field(default_factory=tuple)
    boons: tuple[str, ...] = field(default_factory=tuple)
    curses: tuple[str, ...] = field(default_factory=tuple)
    festivals: tuple[str, ...] = field(default_factory=tuple)
    symbolism: str = ""
    reference_url: str = ""
    entity_type: str = "character"

    @property
    def visual_description(self) -> str:
        """Ready-to-use visual description prompt for animated reel generators.

        Uses scripture-verified attire/features when available; automatically falls
        back to the character's respectful race-based iconographic description when
        individual scripture details are not yet curated.
        """
        parts = [self.name]
        if self.race and self.race != "Manava":
            parts.append(self.race)
        if self.is_female:
            parts.append("female")
        if self.arms >= 4:
            parts.append(f"{self.arms}-armed")
        if self.species != "human":
            parts.append(self.species)
        if self.appearance_source == "race_fallback" and self.fallback_description:
            parts.append(self.fallback_description)
        else:
            if self.distinctive_features:
                parts.append(self.distinctive_features)
            if self.attire_desc:
                parts.append(self.attire_desc)
            if not (self.distinctive_features or self.attire_desc) and self.fallback_description:
                parts.append(self.fallback_description)
        if self.mount:
            parts.append(f"mount: {self.mount}")
        return "; ".join(p for p in parts if p)

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["skin"] = list(self.skin)
        d["robe"] = list(self.robe)
        d["trim"] = list(self.trim)
        d["deeds"] = list(self.deeds)
        d["aliases"] = list(self.aliases)
        d["weapons"] = list(self.weapons)
        d["boons"] = list(self.boons)
        d["curses"] = list(self.curses)
        d["festivals"] = list(self.festivals)
        d["visual_description"] = self.visual_description
        return d


def _data_path() -> Path:
    if _BUNDLED_DATA.is_file():
        return _BUNDLED_DATA
    if _REPO_DATA.is_file():
        return _REPO_DATA
    raise FileNotFoundError(f"Character catalog JSON not found at {_BUNDLED_DATA} or {_REPO_DATA}")


@lru_cache(maxsize=1)
def _load_records() -> tuple[CharacterRecord, ...]:
    raw = json.loads(_data_path().read_text(encoding="utf-8"))
    fallbacks: dict[str, str] = raw.get("race_visual_fallbacks") or {}
    out: list[CharacterRecord] = []
    for e in raw.get("characters", []):
        app = e.get("appearance") or {}
        race = str(e.get("race", "Manava"))
        out.append(
            CharacterRecord(
                name=str(e["name"]),
                tradition=str(e.get("tradition", "")),
                archetype=str(e.get("archetype", "royal_monarch")),
                role=str(e.get("role", "")),
                species=str(e.get("species", "human")),
                is_female=bool(e.get("is_female", False)),
                arms=int(e.get("arms", 2)),
                headgear=str(e.get("headgear", "none")),
                prop=str(e.get("prop", "none")),
                facial=str(e.get("facial", "serene")),
                expression=str(e.get("expression", "serene")),
                hair_style=str(e.get("hair_style", "short")),
                has_cape=bool(e.get("has_cape", False)),
                pose=str(e.get("pose", "stand")),
                scale=float(e.get("scale", 1.0)),
                skin=tuple(int(c) for c in e["skin"]),
                robe=tuple(int(c) for c in e["robe"]),
                trim=tuple(int(c) for c in e["trim"]),
                verified_iconography=str(e.get("verified_iconography", "tradition_default")),
                attire_desc=str(app.get("attire_desc", "")),
                distinctive_features=str(app.get("distinctive_features", "")),
                mount=str(app.get("mount", "")),
                source=str(app.get("source", "")),
                bio=str(e.get("bio", "")),
                deeds=tuple(str(x) for x in (e.get("deeds") or ())),
                name_hi=str(e.get("name_hi", "")),
                name_iast=str(e.get("name_iast", "")),
                aliases=tuple(str(x) for x in (e.get("aliases") or ())),
                pronunciation=str(e.get("pronunciation", "")),
                yuga=str(e.get("yuga", "Multiple Yugas")),
                race=str(e.get("race", "Manava")),
                realm=str(e.get("realm", "Martyaloka")),
                appearance_source=str(app.get("appearance_source", "race_fallback")),
                fallback_description=str(app.get("fallback_description") or fallbacks.get(race, "")),
                weapons=tuple(str(x) for x in (e.get("weapons") or ())),
                boons=tuple(str(x) for x in (e.get("boons") or ())),
                curses=tuple(str(x) for x in (e.get("curses") or ())),
                festivals=tuple(str(x) for x in (e.get("festivals") or ())),
                symbolism=str(e.get("symbolism", "")),
                reference_url=str(e.get("reference_url", "")),
                entity_type=str(e.get("entity_type", "character")),
            )
        )
    return tuple(out)


@lru_cache(maxsize=1)
def _index_by_name() -> dict[str, CharacterRecord]:
    idx: dict[str, CharacterRecord] = {}
    for r in _load_records():
        idx[r.name.lower()] = r
        if r.name_hi:
            idx[r.name_hi] = r
        if r.name_iast:
            idx.setdefault(r.name_iast.lower(), r)
        for al in r.aliases:
            idx.setdefault(al.lower(), r)
    return idx


def get_character(name: str) -> CharacterRecord | None:
    """Lookup a character by canonical name, alias, or Devanagari name (case-insensitive)."""
    if not name:
        return None
    key = name.strip()
    idx = _index_by_name()
    return idx.get(key.lower()) or idx.get(key)


def list_characters(
    *,
    tradition: str | None = None,
    archetype: str | None = None,
    species: str | None = None,
    yuga: str | None = None,
    race: str | None = None,
    realm: str | None = None,
    is_female: bool | None = None,
    verified_only: bool = False,
    limit: int | None = None,
    offset: int = 0,
) -> list[CharacterRecord]:
    """Filter and paginate characters by tradition, yuga, race, realm, archetype, or species."""
    recs = _load_records()
    out: list[CharacterRecord] = []
    trad_l = tradition.lower() if tradition else None
    arch_l = archetype.lower() if archetype else None
    sp_l = species.lower() if species else None
    yuga_l = yuga.lower() if yuga else None
    race_l = race.lower() if race else None
    realm_l = realm.lower() if realm else None
    for r in recs:
        if trad_l and r.tradition.lower() != trad_l:
            continue
        if arch_l and r.archetype.lower() != arch_l:
            continue
        if sp_l and r.species.lower() != sp_l:
            continue
        if yuga_l and r.yuga.lower() != yuga_l:
            continue
        if race_l and r.race.lower() != race_l:
            continue
        if realm_l and r.realm.lower() != realm_l:
            continue
        if is_female is not None and r.is_female != is_female:
            continue
        if verified_only and r.verified_iconography != "scripture_verified":
            continue
        out.append(r)
    if offset:
        out = out[offset:]
    if limit is not None:
        out = out[: max(0, limit)]
    return out


def search_characters(query: str, *, verified_only: bool = False, limit: int = 25) -> list[CharacterRecord]:
    """Full-text search across name, aliases, Devanagari, appearance, bio, deeds & source."""
    q = (query or "").strip().lower()
    if not q:
        return list_characters(verified_only=verified_only, limit=limit)
    hits: list[tuple[int, CharacterRecord]] = []
    for r in _load_records():
        if verified_only and r.verified_iconography != "scripture_verified":
            continue
        name_l = r.name.lower()
        hay = " ".join((
            name_l, r.name_hi, r.name_iast, " ".join(r.aliases), r.tradition, r.yuga, r.race, r.realm,
            r.archetype, r.role, r.species, r.attire_desc, r.distinctive_features,
            r.fallback_description, r.mount, r.source, r.bio, " ".join(r.deeds),
        )).lower()
        if q in hay:
            score = 0 if name_l == q else (1 if name_l.startswith(q) else (2 if q in name_l else 3))
            hits.append((score, r))
    hits.sort(key=lambda item: (item[0], item[1].name))
    return [r for _, r in hits[: max(0, limit)]]


def resolve_cast(
    story_title: str,
    script: str,
    scene_text: str = "",
    *,
    include_places: bool = False,
    include_mounts: bool = False,
) -> list[CharacterRecord]:
    """Resolve matching `CharacterRecord[]` for any English or Hindi animated reel script.

    By default filters out ``entity_type == "place"`` stubs (e.g. Vaikuntha) and
    ``entity_type == "vahana_beast"`` mounts (e.g. Nandi, Garuda, Airavata, Mushika)
    so downstream cast resolvers never spawn duplicate places or humanoid mounts.
    """
    idx = _index_by_name()
    scene = scene_text or script
    hits: list[CharacterRecord] = []
    seen: set[str] = set()
    skip = {"haha", "huhu", "lava", "havan"}

    def _allowed(rec: CharacterRecord) -> bool:
        if not include_places and rec.entity_type == "place":
            return False
        return include_mounts or rec.entity_type != "vahana_beast"

    def _scan(text: str) -> list[CharacterRecord]:
        toks = re.findall(r"[A-Za-z]+|[\u0900-\u097f]+", text or "")
        found: list[CharacterRecord] = []
        for i in range(len(toks) - 1):
            bg = f"{toks[i].lower()} {toks[i + 1].lower()}"
            rec = idx.get(bg)
            if rec and rec.name not in seen and _allowed(rec):
                found.append(rec)
                seen.add(rec.name)
        for raw_t in toks:
            t = raw_t.lower()
            if t in skip and raw_t[:1].isascii() and not raw_t[0].isupper():
                continue
            rec = idx.get(t) or idx.get(raw_t)
            if rec and rec.name not in seen and _allowed(rec):
                found.append(rec)
                seen.add(rec.name)
        return found

    hits.extend(_scan(story_title))
    hits.extend(_scan(scene))
    if not hits:
        hits.extend(_scan(script))
    return hits[:2]


def stats() -> dict[str, Any]:
    """Summary counts across the catalog including yuga, race, realm & appearance sources."""
    recs = _load_records()
    by_trad: dict[str, int] = {}
    by_arch: dict[str, int] = {}
    by_sp: dict[str, int] = {}
    by_yuga: dict[str, int] = {}
    by_race: dict[str, int] = {}
    by_realm: dict[str, int] = {}
    by_app_src: dict[str, int] = {}
    verified = 0
    with_deeds = 0
    localized = 0
    for r in recs:
        by_trad[r.tradition] = by_trad.get(r.tradition, 0) + 1
        by_arch[r.archetype] = by_arch.get(r.archetype, 0) + 1
        by_sp[r.species] = by_sp.get(r.species, 0) + 1
        by_yuga[r.yuga] = by_yuga.get(r.yuga, 0) + 1
        by_race[r.race] = by_race.get(r.race, 0) + 1
        by_realm[r.realm] = by_realm.get(r.realm, 0) + 1
        by_app_src[r.appearance_source] = by_app_src.get(r.appearance_source, 0) + 1
        if r.verified_iconography == "scripture_verified":
            verified += 1
        if r.deeds:
            with_deeds += 1
        if r.name_hi:
            localized += 1
    return {
        "total": len(recs),
        "scripture_verified": verified,
        "tradition_default": len(recs) - verified,
        "with_deeds": with_deeds,
        "with_devanagari": localized,
        "traditions": dict(sorted(by_trad.items())),
        "yugas": dict(sorted(by_yuga.items())),
        "races": dict(sorted(by_race.items())),
        "realms": dict(sorted(by_realm.items())),
        "appearance_sources": dict(sorted(by_app_src.items())),
        "archetypes": dict(sorted(by_arch.items())),
        "species": dict(sorted(by_sp.items())),
    }


def export_catalog(out_path: str | Path, *, fmt: str = "json", verified_only: bool = False) -> Path:
    """Export catalog to `json`, `jsonl`, or `csv` for external tools, spreadsheets, or LLMs."""
    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    recs = list_characters(verified_only=verified_only)
    if fmt == "json":
        target.write_text(
            json.dumps({"count": len(recs), "characters": [r.to_dict() for r in recs]}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    elif fmt == "jsonl":
        lines = [json.dumps(r.to_dict(), ensure_ascii=False) for r in recs]
        target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    elif fmt == "csv":
        list_cols = ("deeds", "aliases", "weapons", "boons", "curses", "festivals")
        cols = [
            "name", "name_hi", "name_iast", "aliases", "pronunciation", "entity_type",
            "tradition", "yuga", "race", "realm", "archetype", "role", "species",
            "is_female", "arms", "headgear", "prop", "facial", "expression", "hair_style",
            "pose", "scale", "verified_iconography", "appearance_source",
            "visual_description", "mount", "weapons", "boons", "curses", "festivals",
            "symbolism", "source", "reference_url", "bio", "deeds",
        ]
        with target.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            for r in recs:
                row = r.to_dict()
                w.writerow({
                    k: (" | ".join(row[k]) if k in list_cols else row.get(k, ""))
                    for k in cols
                })
    else:
        raise ValueError(f"Unsupported format {fmt!r}; use 'json', 'jsonl', or 'csv'.")
    return target
