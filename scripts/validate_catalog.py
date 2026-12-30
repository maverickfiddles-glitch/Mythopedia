"""Validate Mythopedia's catalog JSON schema, enums, RGB triples, and graph integrity."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "src" / "mythology_library" / "data" / "mythology_characters.json"
SCHEMA_PATH = ROOT / "src" / "mythology_library" / "data" / "catalog.schema.json"


def main() -> int:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(data), key=lambda e: list(e.path))
    if errors:
        for err in errors[:20]:
            print(f"SCHEMA ERROR at {list(err.path)}: {err.message}", file=sys.stderr)
        print(f"Total schema errors: {len(errors)}", file=sys.stderr)
        return 1

    names = {c["name"].lower() for c in data["characters"]}
    dangling = sorted(
        {r["from"] for r in data["relations"] if r["from"].lower() not in names}
        | {r["to"] for r in data["relations"] if r["to"].lower() not in names}
    )
    if dangling:
        print(f"DANGLING RELATION ENDPOINTS ({len(dangling)}): {dangling[:10]}", file=sys.stderr)
        return 1

    # Check exact symmetric reverse-duplicate edges (e.g. A rival_of B AND B rival_of A)
    seen_sym: dict[tuple[str, str, str], tuple[str, str, str]] = {}
    sym_dups: list[tuple[tuple[str, str, str], tuple[str, str, str]]] = []
    for r in data["relations"]:
        key = (min(r["from"].lower(), r["to"].lower()), max(r["from"].lower(), r["to"].lower()), r["relation"])
        cur = (r["from"], r["relation"], r["to"])
        if key in seen_sym:
            sym_dups.append((seen_sym[key], cur))
        else:
            seen_sym[key] = cur
    if sym_dups:
        print(f"SYMMETRIC DUPLICATE EDGES ({len(sym_dups)}): {sym_dups[:10]}", file=sys.stderr)
        return 1

    # Verify top-level metadata header counts match actual catalog contents
    expected_headers = {
        "count": len(data["characters"]),
        "scripture_verified_count": sum(1 for c in data["characters"] if c.get("verified_iconography") == "scripture_verified"),
        "with_deeds_count": sum(1 for c in data["characters"] if c.get("deeds")),
        "relation_count": len(data["relations"]),
        "localized_count": sum(1 for c in data["characters"] if c.get("name_hi")),
        "iast_count": sum(1 for c in data["characters"] if c.get("name_iast")),
    }
    for hk, hv in expected_headers.items():
        if hk in data and data[hk] != hv:
            print(f"HEADER COUNT DRIFT: {hk}={data[hk]} != actual={hv}", file=sys.stderr)
            return 1

    realms = {c.get("realm", "").lower() for c in data["characters"] if c.get("realm")}
    untagged_places = [
        c["name"] for c in data["characters"]
        if c["name"].lower() in realms and c.get("entity_type") != "place"
    ]
    if untagged_places:
        print(f"UNTAGGED PLACE STUBS (name == realm): {untagged_places}", file=sys.stderr)
        return 1

    alias_owners: dict[str, set[str]] = {}
    for c in data["characters"]:
        for a in c.get("aliases") or []:
            key = a.strip().lower()
            if key:
                alias_owners.setdefault(key, set()).add(c["name"])
    collisions = {k: sorted(v) for k, v in alias_owners.items() if len(v) > 1}
    if collisions:
        print(f"ALIAS COLLISIONS ({len(collisions)}): {list(collisions.items())[:10]}", file=sys.stderr)
        return 1

    # Check alias-as-primary-name duplicates (one character's alias equals another's primary name)
    by_lower = {c["name"].lower(): c["name"] for c in data["characters"]}
    alias_prim = [
        (c["name"], a, by_lower[a.strip().lower()])
        for c in data["characters"]
        for a in (c.get("aliases") or [])
        if a.strip().lower() in by_lower and by_lower[a.strip().lower()] != c["name"]
    ]
    if alias_prim:
        print(f"ALIAS-AS-PRIMARY DUPLICATES ({len(alias_prim)}): {alias_prim[:10]}", file=sys.stderr)
        return 1

    import re
    sys.path.insert(0, str(ROOT / "src"))
    import mythology_library as ml
    pyp = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    m = re.search(r'^version\s*=\s*"([^"]+)"', pyp, re.MULTILINE)
    if m and ml.__version__ != m.group(1):
        print(f"VERSION DRIFT: __version__={ml.__version__} != pyproject.toml={m.group(1)}", file=sys.stderr)
        return 1

    print(
        f"OK: {len(data['characters'])} characters, {len(data['relations'])} relations, "
        f"0 schema errors, 0 dangling edges, 0 untagged places, 0 alias collisions, "
        f"version={ml.__version__}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
