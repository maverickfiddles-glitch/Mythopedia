"""Standalone test suite for `hindu-mythology-characters` v0.3.0 (zero Quixie dependency)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

SRC = str(Path(__file__).resolve().parent.parent / "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

import mythology_library as ml
from mythology_library.__main__ import main as cli_main


def test_catalog_stats_and_exact_sources() -> None:
    st = ml.stats()
    assert st["total"] >= 1931
    assert st["scripture_verified"] >= 175
    assert st["with_deeds"] >= 145
    assert st["with_devanagari"] >= 280
    assert len(st["archetypes"]) == 13
    assert len(st["traditions"]) == 12
    assert ml.get_character("Vasiṣṭha").name == "Vasishtha"

    for nm in ("Krishna", "Rama", "Shiva", "Mahadev", "Vishnu", "Sita", "Hanuman", "Durga", "Gaja Lakshmi", "Tripura Sundari", "Adi Shankara", "Prahlada", "Nachiketa", "Venkateswara", "Meenakshi", "Annapurna", "Khandoba", "Mushika", "Shyama Dog", "Panasa", "Satabali", "Kevat"):
        assert ml.get_character(nm) is not None, f"Missing figure: {nm}"

    # Verify v0.6.0 yuga / race / realm classification & race-based visual fallback
    assert len(st["yugas"]) >= 5 and len(st["races"]) >= 15
    assert st["appearance_sources"]["race_fallback"] >= 1000
    vanaras = ml.list_characters(yuga="Treta Yuga", race="Vanara")
    assert len(vanaras) >= 15
    vikarna = ml.get_character("Vikarna")
    assert vikarna.yuga == "Dvapara Yuga" and vikarna.race == "Manava" and vikarna.appearance_source == "race_fallback"
    assert "headgear," not in vikarna.visual_description.lower()
    pindaraka = ml.get_character("Pindaraka")
    assert pindaraka.race == "Naga" and "serpent" in pindaraka.visual_description.lower()

    assert "Periya Puranam" in ml.get_character("Thirumoolar").source
    assert "Divya Prabandham" in ml.get_character("Nammalvar").source
    assert "Kashi Khanda" in ml.get_character("Simhamukhi").source
    assert "Astika Parva" in ml.get_character("Pindaraka").source
    assert "Sambhava Parva" in ml.get_character("Vikarna").source
    assert "Matanga Lila" in ml.get_character("Abhramu").source


def test_alias_and_devanagari_lookup() -> None:
    g1 = ml.get_character("Ghosa")
    g2 = ml.get_character("घोषा")
    assert g1 is not None and g2 is not None and g1.name == g2.name == "Ghosha"

    p = ml.get_character("Parshuram")
    assert p is not None and p.name == "Parashurama"

    cast_hi = ml.resolve_cast("हयग्रीव और वराह", "हयग्रीव ने वेदों को बचाया।")
    assert [c.name for c in cast_hi] == ["Hayagriva", "Varaha"]


def test_expanded_relationship_tree_and_paths() -> None:
    ts = ml.tree_stats()
    assert ts["total_edges"] >= 545
    assert ts["linked_characters"] >= 505

    conn = ml.find_connection("Abhimanyu", "Krishna")
    assert conn["hops"] == 2
    assert "narrative" in conn and "Abhimanyu" in conn["narrative"]
    assert conn["path"][0]["description"] and conn["path"][0]["relation_label"]
    han_rels = [r for r in ml.get_relations("Hanuman") if r["to"] == "Rama"]
    assert han_rels and "Sanjivani" in han_rels[0]["description"]
    assert ml.find_connection("Lava", "Vishnu")["hops"] == 2
    assert ml.find_connection("Mahabali", "Kashyapa")["hops"] == 2
    assert ml.find_connection("Barbarika", "Vayu")["hops"] == 3
    assert ml.find_connection("Jatayu", "Daksha")["hops"] == 3
    assert ml.find_connection("Jalasandha", "Gandhari")["hops"] == 2  # Kaurava brother -> Dhritarashtra -> Gandhari
    assert ml.find_connection("Abhramu", "Indra")["hops"] == 2  # Abhramu -> Airavata -> Indra


def test_standalone_sprite_renderer_and_fixes(tmp_path: Path) -> None:
    from PIL import Image

    for nm in ("Hayagriva", "Varaha", "Gajanana", "Mahakali", "Ravana", "Matsya", "Nandi"):
        out = ml.render_character_png(nm, tmp_path / f"{nm.lower()}.png", width=360, height=480)
        im = Image.open(out)
        assert im.mode == "RGBA" and im.size == (360, 480)
        assert im.getpixel((4, 4))[3] == 0
        assert im.getbbox() is not None


def test_reel_helpers_and_interactive_html(tmp_path: Path) -> None:
    pr = ml.get_prompt("Hayagriva", style="cinematic", action="rescuing the sacred Vedas")
    assert "horse-headed" in pr.lower() and "rescuing the sacred vedas" in pr.lower() and "9:16" in pr

    bundle = ml.get_episode_bundle(
        "Mahabali & Vamana",
        "King Mahabali welcomed the short Brahmin boy Vamana inside his courtyard.",
    )
    assert [c["name"] for c in bundle["cast"]] == ["Mahabali", "Vamana"]
    assert bundle["biome_hint"] == "royal_courtyard"
    assert bundle["relations_between_cast"]
    assert "Mahabali" in bundle["prompts"] and "Vamana" in bundle["prompts"]

    html_out = ml.build_tree_html(tmp_path / "tree.html")
    content = html_out.read_text(encoding="utf-8")
    assert "<!doctype html>" in content.lower() and "Hayagriva" in content and "Find Connection" in content
    assert "Yuga Timeline" in content and "Radial Focus" in content and "Export SVG" in content and "Export PNG" in content and "realm-sel" in content
    assert "Script → Cast" in content and "renderCharacterSvg" in content and "theme-btn" in content and "cmd-backdrop" in content and "minimap" in content and "3d-force-graph@1.73.4" in content and "cmp-backdrop" in content and "yuga-bar" in content
    assert ml.stats()["total"] == 1938
    # Confirm zero dangling relation endpoints in raw catalog JSON
    raw_d = json.loads((Path(__file__).resolve().parent.parent / "src" / "mythology_library" / "data" / "mythology_characters.json").read_text(encoding="utf-8"))
    names_l = {c["name"].lower() for c in raw_d["characters"]}
    assert not (({e["from"].lower() for e in raw_d["relations"]} | {e["to"].lower() for e in raw_d["relations"]}) - names_l)
    kr = ml.get_character("Krishna")
    assert "Sudarshana Chakra" in kr.weapons and "Janmashtami" in kr.festivals and kr.reference_url.startswith("https://")


def test_exports_and_cli(capsys, tmp_path: Path) -> None:
    assert cli_main(["stats"]) == 0
    assert json.loads(capsys.readouterr().out)["total"] >= 1931

    assert cli_main(["prompt", "Varaha", "--style", "scroll"]) == 0
    assert "boar-headed" in capsys.readouterr().out.lower()

    assert cli_main(["build-tree-html", "-o", str(tmp_path / "t.html")]) == 0
    assert (tmp_path / "t.html").is_file()

    csv_out = ml.export_catalog(tmp_path / "chars.csv", fmt="csv", verified_only=True)
    header = csv_out.read_text(encoding="utf-8").splitlines()[0]
    for col in ("name_hi", "name_iast", "aliases", "pronunciation", "entity_type", "weapons", "boons", "curses", "festivals", "symbolism", "reference_url"):
        assert col in header, f"Missing CSV column: {col}"


def test_version_sync_and_entity_type_filtering() -> None:
    import re
    pyp = (Path(__file__).resolve().parent.parent / "pyproject.toml").read_text(encoding="utf-8")
    m = re.search(r'^version\s*=\s*"([^"]+)"', pyp, re.MULTILINE)
    assert m and ml.__version__ == m.group(1)

    assert ml.get_character("Vaikuntha").entity_type == "place"
    assert ml.get_character("Nandi").entity_type == "vahana_beast"
    assert ml.get_character("Garuda").entity_type == "vahana_beast"
    assert ml.get_character("Mushika").entity_type == "vahana_beast"
    assert ml.get_character("Vishnu").entity_type == "character"

    # Default resolve_cast filters out place stubs (Vaikuntha) and mount beasts (Nandi)
    cast_v = ml.resolve_cast("Vishnu in Vaikuntha", "Vishnu rests in Vaikuntha.")
    assert [c.name for c in cast_v] == ["Vishnu"]
    cast_n = ml.resolve_cast("Shiva and Nandi", "Shiva rode with Nandi.")
    assert [c.name for c in cast_n] == ["Shiva"]
    cast_with_mount = ml.resolve_cast("Shiva and Nandi", "Shiva rode with Nandi.", include_mounts=True)
    assert [c.name for c in cast_with_mount] == ["Shiva", "Nandi"]

    # Alias collision fixes: deterministic lookup
    assert ml.get_character("Ganesha").name == "Gajanana"
    assert ml.get_character("Ushanas").name == "Shukracharya"
