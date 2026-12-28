"""Public API for `mythology_library` — Hindu mythology & Puranas character catalog.

Zero mandatory runtime dependencies for querying/searching/exporting.
Install optional sprite rendering with: `pip install "hindu-mythology-characters[render]"`
"""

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

__version__ = "0.8.0"
__all__ = [
    "CharacterRecord",
    "get_character",
    "list_characters",
    "search_characters",
    "resolve_cast",
    "render_character_png",
    "export_catalog",
    "stats",
    "get_relations",
    "get_family_tree",
    "find_connection",
    "export_tree_mermaid",
    "tree_stats",
    "get_prompt",
    "get_episode_bundle",
    "build_tree_html",
    "__version__",
]
