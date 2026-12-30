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

    print(f"OK: {len(data['characters'])} characters, {len(data['relations'])} relations, 0 schema errors, 0 dangling edges.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
