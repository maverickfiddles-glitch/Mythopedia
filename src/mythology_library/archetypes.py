"""Multi-archetype Indian folk-cinema character painter (`pipeline/character_archetypes.py`).

Replaces the single-body-recolored template with **12 genuinely distinct structural
silhouettes, proportions, poses, expressions, hair styles, and multi-arm deity forms**:
  1. `hero_archer`   — Dynamic lunging archer stance, broad chest, bow aimed forward/up.
  2. `royal_monarch` — Tall regal upright stance, wide cape, jeweled mukut, ornate armor.
  3. `deity_cosmic`  — 4-armed radiant deity (conch/chakra/lotus/trishul/mace) seated/standing on lotus.
  4. `ascetic_sage`  — Serene cross-legged meditating OR gently stooped elder with long beard & jata.
  5. `woman_grace`   — Slender hourglass silhouette, curved flowing saree/pallu, braided hair + flowers.
  6. `child_innocent`— Small (`0.78`) joyful child with big expressive eyes, round cheeks, NO beard.
  7. `elder_woman`   — Shorter slightly stooped wise grandmother with shawl, silver bun & resting staff.
  8. `asura_giant`   — Towering broad muscular demon (`1.24`), curved horns, fangs/tusks, dark palette.
  9. `beast_bird`    — Full feathered soaring/perched bird (Garuda, Jatayu, Swan, Peacock, Dove, Hawk).
  10. `beast_animal` — Full 4-legged animal or hybrid (Lion/Narasimha, Bull/Nandi, Buffalo, Deer, Horse, Dog).
  11. `serpent_naga` — Sinuous coiled multi-hooded cobra/Naga (Vasuki, Sheshnag, Kaliya).
  12. `aquatic`      — Graceful Matsya fish / Kurma tortoise rising over shimmering ripples.
  13. `everyday_role`— Diverse civilian silhouettes (farmer, potter, merchant, monk, traveler, modern).

Every character also carries an explicit `expression` (`smile`, `serene`, `determined`,
`fierce`, `wise`, `joyful`, `grief_blindfold`, `roar`), `hair_style`, `build`, `arms`,
and `species` so no two stories ever look like the same stamped doll!
"""

from __future__ import annotations

import math
from typing import Any

from PIL import ImageDraw

INK = (20, 13, 12, 255)
GOLD_DEEP = (168, 118, 36, 255)
GOLD = (224, 174, 62, 255)
GOLD_HI = (255, 232, 148, 255)
CREAM = (250, 240, 214, 255)
CRIMSON = (146, 28, 38, 255)


def _shade(rgba: tuple[int, int, int, int], factor: float) -> tuple[int, int, int, int]:
    return (
        max(0, min(255, int(rgba[0] * factor))),
        max(0, min(255, int(rgba[1] * factor))),
        max(0, min(255, int(rgba[2] * factor))),
        rgba[3] if len(rgba) > 3 else 255,
    )


def _bez(p0: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float], steps: int = 10) -> list[tuple[float, float]]:
    pts = []
    for i in range(steps + 1):
        u = i / float(steps)
        m = 1.0 - u
        pts.append((
            m * m * p0[0] + 2 * m * u * p1[0] + u * u * p2[0],
            m * m * p0[1] + 2 * m * u * p1[1] + u * u * p2[1],
        ))
    return pts


def _draw_expression(
    d: ImageDraw.ImageDraw,
    hx: float,
    hy: float,
    s: float,
    f: int,
    *,
    expression: str,
    facial: str,
    skin_sh: tuple[int, int, int, int],
    sway: float,
    blink: bool,
    is_female: bool,
    role: str,
) -> None:
    """Varied, alive Indian miniature facial expressions — never one grumpy stamp!"""
    ex = hx + f * 13 * s
    if expression == "grief_blindfold" or facial == "blindfold":
        d.rectangle([hx - 34 * s, hy - 14 * s, hx + 34 * s, hy + 5 * s], fill=CREAM, outline=INK, width=2)
        d.line([(hx - f * 34 * s, hy - 5 * s), (hx - f * 64 * s, hy + 18 * s + sway * 5)], fill=CREAM, width=max(4, int(7 * s)))
    elif blink:
        d.line([(ex - 7 * s, hy - 6 * s), (ex + 7 * s, hy - 6 * s)], fill=INK, width=2)
    else:
        eye_h = 8 * s if expression in ("joyful", "astonished") else 5.5 * s
        d.polygon([(ex - 9 * s, hy - 6 * s), (ex, hy - 6 * s - eye_h), (ex + 9 * s, hy - 6 * s), (ex, hy - 6 * s + eye_h * 0.72)], fill=CREAM, outline=INK)
        d.ellipse([ex - 3.2 * s, hy - 9 * s, ex + 3.2 * s, hy - 2.6 * s], fill=INK)
        d.ellipse([ex + 0.5 * s, hy - 8 * s, ex + 2.4 * s, hy - 6.2 * s], fill=CREAM)
        if expression in ("fierce", "roar"):
            d.line([(ex - 10 * s, hy - 20 * s), (ex + 10 * s, hy - 12 * s)], fill=INK, width=max(3, int(4 * s)))
        elif expression == "determined":
            d.line([(ex - 10 * s, hy - 17 * s), (ex + 10 * s, hy - 14 * s)], fill=INK, width=max(2, int(3 * s)))
        else:
            d.arc([ex - 10 * s, hy - 24 * s, ex + 10 * s, hy - 11 * s], start=195, end=345, fill=INK, width=max(2, int(2.6 * s)))

    # Subtle nose bridge
    d.line([(hx + f * 24 * s, hy - 4 * s), (hx + f * 28 * s, hy + 5 * s), (hx + f * 21 * s, hy + 8 * s)], fill=skin_sh, width=2)

    # Distinct mouths / beards / fangs!
    if facial == "beard_white":
        d.polygon([(hx + f * 3 * s, hy + 8 * s), (hx + f * 36 * s, hy + 28 * s), (hx + f * 6 * s, hy + 74 * s), (hx - f * 15 * s, hy + 36 * s)], fill=CREAM, outline=INK)
    elif facial == "beard_dark":
        d.polygon([(hx + f * 3 * s, hy + 10 * s), (hx + f * 28 * s, hy + 28 * s), (hx + f * 5 * s, hy + 54 * s), (hx - f * 10 * s, hy + 28 * s)], fill=(38, 26, 22, 255))
    elif expression == "roar":
        mx0, mx1 = hx + f * 14 * s - 12 * s, hx + f * 14 * s + 12 * s
        d.ellipse([min(mx0, mx1), hy + 10 * s, max(mx0, mx1), hy + 26 * s], fill=CRIMSON, outline=INK, width=2)
        for tx in (-5, 5):
            d.polygon([(hx + f * 14 * s + tx * s - 3 * s, hy + 12 * s), (hx + f * 14 * s + tx * s, hy + 22 * s), (hx + f * 14 * s + tx * s + 3 * s, hy + 12 * s)], fill=CREAM)
    elif expression in ("smile", "joyful", "serene", "wise"):
        mx0, mx1 = hx + f * 16 * s - 11 * s, hx + f * 16 * s + 11 * s
        # Happy gentle smile arc (downward curve = warm smile in Pillow coords!)
        d.arc([min(mx0, mx1), hy + 10 * s, max(mx0, mx1), hy + 24 * s], start=12, end=168, fill=(138, 42, 42, 255), width=max(2, int(2.6 * s)))
        if facial == "mustache":
            # Curved upturned royal mustache above smile (NOT drooping frown!)
            ux0, ux1 = hx + f * 15 * s - 15 * s, hx + f * 15 * s + 15 * s
            d.arc([min(ux0, ux1), hy + 6 * s, max(ux0, ux1), hy + 17 * s], start=15, end=165, fill=INK, width=max(2, int(3.2 * s)))
    else:
        mx0, mx1 = hx + f * 16 * s - 10 * s, hx + f * 16 * s + 10 * s
        d.line([(mx0, hy + 17 * s), (mx1, hy + 16 * s)], fill=(122, 42, 42, 255), width=max(2, int(2.8 * s)))

    if facial == "tilak" or role in ("deity", "sage", "guru"):
        d.line([(hx + f * 19 * s, hy - 26 * s), (hx + f * 19 * s, hy - 14 * s)], fill=CRIMSON, width=max(2, int(3 * s)))
    elif is_female and expression != "grief_blindfold":
        d.ellipse([hx + f * 19 * s - 3.5 * s, hy - 21 * s, hx + f * 19 * s + 3.5 * s, hy - 14 * s], fill=CRIMSON)


