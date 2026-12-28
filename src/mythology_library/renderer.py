"""Optional Pillow sprite renderer for `mythology_library` (`mythology_library.renderer`).

Exports crisp transparent RGBA PNG sprites ready to composite inside FFmpeg,
Remotion, Blender, Canva, Unity, Godot, or any external animated reel tool.
"""

from __future__ import annotations

from pathlib import Path
from typing import Union

from mythology_library.catalog import CharacterRecord, get_character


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
    """Render a character as a clean RGBA sprite PNG (requires `Pillow` & Quixie renderer on path).

    Returns the saved `Path` if `out_path` is provided, otherwise raw PNG bytes.
    """
    try:
        from PIL import Image, ImageDraw
    except ImportError as exc:
        raise ImportError(
            "Pillow is required for sprite rendering. Install via: "
            "pip install 'hindu-mythology-characters[render]'"
        ) from exc

    rec = get_character(character) if isinstance(character, str) else character
    if rec is None:
        raise ValueError(f"Character not found: {character!r}")

    # Reuse Quixie's canonical archetype painter if available on PYTHONPATH
    try:
        from pipeline.character_archetypes import draw_archetype_character
        from pipeline.character_factory import _make_sheet
    except ImportError as exc:
        raise ImportError(
            "Sprite rendering requires Quixie's `pipeline` package on PYTHONPATH "
            "(or use the REST endpoint GET /api/characters/{name}/sprite.png)."
        ) from exc

    spec = rec.to_dict()
    sheet = _make_sheet(spec, facing=facing)

    # Render onto a full 1080x1080 canvas then center-crop/resize cleanly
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

    import io
    buf = io.BytesIO()
    out.save(buf, format="PNG")
    return buf.getvalue()
