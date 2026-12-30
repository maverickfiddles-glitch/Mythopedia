"""Public API for `mythology_library` — Hindu mythology & Puranas character catalog.

Zero mandatory runtime dependencies for querying/searching/exporting.
Install optional sprite rendering with: `pip install "hindu-mythology-characters[render]"`
"""

import re
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _pkg_version
from pathlib import Path

from mythology_library.catalog import (
    CharacterRecord,
    export_catalog,
    get_character,
    list_characters,
    resolve_cast,
    search_characters,
    stats,
)
from mythology_library.graph import (
    export_tree_mermaid,
    find_connection,
    get_family_tree,
    get_relations,
    tree_stats,
)
from mythology_library.html_tree import build_tree_html
from mythology_library.reels import get_episode_bundle, get_prompt
from mythology_library.renderer import render_character_png


def _resolve_version() -> str:
    pyp = Path(__file__).resolve().parents[2] / "pyproject.toml"
    if pyp.is_file():
        m = re.search(r'^version\s*=\s*"([^"]+)"', pyp.read_text(encoding="utf-8"), re.MULTILINE)
        if m:
            return m.group(1)
    try:
        return _pkg_version("hindu-mythology-characters")
    except PackageNotFoundError:
        return "0.0.0"


__version__ = _resolve_version()
__all__ = [
    "CharacterRecord",
    "__version__",
    "build_tree_html",
    "export_catalog",
    "export_tree_mermaid",
    "find_connection",
    "get_character",
    "get_episode_bundle",
    "get_family_tree",
    "get_prompt",
    "get_relations",
    "list_characters",
    "render_character_png",
    "resolve_cast",
    "search_characters",
    "stats",
    "tree_stats",
]