def _draw_hair_and_headgear(
    d: ImageDraw.ImageDraw,
    sheet: Any,
    hx: float,
    hy: float,
    s: float,
    f: int,
    *,
    silhouette: bool = False,
) -> None:
    hg = sheet.headgear
    hs = getattr(sheet, "hair_style", "short")
    skin = INK if silhouette else sheet.skin
    trim = GOLD_DEEP if silhouette else sheet.trim
    robe = (24, 16, 18, 255) if silhouette else sheet.robe
    hair_col = CREAM if hs == "silver_bun" or sheet.facial == "beard_white" else (30, 20, 18, 255)

    # Back hair styles (genuinely varied silhouettes — skip behind animal heads!)
    if hg in ("elephant", "horse", "boar"):
        pass
    elif hs == "long_flowing":
        d.polygon([(hx - f * 30 * s, hy - 18 * s), (hx - f * 58 * s, hy + 72 * s), (hx - f * 12 * s, hy + 84 * s), (hx - f * 10 * s, hy + 10 * s)], fill=hair_col, outline=INK)
    elif hs == "braid_flowers":
        braid = _bez((hx - f * 24 * s, hy + 2 * s), (hx - f * 52 * s, hy + 52 * s), (hx - f * 38 * s, hy + 106 * s), 10)
        d.line(braid, fill=hair_col, width=max(6, int(14 * s)), joint="curve")
        for bi in (2, 5, 8):
            bx, by = braid[bi]
            d.ellipse([bx - 5 * s, by - 5 * s, bx + 5 * s, by + 5 * s], fill=CREAM, outline=GOLD, width=1)
    elif hs in ("bun", "silver_bun"):
        d.ellipse([hx - f * 40 * s - 16 * s, hy - 18 * s, hx - f * 40 * s + 16 * s, hy + 18 * s], fill=hair_col, outline=INK, width=2)
    elif hs == "curly_youth":
        for ox, oy in ((-26, -24), (-10, -34), (10, -32), (-32, -6)):
            d.ellipse([hx + ox * s - 13 * s, hy + oy * s - 13 * s, hx + ox * s + 13 * s, hy + oy * s + 13 * s], fill=hair_col, outline=INK, width=2)

    # Headgear silhouettes
    if hg == "mukut":
        for ti, poly in enumerate((
            [(-40, -22), (40, -22), (32, -50), (-32, -50)],
            [(-28, -50), (28, -50), (19, -78), (-19, -78)],
            [(-13, -78), (13, -78), (0, -110)],
        )):
            d.polygon([(hx + x * s, hy + y * s) for x, y in poly], fill=GOLD if ti % 2 == 0 else GOLD_HI, outline=INK)
        d.ellipse([hx - 6 * s, hy - 42 * s, hx + 6 * s, hy - 30 * s], fill=CRIMSON, outline=GOLD_HI, width=1)
        if sheet.name == "Krishna" and not silhouette:
            fx, fy = hx - f * 18 * s, hy - 110 * s
            d.line([(hx - f * 6 * s, hy - 68 * s), (fx, fy)], fill=(42, 128, 92, 255), width=max(3, int(6 * s)))
            d.ellipse([fx - 12 * s, fy - 16 * s, fx + 12 * s, fy + 10 * s], fill=(38, 126, 152, 255), outline=GOLD_HI, width=2)
            d.ellipse([fx - 5 * s, fy - 9 * s, fx + 5 * s, fy + 2 * s], fill=(24, 34, 88, 255))
    elif hg == "horns":
        # Fierce curved asura horns + spiked dark crown
        for side in (-1, 1):
            hp = _bez((hx + side * 24 * s, hy - 22 * s), (hx + side * 66 * s, hy - 46 * s), (hx + side * 46 * s, hy - 94 * s), 8)
            d.line(hp, fill=INK, width=max(6, int(13 * s)), joint="curve")
            d.line(hp, fill=(236, 224, 198, 255), width=max(4, int(8 * s)), joint="curve")
        d.polygon([(hx - 32 * s, hy - 22 * s), (hx + 32 * s, hy - 22 * s), (hx + 20 * s, hy - 58 * s), (hx, hy - 74 * s), (hx - 20 * s, hy - 58 * s)], fill=GOLD_DEEP, outline=INK)
    elif hg == "helm":
        d.polygon([(hx - 38 * s, hy - 14 * s), (hx + 38 * s, hy - 14 * s), (hx + 24 * s, hy - 54 * s), (hx, hy - 86 * s), (hx - 24 * s, hy - 54 * s)], fill=GOLD, outline=INK)
        d.polygon([(hx - f * 6 * s, hy - 74 * s), (hx - f * 40 * s, hy - 98 * s), (hx - f * 24 * s, hy - 58 * s)], fill=CRIMSON, outline=INK)
    elif hg == "jata":
        j_col = CREAM if sheet.facial == "beard_white" else (34, 24, 20, 255)
        d.ellipse([hx - 32 * s, hy - 74 * s, hx + 32 * s, hy - 20 * s], fill=j_col, outline=GOLD_DEEP, width=2)
        if sheet.name == "Shiva":
            cx0, cx1 = hx + f * 24 * s - 18 * s, hx + f * 24 * s + 18 * s
            d.arc([min(cx0, cx1), hy - 74 * s, max(cx0, cx1), hy - 38 * s], start=110, end=310, fill=CREAM, width=5)
    elif hg == "turban":
        d.ellipse([hx - 40 * s, hy - 54 * s, hx + 40 * s, hy - 8 * s], fill=trim, outline=INK, width=3)
        d.arc([hx - 32 * s, hy - 44 * s, hx + 32 * s, hy - 16 * s], start=190, end=350, fill=GOLD_HI, width=3)
    elif hg == "shikha":
        d.chord([hx - 34 * s, hy - 36 * s, hx + 34 * s, hy + 14 * s], start=165, end=335, fill=INK)
        d.ellipse([hx - f * 30 * s - 10 * s, hy - 52 * s, hx - f * 30 * s + 10 * s, hy - 30 * s], fill=INK)
    elif hg == "veil":
        d.arc([hx - 40 * s, hy - 42 * s, hx + 40 * s, hy + 34 * s], start=150, end=30, fill=robe, width=max(7, int(12 * s)))
        d.arc([hx - 40 * s, hy - 42 * s, hx + 40 * s, hy + 34 * s], start=150, end=30, fill=GOLD_HI, width=2)
    elif hg == "ten_crown":
        for ox, oy, hr in ((-38, -2, 11), (-23, -3, 13), (23, -3, 13), (38, -2, 11)):
            d.ellipse([hx + (ox - hr) * s, hy + (oy - hr) * s, hx + (ox + hr) * s, hy + (oy + hr) * s], fill=_shade(skin, 0.86), outline=INK, width=2)
        for ox in (-36, -22, -11, 0, 11, 22, 36):
            th = 84 if ox == 0 else (72 if abs(ox) == 11 else (60 if abs(ox) == 22 else 48))
            d.polygon([(hx + (ox - 7) * s, hy - 24 * s), (hx + ox * s, hy - th * s), (hx + (ox + 7) * s, hy - 24 * s)], fill=GOLD, outline=INK)
        d.rounded_rectangle([hx - 36 * s, hy - 30 * s, hx + 36 * s, hy - 20 * s], radius=4, fill=GOLD_HI, outline=INK, width=2)
    elif hg == "elephant":
        d.ellipse([hx - 60 * s, hy - 32 * s, hx - 16 * s, hy + 30 * s], fill=skin, outline=INK, width=3)
        d.ellipse([hx + 16 * s, hy - 32 * s, hx + 60 * s, hy + 30 * s], fill=skin, outline=INK, width=3)
        d.ellipse([hx - 30 * s, hy - 30 * s, hx + 30 * s, hy + 28 * s], fill=skin, outline=INK, width=3)
        # Small curved tusks behind trunk base
        for side in (-1, 1):
            tx = hx + side * 14 * s
            d.polygon([(tx - 4 * s, hy + 10 * s), (tx + side * 10 * s, hy + 26 * s), (tx + 2 * s, hy + 14 * s)], fill=CREAM, outline=INK)
        trunk = _bez((hx + f * 2 * s, hy + 2 * s), (hx + f * 26 * s, hy + 40 * s), (hx + f * 40 * s, hy + 20 * s), 10)
        d.line(trunk, fill=INK, width=int(24 * s), joint="curve")
        d.line(trunk, fill=skin, width=int(16 * s), joint="curve")
        if not silhouette:
            d.ellipse([hx + f * 12 * s - 4 * s, hy - 12 * s, hx + f * 12 * s + 4 * s, hy - 4 * s], fill=INK)
            d.line([(hx, hy - 26 * s), (hx, hy - 14 * s)], fill=CRIMSON, width=max(2, int(3 * s)))
        d.polygon([(hx - 30 * s, hy - 28 * s), (hx + 30 * s, hy - 28 * s), (hx, hy - 84 * s)], fill=GOLD, outline=INK)
    elif hg == "vanara":
        d.ellipse([hx - f * 42 * s - 10 * s, hy - 28 * s, hx - f * 42 * s + 10 * s, hy - 8 * s], fill=skin, outline=INK, width=2)
        d.polygon([(hx - 30 * s, hy - 28 * s), (hx + 30 * s, hy - 28 * s), (hx, hy - 78 * s)], fill=GOLD, outline=INK)
    elif hg == "lion_mane":
        for i in range(12):
            a = math.radians(i * 30.0)
            mx = hx + math.cos(a) * 44 * s
            my = hy + math.sin(a) * 44 * s
            d.ellipse([mx - 18 * s, my - 18 * s, mx + 18 * s, my + 18 * s], fill=(198, 128, 38, 255), outline=INK, width=2)
        d.ellipse([hx - 34 * s, hy - 34 * s, hx + 34 * s, hy + 34 * s], fill=skin, outline=INK, width=3)
    elif hg == "horse":
        # Radiant snow-white Hayagriva horse head with arched mane, muzzle & tall gold crown
        d.polygon([(hx - f * 18 * s, hy - 28 * s), (hx - f * 48 * s, hy + 2 * s), (hx - f * 30 * s, hy + 32 * s)], fill=GOLD_HI, outline=INK)
        d.ellipse([hx - 32 * s, hy - 34 * s, hx + 32 * s, hy + 26 * s], fill=skin, outline=INK, width=3)
        d.polygon([(hx + f * 16 * s, hy - 14 * s), (hx + f * 62 * s, hy + 18 * s), (hx + f * 52 * s, hy + 34 * s), (hx + f * 10 * s, hy + 24 * s)], fill=skin, outline=INK)
        d.polygon([(hx - f * 10 * s, hy - 28 * s), (hx - f * 2 * s, hy - 54 * s), (hx + f * 8 * s, hy - 28 * s)], fill=skin, outline=INK)
        d.ellipse([hx + f * 14 * s - 4 * s, hy - 10 * s, hx + f * 14 * s + 4 * s, hy - 2 * s], fill=INK)
        d.polygon([(hx - 26 * s, hy - 28 * s), (hx + 26 * s, hy - 28 * s), (hx, hy - 86 * s)], fill=GOLD, outline=INK)
    elif hg == "boar":
        # Noble cosmic Varaha boar head with elongated snout, curved ivory tusks & gold crown
        d.ellipse([hx - 36 * s, hy - 34 * s, hx + 36 * s, hy + 28 * s], fill=skin, outline=INK, width=3)
        d.polygon([(hx + f * 20 * s, hy - 10 * s), (hx + f * 64 * s, hy + 6 * s), (hx + f * 56 * s, hy + 24 * s), (hx + f * 14 * s, hy + 22 * s)], fill=skin, outline=INK)
        # Iconic upward-curving ivory tusks
        tusk = _bez((hx + f * 36 * s, hy + 18 * s), (hx + f * 68 * s, hy + 14 * s), (hx + f * 62 * s, hy - 24 * s), 8)
        d.line(tusk, fill=INK, width=max(5, int(10 * s)), joint="curve")
        d.line(tusk, fill=CREAM, width=max(3, int(6 * s)), joint="curve")
        d.ellipse([hx + f * 12 * s - 4 * s, hy - 12 * s, hx + f * 12 * s + 4 * s, hy - 4 * s], fill=INK)
        d.polygon([(hx - 28 * s, hy - 28 * s), (hx + 28 * s, hy - 28 * s), (hx, hy - 84 * s)], fill=GOLD, outline=INK)


