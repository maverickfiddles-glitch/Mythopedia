"""Reel-builder helper utilities (`mythology_library.reels`).

Provides one-call visual prompts and structured episode context bundles for
animated reel pipelines (2D scroll cinema, miniature painting, 3D, or AI i2v).
"""

from __future__ import annotations

from typing import Any, Union

from mythology_library.catalog import CharacterRecord, get_character, resolve_cast
from mythology_library.graph import get_relations

_STYLE_PREFIXES = {
    "miniature": "Ornate Indian Pahari/Rajasthani miniature painting, warm antique parchment grain, gold leaf trim, respectful traditional iconography",
    "cinematic": "Dramatic cinematic lighting, volumetric sunbeams, atmospheric chiaroscuro, painterly epic realism, respectful depiction",
    "scroll": "Shadow-puppet illuminated scroll cinema, backlit silhouettes, carved prabhamandala halo, floating serif aesthetic",
    "3d": "Stylized 3D animated character turnaround, clean studio rim lighting, faithful traditional jewelry and attire",
}


def get_prompt(
    character: Union[str, CharacterRecord],
    *,
    style: str = "miniature",
    action: str = "",
) -> str:
    """Generate a respectful, scripture-faithful image/video prompt for `character`."""
    rec = get_character(character) if isinstance(character, str) else character
    if rec is None:
        raise ValueError(f"Character not found: {character!r}")
    prefix = _STYLE_PREFIXES.get(style, _STYLE_PREFIXES["miniature"])
    parts = [prefix, rec.visual_description]
    if action.strip():
        parts.append(f"action: {action.strip()}")
    parts.append("vertical 9:16 portrait composition, no text, no watermarks")
    return ". ".join(p.strip(". ") for p in parts if p) + "."


def _infer_biome_hint(text: str) -> str:
    low = (text or "").lower()
    rules = (
        ("himalaya_snow", ("himalaya", "kailash", "snow", "mountain", "peak")),
        ("ocean_shore", ("ocean", "sea", "lanka", "waves", "shore", "bridge")),
        ("river_ghat", ("river", "ganga", "yamuna", "ghat", "lotus pond")),
        ("battlefield", ("battlefield", "kurukshetra", "war", "battle", "duel")),
        ("camp_night", ("camp", "tent", "midnight", "owl")),
        ("celestial_heaven", ("heaven", "swarga", "vaikuntha", "celestial")),
        ("forest_gurukul", ("gurukul", "archery", "wooden bird", "arrow")),
        ("ashram_sacred", ("ashram", "forest", "hermitage", "sage", "tree")),
        ("royal_courtyard", ("courtyard", "scale", "dove", "palace", "throne")),
    )
    for biome, terms in rules:
        if any(t in low for t in terms):
            return biome
    return "temple_courtyard"


def get_episode_bundle(
    title: str,
    script: str,
    *,
    style: str = "scroll",
) -> dict[str, Any]:
    """Return `{cast, relations_between_cast, biome_hint, prompts, deeds_context}` in one call."""
    cast = resolve_cast(title, script)
    names_set = {c.name.lower() for c in cast}
    rel_between: list[dict[str, str]] = []
    seen_r: set[tuple[str, str, str]] = set()
    for c in cast:
        for r in get_relations(c.name):
            if r["to"].lower() in names_set:
                rk = (r["from"].lower(), r["relation"], r["to"].lower())
                if rk not in seen_r:
                    seen_r.add(rk)
                    rel_between.append({"from": r["from"], "relation": r["relation"], "to": r["to"], "source": r["source"]})
    return {
        "title": title,
        "biome_hint": _infer_biome_hint(f"{title} {script}"),
        "cast": [c.to_dict() for c in cast],
        "relations_between_cast": rel_between,
        "prompts": {c.name: get_prompt(c, style=style) for c in cast},
        "deeds_context": {c.name: list(c.deeds) for c in cast if c.deeds},
    }
