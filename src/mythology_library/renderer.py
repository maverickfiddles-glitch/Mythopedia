"""100% standalone Pillow sprite renderer for `mythology_library` (`mythology_library.renderer`).

Zero dependency on Quixie — uses the bundled `mythology_library.archetypes` painter
so any external `pip install "hindu-mythology-characters[render]"` user can export
crisp transparent RGBA character sprite PNGs for FFmpeg, Remotion, Blender, Unity,
Godot, Canva, or web apps.
"""

from __future__ import annotations

import io
from dataclasses import dataclass
from pathlib import Path
from typing import Union

from mythology_library.catalog import CharacterRecord, get_character


@dataclass(frozen=True)
class _RenderSheet:
    name: str
    role: str
    skin: tuple[int, int, int, int]
    skin_sh: tuple[int, int, int, int]
    robe: tuple[int, int, int, int]
    robe_sh: tuple[int, int, int, int]
    trim: tuple[int, int, int, int]
    headgear: str
    prop: str
    facial: str
    scale: float
    facing: int
    is_female: bool
    has_cape: bool
    archetype: str
    expression: str
    hair_style: str
    arms: int
    species: str
    pose: str


def _shade(rgb: tuple[int, int, int], factor: float) -> tuple[int, int, int, int]:
    return (max(0, int(rgb[0] * factor)), max(0, int(rgb[1] * factor)), max(0, int(rgb[2] * factor)), 255)


def _record_to_sheet(rec: CharacterRecord, facing: int) -> _RenderSheet:
    return _RenderSheet(
        name=rec.name,
        role=rec.role,
        skin=(*rec.skin, 255),
        skin_sh=_shade(rec.skin, 0.80),
        robe=(*rec.robe, 255),
        robe_sh=_shade(rec.robe, 0.74),
        trim=(*rec.trim, 255),
        headgear=rec.headgear,
        prop=rec.prop,
        facial=rec.facial,
        scale=rec.scale,
        facing=-1 if facing < 0 else 1,
        is_female=rec.is_female,
        has_cape=rec.has_cape,
        archetype=rec.archetype,
        expression=rec.expression,
        hair_style=rec.hair_style,
        arms=rec.arms,
        species=rec.species,
        pose=rec.pose,
    )


def render_character_png(
    character: Union[str, CharacterRecord],
    out_path: str | Path | None = None,
    *,
    width: int = 540,
    height: int = 720,
    facing: int = 1,
    t: float = 0.0,
    transparent: bool = True,
) -> Path | bytes:
    """Render any catalog character as a standalone transparent RGBA PNG sprite."""
    try:
        from PIL import Image, ImageDraw
    except ImportError as exc:
        raise ImportError(
            "Pillow is required for sprite rendering. Install via: "
            "pip install 'hindu-mythology-characters[render]'"
        ) from exc

    from mythology_library.archetypes import draw_archetype_character

    rec = get_character(character) if isinstance(character, str) else character
    if rec is None:
        raise ValueError(f"Character not found: {character!r}")

    sheet = _record_to_sheet(rec, facing=facing)
    canvas = Image.new("RGBA", (1080, 1080), (0, 0, 0, 0) if transparent else (24, 18, 16, 255))
    d = ImageDraw.Draw(canvas, "RGBA")
    draw_archetype_character(d, sheet, 540.0, 900.0, t)
    bbox = canvas.getbbox()
    if bbox:
        pad = 36
        crop = canvas.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(1080, bbox[2] + pad), min(1080, bbox[3] + pad)))
    else:
        crop = canvas
    crop.thumbnail((width, height), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (width, height), (0, 0, 0, 0) if transparent else (24, 18, 16, 255))
    out.paste(crop, ((width - crop.width) // 2, height - crop.height - 20), crop)

    if out_path is not None:
        target = Path(out_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        out.save(target, format="PNG")
        return target

    buf = io.BytesIO()
    out.save(buf, format="PNG")
    return buf.getvalue()