def _draw_prop(d: ImageDraw.ImageDraw, prop: str, ha: tuple[float, float], hx: float, hy: float, floor_y: float, s: float, f: int, t: float, *, silhouette: bool = False) -> None:
    if prop == "bow":
        # Aimed slightly upward for heroic archery pose!
        arc_pts = _bez((ha[0] - f * 16 * s, ha[1] - 122 * s), (ha[0] + f * 66 * s, ha[1] - 18 * s), (ha[0] + f * 10 * s, ha[1] + 114 * s), 16)
        d.line(arc_pts, fill=INK, width=max(6, int(11 * s)), joint="curve")
        d.line(arc_pts, fill=GOLD_HI, width=max(4, int(7 * s)), joint="curve")
        d.line([(ha[0] - f * 16 * s, ha[1] - 120 * s), (ha[0] + f * 10 * s, ha[1] + 112 * s)], fill=CREAM, width=2)
        if not silhouette:
            d.line([(ha[0] - f * 22 * s, ha[1] + 8 * s), (ha[0] + f * 86 * s, ha[1] - 28 * s)], fill=GOLD_HI, width=3)
            d.polygon([(ha[0] + f * 86 * s, ha[1] - 36 * s), (ha[0] + f * 104 * s, ha[1] - 34 * s), (ha[0] + f * 90 * s, ha[1] - 20 * s)], fill=CREAM, outline=INK)
    elif prop == "sword":
        blade = _bez((ha[0], ha[1]), (ha[0] + f * 28 * s, ha[1] - 92 * s), (ha[0] + f * 6 * s, ha[1] - 172 * s), 10)
        d.line(blade, fill=INK, width=max(7, int(14 * s)), joint="curve")
        d.line(blade, fill=(228, 236, 244, 255), width=max(4, int(8 * s)), joint="curve")
        d.rectangle([ha[0] - 20 * s, ha[1] - 6 * s, ha[0] + 20 * s, ha[1] + 6 * s], fill=GOLD, outline=INK, width=2)
    elif prop == "mace":
        d.line([(ha[0], ha[1] + 82 * s), (ha[0], ha[1] - 98 * s)], fill=GOLD_DEEP, width=max(5, int(9 * s)))
        d.ellipse([ha[0] - 30 * s, ha[1] - 142 * s, ha[0] + 30 * s, ha[1] - 84 * s], fill=GOLD_HI, outline=INK, width=3)
    elif prop == "trishul":
        ty_top = ha[1] - 160 * s
        d.line([(ha[0], ha[1] + 110 * s), (ha[0], ty_top)], fill=GOLD, width=max(4, int(7 * s)))
        d.arc([ha[0] - 28 * s, ty_top + 14 * s, ha[0] + 28 * s, ty_top + 66 * s], start=0, end=180, fill=GOLD_HI, width=5)
        for tx in (-28, 0, 28):
            d.line([(ha[0] + tx * s, ty_top + 42 * s), (ha[0] + tx * s, ty_top - (22 if tx == 0 else 4) * s)], fill=GOLD_HI, width=5)
    elif prop == "chakra":
        r = 32 * s
        ang = t * 115.0
        cy_c = ha[1] - 36 * s
        for i in range(8):
            a_r = math.radians(ang + i * 45.0)
            d.line([(ha[0], cy_c), (ha[0] + math.cos(a_r) * r * 1.25, cy_c + math.sin(a_r) * r * 1.25)], fill=GOLD, width=max(2, int(4 * s)))
        d.ellipse([ha[0] - r, cy_c - r, ha[0] + r, cy_c + r], outline=INK, width=max(4, int(7 * s)))
        d.ellipse([ha[0] - r, cy_c - r, ha[0] + r, cy_c + r], outline=GOLD_HI, width=max(2, int(4 * s)))
        d.ellipse([ha[0] - 8 * s, cy_c - 8 * s, ha[0] + 8 * s, cy_c + 8 * s], fill=GOLD_HI, outline=INK, width=2)
    elif prop == "conch":
        d.ellipse([ha[0] - 18 * s, ha[1] - 28 * s, ha[0] + 18 * s, ha[1] + 12 * s], fill=CREAM, outline=INK, width=2)
        d.polygon([(ha[0] - 8 * s, ha[1] - 24 * s), (ha[0], ha[1] - 46 * s), (ha[0] + 8 * s, ha[1] - 24 * s)], fill=CREAM, outline=INK)
    elif prop == "flute":
        fx0, fy0 = hx + f * 6 * s, hy + 18 * s
        fx1, fy1 = ha[0] + f * 18 * s, ha[1] - 12 * s
        d.line([(fx0, fy0), (fx1, fy1)], fill=INK, width=max(7, int(11 * s)))
        d.line([(fx0, fy0), (fx1, fy1)], fill=GOLD_HI, width=max(4, int(7 * s)))
    elif prop == "staff":
        d.line([(ha[0], floor_y), (ha[0], ha[1] - 96 * s)], fill=(122, 82, 42, 255), width=max(5, int(9 * s)))
        d.ellipse([ha[0] - 8 * s, ha[1] - 104 * s, ha[0] + 8 * s, ha[1] - 88 * s], fill=GOLD, outline=INK, width=2)
    elif prop == "scroll":
        d.rounded_rectangle([ha[0] - 20 * s, ha[1] - 46 * s, ha[0] + 20 * s, ha[1] + 6 * s], radius=6, fill=CREAM, outline=INK, width=2)
    elif prop == "lotus":
        d.ellipse([ha[0] - 22 * s, ha[1] - 24 * s, ha[0] + 22 * s, ha[1] + 4 * s], fill=(238, 128, 152, 255), outline=INK, width=2)
        d.polygon([(ha[0] - 16 * s, ha[1] - 12 * s), (ha[0], ha[1] - 40 * s), (ha[0] + 16 * s, ha[1] - 12 * s)], fill=(252, 194, 208, 255), outline=INK)
    elif prop == "pot":
        d.ellipse([ha[0] - 24 * s, ha[1] - 34 * s, ha[0] + 24 * s, ha[1] + 10 * s], fill=(176, 86, 48, 255), outline=INK, width=2)
        d.rectangle([ha[0] - 10 * s, ha[1] - 42 * s, ha[0] + 10 * s, ha[1] - 30 * s], fill=GOLD, outline=INK, width=2)
    elif prop == "dove":
        dy = ha[1] - 44 * s + math.sin(t * 5.2) * 8.0
        wing = math.sin(t * 8.5) * 14.0 * s
        d.ellipse([ha[0] - 18 * s, dy - 12 * s, ha[0] + 18 * s, dy + 12 * s], fill=CREAM, outline=INK, width=2)
        d.polygon([(ha[0] - 8 * s, dy), (ha[0] - 36 * s, dy - 18 * s - wing), (ha[0] + 4 * s, dy - 6 * s)], fill=CREAM, outline=INK)
        d.polygon([(ha[0] + 16 * s, dy - 2 * s), (ha[0] + 26 * s, dy), (ha[0] + 16 * s, dy + 4 * s)], fill=GOLD)
    elif prop == "veena":
        d.line([(ha[0] - f * 48 * s, ha[1] + 38 * s), (ha[0] + f * 38 * s, ha[1] - 78 * s)], fill=GOLD_DEEP, width=max(5, int(10 * s)))
        d.ellipse([ha[0] - f * 64 * s, ha[1] + 20 * s, ha[0] - f * 22 * s, ha[1] + 62 * s], fill=(158, 72, 38, 255), outline=GOLD, width=2)
    elif prop == "lantern":
        d.ellipse([ha[0] - 34 * s, ha[1] - 48 * s, ha[0] + 34 * s, ha[1] + 20 * s], fill=(255, 206, 86, 84))
        d.rounded_rectangle([ha[0] - 14 * s, ha[1] - 28 * s, ha[0] + 14 * s, ha[1] + 6 * s], radius=6, fill=GOLD_HI, outline=INK, width=2)


