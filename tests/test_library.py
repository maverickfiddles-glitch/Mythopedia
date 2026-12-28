"""Standalone test suite for `hindu-mythology-characters` (zero Quixie dependency)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

SRC = str(Path(__file__).resolve().parent.parent / "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

import mythology_library as ml  # noqa: E402
from mythology_library.__main__ import main as cli_main  # noqa: E402


def test_catalog_stats_and_fields() -> None:
    st = ml.stats()
    assert st["total"] == 1728
    assert st["scripture_verified"] >= 70
    assert st["with_deeds"] >= 50
    assert len(st["archetypes"]) == 13
    assert len(st["traditions"]) == 12


def test_get_search_filter_and_resolve() -> None:
    h = ml.get_character("Hayagriva")
    assert h is not None and h.headgear == "horse"
    assert "horse-headed" in h.visual_description.lower()
    assert h.deeds and h.source

    assert any(c.name == "Gajanana" for c in ml.search_characters("elephant", verified_only=True))
    assert len(ml.list_characters(tradition="Devi", archetype="deity_cosmic", limit=5)) == 5
    cast = ml.resolve_cast("Mahabali & Vamana", "King Mahabali welcomed Vamana.")
    assert [c.name for c in cast] == ["Mahabali", "Vamana"]


def test_relationship_tree_and_shortest_paths() -> None:
    ts = ml.tree_stats()
    assert ts["total_edges"] >= 260
    assert ts["linked_characters"] >= 200

    tree = ml.get_family_tree("Shiva", depth=2)
    assert tree["root"] == "Shiva"
    assert {"Gajanana", "Kartikeya", "Nandi", "Devasena"}.issubset(set(tree["nodes"]))

    assert ml.find_connection("Abhimanyu", "Krishna")["hops"] == 2
    assert ml.find_connection("Lava", "Vishnu")["hops"] == 2
    assert ml.find_connection("Mahabali", "Kashyapa")["hops"] == 2
    assert ml.find_connection("Barbarika", "Vayu")["hops"] == 3
    assert ml.find_connection("Jatayu", "Daksha")["hops"] == 3


def test_mermaid_exports_and_exports(tmp_path: Path) -> None:
    mmd = ml.export_tree_mermaid("Shiva", depth=1)
    assert mmd.startswith("flowchart TD") and "Gajanana" in mmd

    j_out = ml.export_catalog(tmp_path / "chars.json", fmt="json", verified_only=True)
    assert json.loads(j_out.read_text(encoding="utf-8"))["count"] >= 70
    jl_out = ml.export_catalog(tmp_path / "chars.jsonl", fmt="jsonl", verified_only=True)
    assert len(jl_out.read_text(encoding="utf-8").strip().splitlines()) >= 70
    csv_out = ml.export_catalog(tmp_path / "chars.csv", fmt="csv", verified_only=True)
    assert "visual_description" in csv_out.read_text(encoding="utf-8").splitlines()[0]


def test_cli_commands(capsys) -> None:
    assert cli_main(["stats"]) == 0
    assert json.loads(capsys.readouterr().out)["total"] == 1728

    assert cli_main(["path", "Abhimanyu", "Krishna"]) == 0
    assert json.loads(capsys.readouterr().out)["hops"] == 2

    assert cli_main(["tree", "Arjuna", "--depth", "1", "--mermaid"]) == 0
    assert "flowchart TD" in capsys.readouterr().out

    assert cli_main(["relations", "Mahabali"]) == 0
    assert any(r["to"] == "Shukracharya" for r in json.loads(capsys.readouterr().out))