# ---------------------------------------------------------------------------
# Non-human structural archetype drawers (BIRD, ANIMAL, SERPENT, AQUATIC!)
# ---------------------------------------------------------------------------

def _draw_bird(d: ImageDraw.ImageDraw, sheet: Any, cx: float, floor_y: float, t: float) -> None:
    """Sculpted soaring/perched mythological bird (Garuda, Jatayu, Swan, Peacock, Hawk, Owl)."""
    s = sheet.scale * 1.25
    f = sheet.facing
    hover_y = floor_y - 255.0 * s + math.sin(t * 2.8) * 18.0
    flap = math.sin(t * 5.2) * 34.0 * s
    body = sheet.robe
    accent = sheet.trim
    # Shadow on ground below
    d.ellipse([cx - 72 * s, floor_y - 8, cx + 72 * s, floor_y + 18], fill=(12, 8, 8, 105))
    # Back spread feathered wing
    w_back = [(cx - 10 * s, hover_y - 10 * s), (cx - f * 155 * s, hover_y - 105 * s - flap), (cx - f * 118 * s, hover_y - 16 * s), (cx - f * 48 * s, hover_y + 18 * s)]
    d.polygon(w_back, fill=_shade(body, 0.80), outline=INK)
    # Tail feathers (fanned peacock tail if peacock!)
    if getattr(sheet, "species", "") == "peacock":
        for ang_d in (-150, -135, -120, -105, -90):
            a = math.radians(ang_d if f > 0 else -ang_d)
            ex = cx - f * 145 * s * abs(math.cos(a * 0.4))
            ey = hover_y + 62 * s * math.sin(a)
            d.line([(cx - f * 24 * s, hover_y + 12 * s), (ex, ey)], fill=(38, 128, 92, 255), width=max(4, int(8 * s)))
            d.ellipse([ex - 12 * s, ey - 12 * s, ex + 12 * s, ey + 12 * s], fill=(38, 126, 152, 255), outline=GOLD_HI, width=2)
    else:
        d.polygon([(cx - f * 48 * s, hover_y + 8 * s), (cx - f * 118 * s, hover_y + 42 * s), (cx - f * 96 * s, hover_y + 64 * s)], fill=accent, outline=INK)
    # Main sculpted bird body & crest
    d.ellipse([cx - 58 * s, hover_y - 34 * s, cx + 58 * s, hover_y + 38 * s], fill=body, outline=INK, width=3)
    # Neck + head + hooked golden beak
    hx, hy = cx + f * 62 * s, hover_y - 38 * s
    d.ellipse([hx - 28 * s, hy - 28 * s, hx + 28 * s, hy + 24 * s], fill=body, outline=INK, width=3)
    d.polygon([(hx + f * 20 * s, hy - 12 * s), (hx + f * 52 * s, hy + 2 * s), (hx + f * 20 * s, hy + 10 * s)], fill=GOLD_HI, outline=INK)
    d.ellipse([hx + f * 10 * s - 4 * s, hy - 12 * s, hx + f * 10 * s + 4 * s, hy - 4 * s], fill=INK)
    # Front soaring wing
    w_front = [(cx, hover_y), (cx + f * 20 * s, hover_y - 126 * s + flap), (cx - f * 84 * s, hover_y - 78 * s + flap * 0.5), (cx - f * 32 * s, hover_y + 12 * s)]
    d.polygon(w_front, fill=body, outline=INK)
    d.line([(cx + f * 20 * s, hover_y - 126 * s + flap), (cx - f * 84 * s, hover_y - 78 * s + flap * 0.5)], fill=accent, width=max(3, int(6 * s)))
    # Talons
    for ox in (-16, 12):
        d.line([(cx + ox * s, hover_y + 30 * s), (cx + ox * s + f * 8 * s, hover_y + 62 * s)], fill=GOLD, width=5)


def _draw_animal(d: ImageDraw.ImageDraw, sheet: Any, cx: float, floor_y: float, t: float) -> None:
    """Full 4-legged mythical/story animal (lion, bull/Nandi, buffalo, horse, deer, dog, elephant, tiger)."""
    sp = getattr(sheet, "species", "deer")
    s = sheet.scale * 1.18
    f = sheet.facing
    step = math.sin(t * 4.5) * 10.0 * s
    body = sheet.robe
    accent = sheet.trim
    by = floor_y - 118.0 * s
    d.ellipse([cx - 115 * s, floor_y - 10, cx + 115 * s, floor_y + 20], fill=(12, 8, 8, 128))
    # Tail
    sw = math.sin(t * 5.0) * 14.0 * s
    d.line([(cx - f * 88 * s, by - 14 * s), (cx - f * 128 * s, by + 18 * s + sw)], fill=INK, width=max(6, int(10 * s)), joint="curve")
    # 4 legs with gentle stride & dark hooves
    for ox, ds in ((-64, step), (-42, -step), (42, -step), (64, step)):
        d.line([(cx + ox * s, by + 22 * s), (cx + ox * s + ds, floor_y - 4)], fill=INK, width=max(10, int(20 * s)))
        d.line([(cx + ox * s, by + 22 * s), (cx + ox * s + ds, floor_y - 4)], fill=_shade(body, 0.85), width=max(7, int(13 * s)))
        d.ellipse([cx + ox * s + ds - 9 * s, floor_y - 9, cx + ox * s + ds + 9 * s, floor_y + 1], fill=(38, 28, 24, 255), outline=INK, width=1)
    # Bull shoulder hump
    if sp == "bull":
        d.ellipse([cx + f * 20 * s - 24 * s, by - 70 * s, cx + f * 20 * s + 24 * s, by - 32 * s], fill=body, outline=INK, width=3)
    # Sculpted barrel body + optional royal saddle cloth
    d.ellipse([cx - 98 * s, by - 54 * s, cx + 98 * s, by + 44 * s], fill=body, outline=INK, width=3)
    if sp in ("bull", "buffalo", "horse", "elephant"):
        d.rounded_rectangle([cx - 46 * s, by - 56 * s, cx + 46 * s, by + 2 * s], radius=10, fill=accent, outline=GOLD, width=3)
    # Neck + Head shaped to species!
    hx, hy = cx + f * 96 * s, by - 58 * s
    d.polygon([(cx + f * 52 * s, by - 26 * s), (hx - f * 16 * s, hy + 18 * s), (hx + f * 18 * s, hy + 14 * s), (cx + f * 82 * s, by + 4 * s)], fill=body, outline=INK)
    if sp == "lion":
        for i in range(10):
            a = math.radians(i * 36.0)
            d.ellipse([hx + math.cos(a) * 34 * s - 16 * s, hy + math.sin(a) * 34 * s - 16 * s, hx + math.cos(a) * 34 * s + 16 * s, hy + math.sin(a) * 34 * s + 16 * s], fill=accent, outline=INK, width=2)
    d.ellipse([hx - 32 * s, hy - 32 * s, hx + 32 * s, hy + 28 * s], fill=body, outline=INK, width=3)
    if sp in ("buffalo", "bull"):
        horn = _bez((hx, hy - 22 * s), (hx - f * 36 * s, hy - 68 * s), (hx - f * 64 * s, hy - 36 * s), 8)
        d.line(horn, fill=INK, width=max(6, int(12 * s)), joint="curve")
        d.line(horn, fill=CREAM, width=max(4, int(7 * s)), joint="curve")
    elif sp == "deer":
        d.line([(hx - f * 4 * s, hy - 26 * s), (hx - f * 22 * s, hy - 86 * s)], fill=INK, width=5)
        d.line([(hx - f * 12 * s, hy - 54 * s), (hx + f * 16 * s, hy - 74 * s)], fill=INK, width=4)
        for sx, sy in ((-26, -12), (4, -22), (32, -8)):
            d.ellipse([cx + sx * s - 5 * s, by + sy * s - 5 * s, cx + sx * s + 5 * s, by + sy * s + 5 * s], fill=CREAM)
    elif sp == "elephant":
        trunk = _bez((hx + f * 22 * s, hy), (hx + f * 58 * s, hy + 56 * s), (hx + f * 32 * s, hy + 96 * s), 10)
        d.line(trunk, fill=body, width=max(10, int(18 * s)), joint="curve")
        d.ellipse([hx - f * 38 * s, hy - 24 * s, hx - f * 2 * s, hy + 34 * s], fill=_shade(body, 0.85), outline=INK, width=2)
    elif sp == "horse":
        d.polygon([(hx + f * 18 * s, hy - 14 * s), (hx + f * 56 * s, hy + 18 * s), (hx + f * 14 * s, hy + 26 * s)], fill=body, outline=INK)
        d.polygon([(hx - f * 14 * s, hy - 26 * s), (hx - f * 46 * s, hy - 8 * s), (hx - f * 32 * s, hy + 22 * s)], fill=accent, outline=INK)
    elif sp == "dog":
        # Pointed ears, elongated hound muzzle & golden collar
        d.polygon([(hx - f * 14 * s, hy - 22 * s), (hx - f * 2 * s, hy - 54 * s), (hx + f * 8 * s, hy - 24 * s)], fill=body, outline=INK)
        d.polygon([(hx + f * 16 * s, hy - 8 * s), (hx + f * 56 * s, hy + 2 * s), (hx + f * 50 * s, hy + 16 * s), (hx + f * 12 * s, hy + 16 * s)], fill=body, outline=INK)
        d.line([(hx - f * 20 * s, hy + 22 * s), (hx + f * 12 * s, hy + 30 * s)], fill=GOLD, width=max(4, int(7 * s)))
    d.ellipse([hx + f * 14 * s - 4 * s, hy - 10 * s, hx + f * 14 * s + 4 * s, hy - 2 * s], fill=INK)


def _draw_serpent(d: ImageDraw.ImageDraw, sheet: Any, cx: float, floor_y: float, t: float) -> None:
    """Sinuous coiled multi-hooded Naga / Sheshnag / Kaliya / Vasuki."""
    s = sheet.scale * 1.18
    body = sheet.robe
    trim = sheet.trim
    sw = math.sin(t * 2.4) * 14.0 * s
    d.ellipse([cx - 108 * s, floor_y - 10, cx + 108 * s, floor_y + 20], fill=(12, 8, 8, 128))
    # Layered glossy coils resting on the ground
    for i, (rw, rh, oy) in enumerate(((108, 34, -22), (88, 30, -58), (64, 26, -92))):
        d.ellipse([cx - rw * s, floor_y + (oy - rh) * s, cx + rw * s, floor_y + (oy + rh) * s], fill=_shade(body, 0.85 + i * 0.08), outline=INK, width=3)
    # Rising sinuous neck
    neck = _bez((cx, floor_y - 96 * s), (cx - 42 * s + sw, floor_y - 210 * s), (cx + sw * 0.6, floor_y - 315 * s), 14)
    d.line(neck, fill=INK, width=max(16, int(36 * s)), joint="curve")
    d.line(neck, fill=body, width=max(12, int(26 * s)), joint="curve")
    hx, hy = neck[-1]
    # Flared ornate 5-headed cobra hood fan!
    for ox, oy, hs in ((-56, 18, 0.58), (-32, -8, 0.72), (32, -8, 0.72), (56, 18, 0.58), (0, -24, 1.0)):
        px, py = hx + ox * s, hy + oy * s
        d.ellipse([px - 42 * hs * s, py - 48 * hs * s, px + 42 * hs * s, py + 38 * hs * s], fill=body, outline=GOLD, width=3)
        d.ellipse([px - 18 * hs * s, py - 24 * hs * s, px + 18 * hs * s, py + 12 * hs * s], fill=trim, outline=INK, width=2)
        d.ellipse([px - 6 * hs * s, py - 10 * hs * s, px + 6 * hs * s, py + 2 * hs * s], fill=GOLD_HI)
    # Glowing Nagamani jewel on main hood
    d.ellipse([hx - 10 * s, hy - 56 * s, hx + 10 * s, hy - 36 * s], fill=CRIMSON, outline=GOLD_HI, width=2)


def _draw_aquatic(d: ImageDraw.ImageDraw, sheet: Any, cx: float, floor_y: float, t: float) -> None:
    """Graceful Matsya fish or Kurma tortoise emerging over shimmering water ripples."""
    sp = getattr(sheet, "species", "fish")
    s = sheet.scale * 1.25
    f = sheet.facing
    bob = math.sin(t * 2.8) * 12.0 * s
    cy = floor_y - 120.0 * s + bob
    body = sheet.robe
    # Glowing water ripples
    for rx in (128, 92):
        d.ellipse([cx - rx * s, floor_y - 36 * s, cx + rx * s, floor_y + 12 * s], outline=GOLD_HI, width=2)
    if sp == "tortoise":
        d.chord([cx - 102 * s, cy - 68 * s, cx + 102 * s, cy + 56 * s], start=180, end=360, fill=body, outline=GOLD, width=4)
        for ox in (-42, 0, 42):
            d.ellipse([cx + ox * s - 16 * s, cy - 42 * s, cx + ox * s + 16 * s, cy - 12 * s], fill=_shade(body, 1.18), outline=INK, width=2)
        d.ellipse([cx + f * 96 * s - 24 * s, cy - 22 * s, cx + f * 96 * s + 24 * s, cy + 16 * s], fill=sheet.skin, outline=INK, width=3)
    else:  # fish / Matsya
        d.polygon([(cx - f * 86 * s, cy), (cx - f * 158 * s, cy - 64 * s), (cx - f * 158 * s, cy + 64 * s)], fill=sheet.trim, outline=INK)
        d.ellipse([cx - 98 * s, cy - 58 * s, cx + 98 * s, cy + 58 * s], fill=body, outline=GOLD, width=4)
        d.polygon([(cx - f * 24 * s, cy - 52 * s), (cx - f * 6 * s, cy - 98 * s), (cx + f * 32 * s, cy - 46 * s)], fill=GOLD_HI, outline=INK)
        d.polygon([(cx + f * 42 * s, cy - 50 * s), (cx + f * 70 * s, cy - 50 * s), (cx + f * 56 * s, cy - 86 * s)], fill=GOLD, outline=INK)
        d.ellipse([cx + f * 58 * s - 8 * s, cy - 16 * s, cx + f * 58 * s + 8 * s, cy], fill=CREAM, outline=INK, width=2)
        d.ellipse([cx + f * 58 * s - 3 * s, cy - 12 * s, cx + f * 58 * s + 3 * s, cy - 4 * s], fill=INK)


# ---------------------------------------------------------------------------
# Public unified archetype dispatcher (called by scroll_cinema_art!)
# ---------------------------------------------------------------------------

def draw_archetype_character(
    d: ImageDraw.ImageDraw,
    sheet: Any,
    cx: float,
    floor_y: float,
    t: float,
    *,
    silhouette: bool = False,
) -> None:
    """Dispatch `sheet` to its genuine structural silhouette painter."""
    arch = getattr(sheet, "archetype", "royal_monarch")
    if arch == "beast_bird":
        _draw_bird(d, sheet, cx, floor_y, t)
        return
    if arch == "beast_animal":
        _draw_animal(d, sheet, cx, floor_y, t)
        return
    if arch == "serpent_naga":
        _draw_serpent(d, sheet, cx, floor_y, t)
        return
    if arch == "aquatic":
        _draw_aquatic(d, sheet, cx, floor_y, t)
        return

    # Humanoid structural archetypes with REAL differences in proportions, posture & arm count!
    scale_mult = {
        "child_innocent": 0.90,
        "elder_woman": 0.90,
        "woman_grace": 1.06,
        "asura_giant": 1.28,
        "deity_cosmic": 1.16,
        "ascetic_sage": 1.06,
        "hero_archer": 1.14,
        "royal_monarch": 1.16,
        "everyday_role": 1.08,
    }.get(arch, 1.12)
    s = sheet.scale * scale_mult
    f = sheet.facing
    breath = math.sin(t * 2.1 + (0.9 if f < 0 else 0.0))
    sway = math.sin(t * 2.4 + (0.7 if f < 0 else 0.0))
    blink = ((t + (sum(ord(ch) for ch in sheet.name) % 7) * 0.45) % 4.2) > 4.06
    skin = INK if silhouette else sheet.skin
    skin_sh = INK if silhouette else sheet.skin_sh
    robe = (24, 16, 18, 255) if silhouette else sheet.robe
    robe_sh = (18, 12, 14, 255) if silhouette else sheet.robe_sh
    trim = GOLD_DEEP if silhouette else sheet.trim
    n_arms = getattr(sheet, "arms", 2)
    expression = getattr(sheet, "expression", "serene")
    is_meditate = arch == "ascetic_sage" and getattr(sheet, "pose", "") == "meditate"

    # Ground shadow scaled to build
    sh_rx = (96 if arch == "asura_giant" else (70 if arch == "child_innocent" else 84)) * s
    d.ellipse([cx - sh_rx, floor_y - 10 * s, cx + sh_rx, floor_y + 22 * s], fill=(12, 8, 8, 138))

    # Build-specific torso widths
    sh_w = {"asura_giant": 66, "hero_archer": 54, "royal_monarch": 50, "woman_grace": 38, "child_innocent": 36, "elder_woman": 40, "ascetic_sage": 42}.get(arch, 46)
    waist_w = {"asura_giant": 42, "woman_grace": 24, "child_innocent": 34, "elder_woman": 38}.get(arch, 34)
    cy = floor_y - (54.0 if is_meditate else 174.0) * s
    lean = (f * 14 * s) if arch == "hero_archer" else ((f * 12 * s) if arch == "elder_woman" else 0.0)

    # Subtle radiant prabhamandala halo behind cosmic deities
    if arch == "deity_cosmic" and not silhouette:
        halo_y = cy - 178.0 * s
        hr = 88.0 * s
        d.ellipse([cx - hr, halo_y - hr, cx + hr, halo_y + hr], fill=(255, 224, 128, 38), outline=GOLD, width=max(2, int(4 * s)))
        for ang_i in range(12):
            a = math.radians(ang_i * 30.0)
            d.line([
                (cx + math.cos(a) * (hr - 6 * s), halo_y + math.sin(a) * (hr - 6 * s)),
                (cx + math.cos(a) * (hr + 10 * s), halo_y + math.sin(a) * (hr + 10 * s)),
            ], fill=GOLD_HI, width=max(2, int(3 * s)))

    # Flowing cape / royal uttariya
    if sheet.has_cape or arch in ("royal_monarch", "deity_cosmic", "asura_giant"):
        d.polygon([
            (cx - f * 26 * s, cy - 90 * s),
            (cx - f * (112 + 16 * sway) * s, cy + 44 * s),
            (cx - f * (88 + 20 * sway) * s, floor_y - 8 * s),
            (cx - f * 18 * s, floor_y - 6 * s),
        ], fill=robe_sh if sheet.has_cape else _shade(trim, 0.85), outline=INK)

    if sheet.headgear == "vanara":
        tail = _bez((cx - f * 26 * s, cy + 16 * s), (cx - f * 112 * s, cy - 72 * s), (cx - f * 76 * s, cy - 182 * s + sway * 10), 12)
        d.line(tail, fill=INK, width=int(18 * s), joint="curve")
        d.line(tail, fill=skin_sh, width=int(11 * s), joint="curve")

    # Lower body: distinct silhouette per archetype!
    if is_meditate:
        # Cross-legged padmasana lotus posture with lotus cushion and folded knees
        d.ellipse([cx - 88 * s, floor_y - 34 * s, cx + 88 * s, floor_y + 2 * s], fill=GOLD, outline=INK, width=3)
        d.ellipse([cx - 76 * s, floor_y - 64 * s, cx + 76 * s, floor_y - 10 * s], fill=robe, outline=INK, width=3)
        d.ellipse([cx - 64 * s, floor_y - 44 * s, cx - 10 * s, floor_y - 12 * s], fill=trim, outline=INK, width=2)
        d.ellipse([cx + 10 * s, floor_y - 44 * s, cx + 64 * s, floor_y - 12 * s], fill=trim, outline=INK, width=2)
    elif sheet.is_female or arch in ("woman_grace", "elder_woman"):
        sway_h = 8 * s if arch == "woman_grace" else 0
        d.ellipse([cx - 32 * s, floor_y - 8 * s, cx - 6 * s, floor_y + 6 * s], fill=skin_sh, outline=INK, width=2)
        d.ellipse([cx + 6 * s, floor_y - 8 * s, cx + 32 * s, floor_y + 6 * s], fill=skin, outline=INK, width=2)
        d.polygon([(cx - waist_w * 1.4 * s, cy - 4 * s), (cx + waist_w * 1.4 * s, cy - 4 * s), (cx + 88 * s + sway_h, floor_y - 6 * s), (cx - 82 * s + sway_h, floor_y - 6 * s)], fill=robe, outline=INK)
        for px in (-46, -16, 18, 48):
            d.line([(cx + px * 0.45 * s, cy + 6 * s), (cx + px * s + sway_h, floor_y - 26 * s)], fill=robe_sh, width=max(2, int(4 * s)))
        d.rectangle([cx - 82 * s + sway_h, floor_y - 28 * s, cx + 88 * s + sway_h, floor_y - 6 * s], fill=GOLD, outline=INK, width=2)
    elif arch == "hero_archer":
        # Wide athletic lunging stance!
        for (x0, x1, col) in ((-28, -58, skin_sh), (24, 58, skin)):
            d.polygon([(cx + x0 * s - 14 * s, cy + 56 * s), (cx + x0 * s + 14 * s, cy + 56 * s), (cx + x1 * s + 12 * s, floor_y - 6 * s), (cx + x1 * s - 12 * s, floor_y - 6 * s)], fill=col, outline=INK)
            d.ellipse([cx + x1 * s - 16 * s, floor_y - 10 * s, cx + x1 * s + 18 * s, floor_y + 4 * s], fill=col, outline=INK, width=2)
        d.polygon([(cx - 48 * s, cy - 4 * s), (cx + 52 * s, cy - 4 * s), (cx + 76 * s, cy + 92 * s), (cx - 68 * s, cy + 92 * s)], fill=robe, outline=INK)
        d.rectangle([cx - 68 * s, cy + 78 * s, cx + 76 * s, cy + 92 * s], fill=trim, outline=INK, width=2)
    else:
        for side, col in ((-1, skin_sh), (1, skin)):
            lx = cx + side * (28 if arch == "asura_giant" else 22) * s
            lw = (20 if arch == "asura_giant" else 14) * s
            d.polygon([(lx - lw, cy + 68 * s), (lx + lw, cy + 68 * s), (lx + lw * 0.85, floor_y - 6 * s), (lx - lw * 0.85, floor_y - 6 * s)], fill=col, outline=INK)
            d.ellipse([lx - lw * 1.05, floor_y - 10 * s, lx + lw * 1.15, floor_y + 4 * s], fill=col, outline=INK, width=2)
        d.polygon([(cx - sh_w * 0.96 * s, cy - 4 * s), (cx + sh_w * 0.96 * s, cy - 4 * s), (cx + sh_w * 1.24 * s, cy + 98 * s), (cx - sh_w * 1.18 * s, cy + 98 * s)], fill=robe, outline=INK)
        d.rectangle([cx - sh_w * 1.18 * s, cy + 84 * s, cx + sh_w * 1.24 * s, cy + 98 * s], fill=trim, outline=INK, width=2)
    # Waist belt
    d.rounded_rectangle([cx - (waist_w + 16) * s, cy - 14 * s, cx + (waist_w + 16) * s, cy + 12 * s], radius=8, fill=GOLD if arch != "everyday_role" else trim, outline=INK, width=2)

    # Extra cosmic back pair of arms for 4-armed deities (avoid duplicating front prop!)
    ty = cy - (96 if arch != "child_innocent" else 74) * s - breath * 3.0 * s
    if n_arms >= 4:
        right_back_prop = "lotus" if sheet.prop == "chakra" else "chakra"
        left_back_prop = "lotus" if sheet.prop == "conch" else "conch"
        for side, p_name in ((-1, left_back_prop), (1, right_back_prop)):
            ash = (cx + side * sh_w * 0.82 * s, ty + 20 * s)
            ael = (ash[0] + side * 72 * s, ash[1] - 48 * s)
            aha = (ael[0] + side * 34 * s, ael[1] - 74 * s + sway * 6)
            d.line([ash, ael, aha], fill=INK, width=int(22 * s), joint="curve")
            d.line([ash, ael, aha], fill=skin_sh, width=int(14 * s), joint="curve")
            d.ellipse([aha[0] - 9 * s, aha[1] - 9 * s, aha[0] + 9 * s, aha[1] + 9 * s], fill=skin, outline=INK, width=2)
            _draw_prop(d, p_name, aha, cx, ty, floor_y, s * 0.82, side, t, silhouette=silhouette)

    # Back resting arm
    b_sh = (cx + lean - f * sh_w * 0.78 * s, ty + 18 * s)
    b_el = (b_sh[0] - f * 28 * s, b_sh[1] + 44 * s)
    b_ha = (b_el[0] - f * 8 * s, b_el[1] + 38 * s)
    d.line([b_sh, b_el, b_ha], fill=INK, width=int(22 * s), joint="curve")
    d.line([b_sh, b_el, b_ha], fill=skin_sh, width=int(14 * s), joint="curve")
    d.ellipse([b_ha[0] - 8 * s, b_ha[1] - 8 * s, b_ha[0] + 8 * s, b_ha[1] + 8 * s], fill=skin_sh, outline=INK, width=2)

    # Sculpted torso tailored to build
    torso_col = trim if (sheet.is_female or arch == "elder_woman") else skin
    d.polygon([
        (cx + lean - sh_w * s, ty + 4 * s),
        (cx + lean + sh_w * s, ty + 4 * s),
        (cx + waist_w * s, cy - 4 * s),
        (cx - waist_w * s, cy - 4 * s),
    ], fill=torso_col, outline=INK)
    # Shoulder sash / shawl for elder_woman
    if arch == "elder_woman":
        d.polygon([(cx + lean - 44 * s, ty + 2 * s), (cx + lean + 44 * s, ty + 2 * s), (cx + 48 * s, cy + 8 * s), (cx - 48 * s, cy + 8 * s)], fill=trim, outline=INK)
    else:
        d.line([(cx + lean - f * sh_w * 0.65 * s, ty + 10 * s), (cx + f * waist_w * 0.85 * s, cy - 10 * s)], fill=GOLD_HI if sheet.is_female else trim, width=max(4, int(9 * s)))
    if arch in ("royal_monarch", "deity_cosmic", "hero_archer"):
        d.arc([cx + lean - sh_w * 0.72 * s, ty - 6 * s, cx + lean + sh_w * 0.72 * s, ty + 44 * s], start=10, end=170, fill=GOLD_HI, width=max(3, int(6 * s)))

    # Neck & head (children get noticeably larger, cuter round heads!)
    head_r = (39 if arch == "child_innocent" else (37 if arch == "asura_giant" else 33)) * s
    hx = cx + lean + f * 4 * s
    hy = ty - head_r * 1.16
    d.rectangle([hx - 11 * s, hy + head_r * 0.62, hx + 11 * s, ty + 10 * s], fill=skin_sh, outline=INK, width=2)
    d.ellipse([hx - head_r, hy - head_r, hx + head_r, hy + head_r], fill=skin, outline=INK, width=3)
    if arch != "child_innocent" and not silhouette:
        d.ellipse([hx - f * 16 * s - 5 * s, hy + 4 * s, hx - f * 16 * s + 5 * s, hy + 18 * s], fill=GOLD_HI, outline=INK, width=2)

    _draw_hair_and_headgear(d, sheet, hx, hy, s, f, silhouette=silhouette)
    if not silhouette and sheet.headgear not in ("horse", "boar", "elephant"):
        _draw_expression(
            d, hx, hy, s, f,
            expression=expression, facial=sheet.facial, skin_sh=skin_sh,
            sway=sway, blink=blink, is_female=sheet.is_female, role=sheet.role,
        )

    # Front gesturing arm + prop
    sh = (cx + lean + f * sh_w * 0.74 * s, ty + 20 * s)
    if arch == "hero_archer":
        el = (sh[0] + f * 46 * s, sh[1] - 4 * s)
        ha = (el[0] + f * 44 * s, el[1] - 18 * s)
    else:
        el = (sh[0] + f * 46 * s, sh[1] + 22 * s)
        ha = (el[0] + f * 38 * s, el[1] - 24 * s - sway * 8.0)
    d.line([sh, el, ha], fill=INK, width=int(22 * s), joint="curve")
    d.line([sh, el, ha], fill=skin, width=int(14 * s), joint="curve")
    d.ellipse([ha[0] - 9 * s, ha[1] - 9 * s, ha[0] + 9 * s, ha[1] + 9 * s], fill=skin, outline=INK, width=2)
    if sheet.prop and sheet.prop != "none":
        _draw_prop(d, sheet.prop, ha, hx, hy, floor_y, s, f, t, silhouette=silhouette)
