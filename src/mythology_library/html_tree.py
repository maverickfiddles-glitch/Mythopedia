"""Zero-backend single-file interactive Encyclopedia & Animated Relationship Atlas
(`mythology_library.html_tree`) — v0.9.0 "Illuminated Constellation Atlas".

Features:
  - 3 animated layouts with smooth rAF morph transitions:
      1. Constellation Clusters (tradition rings with hub-weighted sizing)
      2. Yuga Timeline (Timeless -> Satya -> Treta -> Dvapara -> Kali columns)
      3. Ego Radial Mandala (selected character centered with orbiting hops & arc labels)
  - Smooth camera fly-to, curved Bezier lineage arcs, color + dash encoding by relation type
  - Interactive hover spotlight + floating mini-sprite preview card
  - Animated golden flow dashes & directional arrowheads on shortest-path narratives
  - Interactive Relationship Legend pills (toggle edge types live)
  - Live Minimap with click-to-jump & viewport frame
  - Floating Command Palette (Cmd+K / Ctrl+K / /) across all 1,931 characters
  - 3 tabs: Graph Atlas | Directory (All 1,931) | Script -> Cast & Prompts
  - Live inline SVG sprites (reusing `js/svg.cjs`), Copy Prompt, Download SVG/PNG
  - Dark Night-Manuscript & Light Parchment theme toggle, mobile drawer, reduced-motion support
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from mythology_library.catalog import _data_path

_SVG_JS_PATH = Path(__file__).resolve().parents[2] / "js" / "svg.cjs"
_LUCIDE_DIR = Path(__file__).resolve().parents[2] / "node_modules" / "lucide-static" / "icons"


_LUCIDE_FALLBACK = {
    "flip-horizontal-2": "<svg class='lucide lucide-flip-horizontal-2' xmlns='http://www.w3.org/2000/svg' width='{size}' height='{size}' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><path d='M10 12H8' /><path d='M16 12h-2' /><path d='M22 12h-2' /><path d='M4 12H2' /><path d='M7.298 20.288A1 1 0 0 0 8 22h8a1 1 0 0 0 .703-1.712l-3.991-3.99a1 1 0 0 0-1.424-.001z' /><path d='M7.298 3.712A1 1 0 0 1 8 2h8a1 1 0 0 1 .703 1.712l-3.991 3.99a1 1 0 0 1-1.424.001z' /></svg>",
    "sparkles": "<svg class='lucide lucide-sparkles' xmlns='http://www.w3.org/2000/svg' width='{size}' height='{size}' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><path d='M11.017 2.814a1 1 0 0 1 1.966 0l1.051 5.558a2 2 0 0 0 1.594 1.594l5.558 1.051a1 1 0 0 1 0 1.966l-5.558 1.051a2 2 0 0 0-1.594 1.594l-1.051 5.558a1 1 0 0 1-1.966 0l-1.051-5.558a2 2 0 0 0-1.594-1.594l-5.558-1.051a1 1 0 0 1 0-1.966l5.558-1.051a2 2 0 0 0 1.594-1.594z' /><path d='M20 2v4' /><path d='M22 4h-4' /><circle cx='4' cy='20' r='2' /></svg>",
    "columns-2": "<svg class='lucide lucide-columns-2' xmlns='http://www.w3.org/2000/svg' width='{size}' height='{size}' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><rect width='18' height='18' x='3' y='3' rx='2' /><path d='M12 3v18' /></svg>",
    "copy": "<svg class='lucide lucide-copy' xmlns='http://www.w3.org/2000/svg' width='{size}' height='{size}' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><rect width='14' height='14' x='8' y='8' rx='2' ry='2' /><path d='M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2' /></svg>",
    "download": "<svg class='lucide lucide-download' xmlns='http://www.w3.org/2000/svg' width='{size}' height='{size}' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><path d='M12 15V3' /><path d='M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4' /><path d='m7 10 5 5 5-5' /></svg>",
}


def _lucide_icon(name: str, size: int = 14) -> str:
    p = _LUCIDE_DIR / f"{name}.svg"
    if p.is_file():
        svg = p.read_text(encoding="utf-8")
        svg = re.sub(r"<!--.*?-->\s*", "", svg, flags=re.DOTALL)
        svg = re.sub(r'width="\d+"', f'width="{size}"', svg, count=1)
        svg = re.sub(r'height="\d+"', f'height="{size}"', svg, count=1)
        svg = re.sub(r"\s+", " ", svg).strip()
        return svg.replace('"', "'")
    tpl = _LUCIDE_FALLBACK.get(name, "")
    return tpl.format(size=size) if tpl else ""


def _inline_svg_renderer_js() -> str:
    if _SVG_JS_PATH.is_file():
        code = _SVG_JS_PATH.read_text(encoding="utf-8")
        code = code.replace('"use strict";', "")
        code = re.sub(r"module\.exports\s*=\s*\{[^}]*\};?", "", code)
        return code
    return "function renderCharacterSvg(){return '';}"


def build_tree_html(out_path: str | Path = "tree.html") -> Path:
    """Write the self-contained animated v0.9.0 `tree.html` encyclopedia & graph atlas."""
    raw = json.loads(_data_path().read_text(encoding="utf-8"))
    rels = raw.get("relations", [])
    linked_set = {r["from"].lower() for r in rels} | {r["to"].lower() for r in rels}

    all_chars = []
    for c in raw.get("characters", []):
        app = c.get("appearance") or {}
        all_chars.append({
            "id": c["name"],
            "name_hi": c.get("name_hi", ""),
            "name_iast": c.get("name_iast", ""),
            "pron": c.get("pronunciation", ""),
            "tradition": c.get("tradition", "Core"),
            "yuga": c.get("yuga", "Multiple Yugas"),
            "race": c.get("race", "Manava"),
            "realm": c.get("realm", "Martyaloka"),
            "role": c.get("role", ""),
            "archetype": c.get("archetype", "royal_monarch"),
            "species": c.get("species", "human"),
            "is_female": bool(c.get("is_female", False)),
            "arms": int(c.get("arms", 2)),
            "headgear": c.get("headgear", "none"),
            "prop": c.get("prop", "none"),
            "facial": c.get("facial", "serene"),
            "hair_style": c.get("hair_style", "short"),
            "expression": c.get("expression", "serene"),
            "has_cape": bool(c.get("has_cape", False)),
            "pose": c.get("pose", "stand"),
            "scale": float(c.get("scale", 1.0)),
            "skin": c.get("skin", [198, 146, 106]),
            "robe": c.get("robe", [176, 46, 56]),
            "trim": c.get("trim", [244, 198, 78]),
            "verified": c.get("verified_iconography", "tradition_default"),
            "app_src": app.get("appearance_source", "race_fallback"),
            "source": app.get("source", ""),
            "mount": app.get("mount", ""),
            "attire": app.get("attire_desc", ""),
            "features": app.get("distinctive_features", ""),
            "bio": c.get("bio", ""),
            "deeds": c.get("deeds", []),
            "aliases": c.get("aliases", []),
            "weapons": c.get("weapons", []),
            "boons": c.get("boons", []),
            "curses": c.get("curses", []),
            "festivals": c.get("festivals", []),
            "symbolism": c.get("symbolism", ""),
            "ref_url": c.get("reference_url", ""),
            "linked": c["name"].lower() in linked_set,
        })

    have_l = {c["id"].lower() for c in all_chars}
    for nm in sorted({r["from"] for r in rels} | {r["to"] for r in rels}):
        if nm.lower() not in have_l:
            all_chars.append({
                "id": nm, "name_hi": "", "name_iast": "", "pron": "", "tradition": "Core",
                "yuga": "Multiple Yugas", "race": "Manava", "realm": "Martyaloka", "role": "",
                "archetype": "royal_monarch", "species": "human", "is_female": False, "arms": 2,
                "headgear": "none", "prop": "none", "facial": "serene", "hair_style": "short", "expression": "serene", "has_cape": False,
                "pose": "stand", "scale": 1.0, "skin": [198, 146, 106], "robe": [140, 88, 52],
                "trim": [224, 174, 62], "verified": "tradition_default", "app_src": "race_fallback",
                "source": "", "mount": "", "attire": "", "features": "", "fallback": "",
                "bio": "", "deeds": [], "aliases": [], "weapons": [], "boons": [], "curses": [],
                "festivals": [], "symbolism": "", "ref_url": "", "linked": True,
            })

    payload = json.dumps({
        "chars": all_chars,
        "edges": rels,
        "fallbacks": raw.get("race_visual_fallbacks", {}),
    }, ensure_ascii=False, separators=(",", ":"))
    svg_js = _inline_svg_renderer_js()
    ico_flip = _lucide_icon("flip-horizontal-2", 12)
    ico_sparkles = _lucide_icon("sparkles", 12)
    ico_compare = _lucide_icon("columns-2", 13)
    ico_copy = _lucide_icon("copy", 13)
    ico_download = _lucide_icon("download", 13)

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Mythopedia — Illuminated Hindu Mythology Atlas</title>
<meta name="theme-color" content="#090814" />
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230f0d18'/%3E%3Ccircle cx='16' cy='16' r='12' fill='none' stroke='%23dca63c' stroke-width='1.5' stroke-dasharray='3 2.5'/%3E%3Cpath d='M16 5.5 L20.2 14 L16 26.5 L11.8 14 Z' fill='%23a82b34' stroke='%23dca63c' stroke-width='1.4' stroke-linejoin='round'/%3E%3Ccircle cx='16' cy='14' r='2.5' fill='%23ffe6a1'/%3E%3C/svg%3E" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Noto+Serif+Devanagari:wght@400;600&display=swap" rel="stylesheet" />
<script src="https://cdn.jsdelivr.net/npm/three@0.147.0/build/three.min.js" integrity="sha384-vV17nr/rMaJqmeZkFUzXLpHdQ+ME5QHKdydaqqN+3Ga39RJlNrTatJxHwGV4ml2C" crossorigin="anonymous"></script>
<script src="https://cdn.jsdelivr.net/npm/3d-force-graph@1.73.4" integrity="sha384-GNPicn8pBA2/PGSyPTpxIlPurgLUYcNYJ2zskIq782dE9+gp5E32WSyuxZqA7J+u" crossorigin="anonymous"></script>
<style>
  :root {{
    --bg: #090814;
    --bg-canvas: radial-gradient(ellipse at 50% 42%, #18152e 0%, #0d0b1b 58%, #07060f 100%);
    --panel: rgba(15, 13, 24, 0.86);
    --panel-solid: #12101d;
    --card: rgba(24, 21, 36, 0.9);
    --card-hover: rgba(34, 29, 49, 0.96);
    --ink: #f4ebd8;
    --muted: #b8a58b;
    --gold: #dca63c;
    --gold-hi: #ffe6a1;
    --vermilion: #a82b34;
    --line: rgba(220, 166, 60, 0.22);
    --line-strong: rgba(220, 166, 60, 0.5);
    --line-subtle: rgba(244, 235, 216, 0.08);
    --shadow: 0 20px 52px rgba(0, 0, 0, 0.52);
    --ease: cubic-bezier(0.16, 1, 0.3, 1);
    --font-display: "Cormorant Garamond", "Noto Serif Devanagari", Georgia, serif;
    --font-ui: "Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  }}
  body.light {{
    --bg: #f3ead6;
    --bg-canvas: radial-gradient(ellipse at 50% 42%, #fbf4e4 0%, #ede0c4 62%, #e2d1ae 100%);
    --panel: rgba(250, 243, 227, 0.92);
    --panel-solid: #faf3e3;
    --card: #fffdf8;
    --card-hover: #f7eedb;
    --ink: #221712;
    --muted: #654e3e;
    --gold: #9a660f;
    --gold-hi: #7a1c26;
    --vermilion: #9b222c;
    --line: rgba(122, 78, 12, 0.26);
    --line-strong: rgba(122, 78, 12, 0.58);
    --line-subtle: rgba(34, 23, 18, 0.12);
    --shadow: 0 16px 40px rgba(68, 44, 24, 0.16);
  }}
  body.light .cluster-label {{ fill: #7c4f0a; opacity: 0.88; }}
  body.light .cluster-ring {{ stroke: rgba(122, 78, 12, 0.38); fill: rgba(154, 102, 15, 0.035); }}
  body.light .node-label {{ stroke: #f3ead6; }}
  body.light .edge-arc-label {{ fill: #5e151d; stroke: #f3ead6; }}
  * {{ box-sizing: border-box; }}
  ::selection {{ background: var(--gold); color: #120d0c; }}
  ::-webkit-scrollbar {{ width: 7px; height: 7px; }}
  ::-webkit-scrollbar-thumb {{ background: var(--line); border-radius: 99px; }}
  ::-webkit-scrollbar-track {{ background: transparent; }}
  html, body {{ margin: 0; height: 100%; overflow: hidden; background: var(--bg); color: var(--ink); font-family: var(--font-ui); -webkit-font-smoothing: antialiased; }}
  body {{ display: flex; flex-direction: column; }}
  :focus-visible {{ outline: 2px solid var(--gold); outline-offset: 2px; }}

  /* Top Header */
  header {{
    height: 56px; display: flex; align-items: center; gap: 12px; padding: 0 16px;
    background: var(--panel); backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
    border-bottom: 1px solid var(--line); z-index: 30;
  }}
  .brand {{ display: flex; align-items: center; gap: 8px; text-decoration: none; color: inherit; cursor: pointer; }}
  .brand svg {{ width: 26px; height: 26px; flex-shrink: 0; }}
  .brand-title {{ font-family: var(--font-display); font-size: 23px; font-weight: 600; color: var(--gold-hi); letter-spacing: -0.015em; line-height: 1; }}
  .tabs {{ display: flex; gap: 4px; margin-left: 8px; padding: 4px; border-radius: 10px; background: var(--card); border: 1px solid var(--line-subtle); }}
  .tab {{
    padding: 6px 14px; border-radius: 7px; border: 0; background: transparent;
    color: var(--muted); cursor: pointer; font-family: var(--font-ui); font-size: 12px; font-weight: 500;
    white-space: nowrap; transition: color 180ms var(--ease), background-color 200ms var(--ease);
  }}
  .tab:hover {{ color: var(--ink); }}
  .tab.active {{ background: var(--vermilion); color: #fff6e2; font-weight: 600; }}
  .spacer {{ flex: 1; }}
  .cmd-trigger {{
    display: flex; align-items: center; gap: 8px; width: auto; min-width: 195px; padding: 6px 11px;
    border-radius: 9px; border: 1px solid var(--line); background: var(--card); color: var(--muted);
    cursor: pointer; font-size: 12px; transition: border-color 180ms var(--ease), color 180ms var(--ease);
  }}
  .cmd-trigger:hover {{ border-color: var(--gold); color: var(--ink); }}
  .kbd {{ margin-left: auto; font-size: 10px; padding: 1px 6px; border-radius: 5px; border: 1px solid var(--line); color: var(--muted); font-variant-numeric: tabular-nums; }}
  .icon-btn {{
    display: inline-flex; align-items: center; justify-content: center; gap: 5px;
    height: 34px; padding: 0 10px; border-radius: 9px; border: 1px solid var(--line);
    background: var(--card); color: var(--ink); cursor: pointer; font-size: 12px; font-weight: 500;
    transition: border-color 160ms var(--ease), background 160ms var(--ease), transform 120ms var(--ease);
  }}
  .icon-btn:hover {{ border-color: var(--gold); background: var(--card-hover); }}
  .icon-btn:active {{ transform: scale(0.96); }}
  #mobile-toggle {{ display: none; }}

  /* App Shell */
  #app {{ flex: 1; display: flex; position: relative; overflow: hidden; }}
  .main-pane {{ flex: 1; position: relative; overflow: hidden; display: none; }}
  .main-pane.active {{ display: flex; flex-direction: column; animation: paneIn 260ms var(--ease); }}
  @keyframes paneIn {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}

  /* Full-bleed Celestial Observatory Stage */
  #tree-pane {{ background: radial-gradient(ellipse at 50% 44%, #17142c 0%, #0b0a1a 56%, #070610 100%); }}
  body.light #tree-pane {{ background: var(--bg-canvas); }}
  #globe {{ position: absolute; inset: 0; width: 100%; height: 100%; z-index: 1; }}
  .scene-nav-info {{ display: none !important; }}
  svg#svg {{ position: absolute; inset: 0; width: 100%; height: 100%; display: block; cursor: grab; touch-action: none; z-index: 2; }}
  body.mode-3d svg#svg {{ display: none; }}
  body:not(.mode-3d) #globe {{ display: none; }}
  svg#svg:active {{ cursor: grabbing; }}
  .cluster-ring {{ fill: rgba(223, 169, 59, 0.025); stroke: var(--line); stroke-dasharray: 4 7; transition: opacity 320ms var(--ease); }}
  .cluster-label {{ font-family: var(--font-display); font-size: 28px; font-weight: 600; fill: var(--gold); opacity: 0.55; letter-spacing: 0.06em; pointer-events: none; }}
  body.light .cluster-label {{ opacity: 0.72; }}
  .edge-path {{ fill: none; transition: opacity 240ms var(--ease), stroke-width 200ms var(--ease); stroke-linecap: round; }}
  .edge-path.path-flow {{ stroke-dasharray: 10 8; animation: flowDash 1.1s linear infinite; }}
  @keyframes flowDash {{ to {{ stroke-dashoffset: -36; }} }}
  .edge-arc-label {{ font-family: var(--font-ui); font-size: 10.5px; font-weight: 600; fill: var(--gold-hi); pointer-events: none; paint-order: stroke; stroke: var(--bg); stroke-width: 4px; stroke-linejoin: round; }}
  .node-g {{ cursor: pointer; transition: opacity 240ms var(--ease); }}
  .node-core {{ transition: r 220ms var(--ease), stroke-width 200ms var(--ease), filter 220ms var(--ease); }}
  .node-ring {{ fill: none; stroke: var(--gold-hi); stroke-width: 2; opacity: 0; transition: opacity 260ms var(--ease); }}
  .node-g.is-selected .node-ring {{ opacity: 0.9; animation: pulseRing 2.6s ease-in-out infinite; }}
  @keyframes pulseRing {{ 0%, 100% {{ transform: scale(1); opacity: 0.85; }} 50% {{ transform: scale(1.22); opacity: 0.25; }} }}
  .node-label {{ font-family: var(--font-display); font-weight: 600; fill: var(--ink); pointer-events: none; text-anchor: middle; transition: opacity 220ms var(--ease); paint-order: stroke; stroke: var(--bg); stroke-width: 3.5px; stroke-linejoin: round; }}

  /* Floating Hover Tooltip Card */
  #hover-card {{
    position: absolute; pointer-events: none; opacity: 0; transform: translateY(6px) scale(0.97);
    transition: opacity 150ms var(--ease), transform 180ms var(--ease);
    display: flex; gap: 10px; align-items: center; max-width: 280px;
    padding: 9px 11px; border-radius: 12px; background: var(--panel); backdrop-filter: blur(16px);
    border: 1px solid var(--gold); box-shadow: var(--shadow); z-index: 26;
  }}
  #hover-card.show {{ opacity: 1; transform: translateY(0) scale(1); }}
  #hover-sprite {{ width: 52px; height: 68px; flex-shrink: 0; background: var(--card); border-radius: 8px; display: flex; align-items: center; justify-content: center; overflow: hidden; }}
  #hover-sprite svg {{ width: 48px; height: 64px; }}
  #hover-meta {{ min-width: 0; }}
  #hover-title {{ font-family: var(--font-display); font-size: 17px; font-weight: 700; color: var(--gold-hi); line-height: 1.1; }}
  #hover-sub {{ font-size: 11px; color: var(--muted); margin-top: 3px; line-height: 1.35; }}

  /* Floating Top Yuga Filter Bar — shifts smoothly when Inspector opens on desktop */
  #yuga-bar {{
    position: absolute; top: 12px; left: 50%; transform: translateX(-50%);
    display: flex; align-items: center; gap: 4px; padding: 4px; border-radius: 99px;
    background: var(--panel); backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
    border: 1px solid var(--line); box-shadow: var(--shadow); z-index: 21;
    max-width: calc(100% - 24px); overflow-x: auto; scrollbar-width: none;
    transition: left 340ms var(--ease), max-width 340ms var(--ease);
  }}
  #yuga-bar::-webkit-scrollbar {{ display: none; }}
  @media (min-width: 901px) {{
    body.inspector-open #yuga-bar {{ left: calc((100% - 360px) / 2); max-width: calc(100% - 384px); }}
    body.inspector-open #dock {{ left: calc((100% - 360px) / 2); max-width: calc(100% - 384px); }}
    body.inspector-open #minimap-wrap {{ opacity: 0; pointer-events: none; }}
  }}
  .ypill {{
    padding: 5px 11px; border-radius: 99px; border: 1px solid transparent; background: transparent;
    color: var(--muted); font-family: var(--font-ui); font-size: 11.5px; font-weight: 500;
    cursor: pointer; white-space: nowrap; transition: background-color 180ms var(--ease), color 180ms var(--ease), border-color 180ms var(--ease);
  }}
  .ypill:hover {{ color: var(--ink); background: var(--card-hover); }}
  .ypill.active {{ background: rgba(220, 166, 60, 0.16); border-color: var(--line-strong); color: var(--gold-hi); font-weight: 600; }}
  body.light .ypill.active {{ background: rgba(154, 102, 15, 0.14); border-color: var(--line-strong); color: #5c1921; }}
  .ypill span {{ opacity: 0.7; font-size: 10px; font-variant-numeric: tabular-nums; margin-left: 4px; }}
  #left-rail {{
    position: absolute; top: 58px; left: 12px; bottom: 108px; width: 280px;
    display: flex; flex-direction: column; gap: 8px; padding: 12px;
    background: var(--panel); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
    border: 1px solid var(--line); border-radius: 14px; box-shadow: var(--shadow);
    overflow-y: auto; z-index: 20; transition: transform 320ms var(--ease), opacity 240ms var(--ease);
  }}
  #left-rail.collapsed {{ transform: translateX(calc(-100% - 20px)); opacity: 0; pointer-events: none; }}
  .rail-head {{ display: flex; align-items: center; justify-content: space-between; gap: 6px; }}
  .rail-title {{ font-size: 12px; font-weight: 700; color: var(--gold-hi); }}
  .stat-line {{ font-size: 11px; color: var(--muted); font-variant-numeric: tabular-nums; }}
  input, select, textarea {{
    width: 100%; padding: 7px 10px; border-radius: 8px; border: 1px solid var(--line);
    background: var(--card); color: var(--ink); font-family: var(--font-ui); font-size: 12px;
    transition: border-color 160ms var(--ease);
  }}
  input:hover, select:hover, textarea:hover {{ border-color: var(--gold); }}
  .row {{ display: flex; gap: 6px; }}
  .btn {{
    width: 100%; padding: 7px 11px; border-radius: 8px; border: 1px solid var(--gold);
    background: var(--vermilion); color: #fff6e2; font-family: var(--font-ui); font-size: 12px;
    font-weight: 600; cursor: pointer; transition: filter 150ms var(--ease), transform 120ms var(--ease);
  }}
  .btn:hover {{ filter: brightness(1.1); }}
  .btn:active {{ transform: scale(0.97); }}
  .btn.sec {{ background: var(--card); border-color: var(--line); color: var(--ink); }}
  .btn.sec:hover {{ border-color: var(--gold); background: var(--card-hover); }}
  .group-box {{ background: var(--card); border: 1px solid var(--line-subtle); border-radius: 10px; padding: 10px; display: flex; flex-direction: column; gap: 7px; }}
  #path-out {{ font-size: 11.5px; color: var(--gold-hi); line-height: 1.48; }}

  /* Floating Right Inspector Sheet — Enterprise Dossier */
  #inspector {{
    --node-accent: var(--gold);
    position: absolute; top: 12px; right: 12px; bottom: 16px; width: 372px; max-width: calc(100vw - 24px);
    padding: 0; border-radius: 18px; background: var(--panel); backdrop-filter: blur(24px);
    -webkit-backdrop-filter: blur(24px); border: 1px solid var(--line);
    border-top-color: var(--node-accent);
    box-shadow: var(--shadow), inset 0 1px 0 rgba(255, 232, 148, 0.14);
    display: flex; flex-direction: column; overflow: hidden; z-index: 24;
    transform: translateX(calc(100% + 28px)) scale(0.985); opacity: 0; pointer-events: none;
    transition: transform 380ms cubic-bezier(0.22, 1, 0.36, 1), opacity 240ms ease;
  }}
  #inspector.open {{ transform: translateX(0) scale(1); opacity: 1; pointer-events: auto; }}
  .insp-sticky-head {{
    padding: 14px 16px 10px; border-bottom: 1px solid var(--line-subtle);
    background: linear-gradient(180deg, rgba(220,166,60,0.06) 0%, transparent 100%);
    flex-shrink: 0;
  }}
  .insp-scroll {{
    flex: 1; overflow-y: auto; padding: 14px 16px 18px;
    scrollbar-gutter: stable;
  }}
  #inspector.open .insp-scroll > * {{ animation: inspChildIn 360ms cubic-bezier(0.22, 1, 0.36, 1) both; }}
  #inspector.open .insp-scroll > *:nth-child(2) {{ animation-delay: 35ms; }}
  #inspector.open .insp-scroll > *:nth-child(3) {{ animation-delay: 70ms; }}
  #inspector.open .insp-scroll > *:nth-child(4) {{ animation-delay: 105ms; }}
  #inspector.open .insp-scroll > *:nth-child(n+5) {{ animation-delay: 135ms; }}
  @keyframes inspChildIn {{
    from {{ opacity: 0; transform: translateY(8px); }}
    to {{ opacity: 1; transform: translateY(0); }}
  }}
  @keyframes stageSpin {{ to {{ transform: rotate(360deg); }} }}
  .insp-head {{ display: flex; align-items: flex-start; justify-content: space-between; gap: 8px; }}
  .insp-title-wrap {{ min-width: 0; flex: 1; }}
  .insp-name-row {{ display: flex; align-items: center; gap: 7px; flex-wrap: wrap; }}
  .insp-name {{ font-family: var(--font-display); font-size: 27px; font-weight: 600; color: var(--gold-hi); line-height: 1.05; letter-spacing: -0.015em; }}
  .insp-hi {{ font-family: "Noto Serif Devanagari", serif; font-size: 13.5px; color: var(--muted); margin-top: 2px; }}
  .insp-meta {{ font-size: 11px; color: var(--muted); margin-top: 3px; line-height: 1.38; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .insp-head-actions {{ display: flex; gap: 4px; flex-shrink: 0; }}
  .insp-icon {{
    display: inline-flex; align-items: center; justify-content: center;
    width: 30px; height: 30px; padding: 0; border-radius: 8px;
    border: 1px solid var(--line-subtle); background: var(--card); color: var(--muted);
    cursor: pointer; transition: border-color 150ms var(--ease), color 150ms var(--ease), background 150ms var(--ease), transform 110ms var(--ease);
  }}
  .insp-icon:hover:not(:disabled) {{ border-color: var(--gold); color: var(--gold-hi); background: var(--card-hover); }}
  .insp-icon:active:not(:disabled) {{ transform: scale(0.94); }}
  .insp-icon:disabled {{ opacity: 0.32; cursor: not-allowed; }}
  .insp-icon.saved {{ color: var(--gold-hi); border-color: var(--gold); background: rgba(220,166,60,0.14); }}
  .prov-badge {{
    display: inline-flex; align-items: center; gap: 4px; font-size: 9.5px; font-weight: 700;
    letter-spacing: 0.04em; text-transform: uppercase; padding: 2px 7px; border-radius: 99px;
    border: 1px solid var(--line-subtle); background: var(--card); color: var(--muted);
  }}
  .prov-badge::before {{ content: ""; width: 6px; height: 6px; border-radius: 50%; background: currentColor; }}
  .prov-badge.verified {{ color: #4ec992; border-color: rgba(78,201,146,0.38); background: rgba(78,201,146,0.10); }}
  .prov-badge.tradition {{ color: #e8b85c; border-color: rgba(232,184,92,0.38); background: rgba(232,184,92,0.10); }}
  body.light .prov-badge.verified {{ color: #19744d; border-color: rgba(25,116,77,0.35); background: rgba(25,116,77,0.08); }}
  body.light .prov-badge.tradition {{ color: #8c5a08; border-color: rgba(140,90,8,0.35); background: rgba(140,90,8,0.08); }}
  .sprite-stage {{
    position: relative; display: flex; align-items: center; justify-content: center;
    height: 206px; border-radius: 14px; margin: 0 0 11px;
    background:
      radial-gradient(circle at 50% 48%, color-mix(in srgb, var(--node-accent) 22%, transparent) 0%, color-mix(in srgb, var(--node-accent) 6%, transparent) 44%, transparent 68%),
      repeating-radial-gradient(circle at 50% 48%, transparent 0 42px, rgba(220, 166, 60, 0.07) 42px 43px),
      var(--card);
    border: 1px solid var(--line-subtle); overflow: hidden;
    box-shadow: inset 0 1px 0 rgba(255, 232, 148, 0.10), inset 0 -18px 34px rgba(0, 0, 0, 0.16);
  }}
  body.light .sprite-stage {{
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.6), inset 0 -12px 24px rgba(68,44,24,0.07);
  }}
  .sprite-stage::before {{
    content: ""; position: absolute; width: 270px; height: 270px; border-radius: 50%;
    background: conic-gradient(from 0deg, transparent 0deg 65deg, rgba(220, 166, 60, 0.14) 95deg, transparent 130deg 245deg, rgba(220, 166, 60, 0.10) 275deg, transparent 310deg);
    animation: stageSpin 24s linear infinite; pointer-events: none;
  }}
  .stage-hud {{
    position: absolute; bottom: 8px; left: 8px; right: 8px; z-index: 3;
    display: flex; justify-content: space-between; align-items: center; pointer-events: none;
  }}
  .stage-pill {{
    pointer-events: auto; display: inline-flex; align-items: center; gap: 4px;
    padding: 3px 9px; border-radius: 99px; font-size: 10.5px; font-weight: 600;
    color: var(--ink); background: var(--panel); border: 1px solid var(--line);
    backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
    cursor: pointer; transition: border-color 140ms var(--ease), color 140ms var(--ease), transform 110ms var(--ease);
  }}
  .stage-pill svg {{ width: 12px; height: 12px; flex-shrink: 0; display: block; }}
  .stage-pill:hover {{ border-color: var(--gold); color: var(--gold-hi); }}
  .stage-pill:active {{ transform: scale(0.95); }}
  #insp-stage > svg {{ position: relative; z-index: 1; width: 152px; height: 192px; filter: drop-shadow(0 10px 18px rgba(0,0,0,0.28)); animation: spriteReveal 420ms cubic-bezier(0.22, 1, 0.36, 1); }}
  @keyframes spriteReveal {{ from {{ opacity: 0; transform: scale(0.90) translateY(10px); }} to {{ opacity: 1; transform: scale(1) translateY(0); }} }}
  @keyframes spriteBreath {{ 0%, 100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-2.5px); }} }}
  @keyframes haloPulse {{ 0%, 100% {{ opacity: 0.85; }} 50% {{ opacity: 1; }} }}
  #insp-stage > svg [data-part="torso"],
  #insp-stage > svg [data-part="head"],
  #insp-stage > svg [data-part="arm-right"],
  #insp-stage > svg [data-part="arm-left"],
  #insp-stage > svg [data-part="arms-back"],
  #insp-stage > svg [data-part="prop"] {{ animation: spriteBreath 4.2s ease-in-out infinite; }}
  #insp-stage > svg [data-part="halo"] {{ animation: haloPulse 3.6s ease-in-out infinite; }}
  @media (prefers-reduced-motion: reduce) {{
    #inspector, #inspector.open .insp-scroll > *, .sprite-stage::before, #insp-stage > svg, #insp-stage > svg [data-part], .insp-tab-pane {{ animation: none !important; transition-duration: 0.01ms !important; }}
  }}
  .insp-actions {{ display: grid; grid-template-columns: 1fr 1fr 1.15fr; gap: 6px; margin-bottom: 12px; position: relative; }}
  .insp-act-btn {{
    display: inline-flex; align-items: center; justify-content: center; gap: 5px;
    height: 33px; padding: 0 10px; border-radius: 9px; border: 1px solid var(--line);
    background: var(--card); color: var(--ink); font-family: var(--font-ui); font-size: 11.5px; font-weight: 600;
    cursor: pointer; white-space: nowrap;
    transition: border-color 150ms var(--ease), background 150ms var(--ease), transform 110ms var(--ease);
  }}
  .insp-act-btn:hover {{ border-color: var(--gold); background: var(--card-hover); }}
  .insp-act-btn:active {{ transform: scale(0.97); }}
  .insp-act-btn.primary {{
    background: rgba(220, 166, 60, 0.16); border-color: var(--gold); color: var(--gold-hi);
  }}
  body.light .insp-act-btn.primary {{ background: rgba(154, 102, 15, 0.12); color: #5c1921; }}
  .insp-export-wrap {{ position: relative; }}
  .insp-export-menu {{
    display: none; position: absolute; right: 0; top: calc(100% + 6px); min-width: 170px;
    padding: 5px; border-radius: 11px; background: var(--panel-solid);
    border: 1px solid var(--line-strong); box-shadow: var(--shadow); z-index: 40;
    animation: fadeIn 140ms var(--ease);
  }}
  .insp-export-menu.open {{ display: flex; flex-direction: column; gap: 2px; }}
  .insp-menu-item {{
    display: flex; align-items: center; justify-content: space-between; width: 100%;
    padding: 7px 10px; border-radius: 7px; border: 0; background: transparent;
    color: var(--ink); font-family: var(--font-ui); font-size: 11.5px; font-weight: 500;
    cursor: pointer; text-align: left; transition: background 120ms ease, color 120ms ease;
  }}
  .insp-menu-item:hover {{ background: var(--card-hover); color: var(--gold-hi); }}
  .insp-menu-item span {{ font-size: 10px; color: var(--muted); }}
  .insp-tabs {{
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 3px;
    padding: 3px; border-radius: 10px; background: var(--card); border: 1px solid var(--line-subtle);
    margin-bottom: 12px;
  }}
  .insp-tab {{
    padding: 6px 6px; border-radius: 7px; border: 0; background: transparent;
    color: var(--muted); font-family: var(--font-ui); font-size: 11.5px; font-weight: 600;
    cursor: pointer; white-space: nowrap; transition: background 160ms var(--ease), color 160ms var(--ease);
  }}
  .insp-tab:hover {{ color: var(--ink); }}
  .insp-tab.active {{ background: var(--vermilion); color: #fff6e2; }}
  .insp-tab-pane {{ display: none; }}
  .insp-tab-pane.active {{ display: block; animation: paneIn 200ms var(--ease); }}
  .insp-kpi-row {{
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin: 10px 0 12px;
  }}
  .insp-kpi {{
    padding: 8px 6px; border-radius: 10px; background: var(--card); border: 1px solid var(--line-subtle);
    text-align: center;
  }}
  .insp-kpi-val {{ font-family: var(--font-display); font-size: 20px; font-weight: 700; color: var(--gold-hi); line-height: 1.05; }}
  .insp-kpi-lbl {{ font-size: 9.5px; font-weight: 600; letter-spacing: 0.05em; text-transform: uppercase; color: var(--muted); margin-top: 2px; }}
  .insp-bio {{ font-size: 12.5px; line-height: 1.56; color: var(--ink); margin: 0 0 10px; }}
  .insp-callout {{
    padding: 9px 11px; border-radius: 10px; border: 1px solid var(--line-subtle);
    border-left: 3px solid var(--gold); background: var(--card);
    font-size: 12px; line-height: 1.48; color: var(--muted); margin-bottom: 10px;
  }}
  .insp-callout b {{ color: var(--ink); }}
  .insp-dl {{ display: flex; flex-direction: column; gap: 0; border-radius: 10px; border: 1px solid var(--line-subtle); background: var(--card); overflow: hidden; margin-bottom: 10px; }}
  .insp-dl-row {{ display: grid; grid-template-columns: 82px 1fr; gap: 8px; padding: 8px 10px; border-bottom: 1px solid var(--line-subtle); font-size: 11.5px; line-height: 1.42; }}
  .insp-dl-row:last-child {{ border-bottom: 0; }}
  .insp-dl-k {{ font-weight: 600; color: var(--muted); font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.04em; padding-top: 1px; }}
  .insp-dl-v {{ color: var(--ink); }}
  .rel-filter {{
    width: 100%; height: 32px; padding: 0 10px; margin-bottom: 8px; border-radius: 8px;
    border: 1px solid var(--line-subtle); background: var(--card); color: var(--ink);
    font-family: var(--font-ui); font-size: 11.5px;
  }}
  .rel-filter:focus {{ outline: none; border-color: var(--gold); }}
  .chip {{
    display: inline-flex; align-items: center; font-size: 10.5px; font-weight: 600;
    padding: 3px 9px; border-radius: 99px; border: 1px solid var(--line);
    background: var(--card); color: var(--ink); margin: 0 4px 4px 0;
    transition: border-color 160ms var(--ease), transform 140ms var(--ease);
  }}
  .chip:hover {{ border-color: var(--gold); transform: translateY(-1px); }}
  .chip.gold {{ border-color: var(--gold); color: var(--gold-hi); background: rgba(220, 166, 60, 0.10); }}
  .rel-row {{
    position: relative; padding: 9px 10px 9px 12px; border-radius: 10px; border: 1px solid var(--line-subtle); cursor: pointer;
    margin-bottom: 6px; background: var(--card); overflow: hidden;
    transition: border-color 180ms cubic-bezier(0.22, 1, 0.36, 1), background 180ms ease, transform 180ms cubic-bezier(0.22, 1, 0.36, 1);
  }}
  .rel-row::before {{
    content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 3px;
    background: var(--rel-col, var(--gold)); transform: scaleY(0); transform-origin: center;
    transition: transform 200ms cubic-bezier(0.22, 1, 0.36, 1);
  }}
  .rel-row:hover {{ border-color: var(--gold); background: var(--card-hover); transform: translateX(3px); }}
  .rel-row:hover::before {{ transform: scaleY(1); }}
  .rel-head {{ display: flex; align-items: center; justify-content: space-between; gap: 6px; font-size: 12px; }}
  .rel-tag {{
    font-size: 9.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em;
    padding: 1.5px 6px; border-radius: 99px; color: var(--ink);
    background: color-mix(in srgb, var(--rel-col, var(--gold)) 20%, transparent);
    border: 1px solid color-mix(in srgb, var(--rel-col, var(--gold)) 45%, transparent);
  }}
  .rel-dot {{ display: inline-block; width: 7px; height: 7px; border-radius: 50%; margin-right: 5px; vertical-align: middle; }}
  .sec-h {{ font-size: 11px; font-weight: 700; letter-spacing: 0.05em; text-transform: uppercase; color: var(--gold-hi); margin: 12px 0 6px; }}
  .deed-list {{ margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 6px; font-size: 12px; line-height: 1.46; }}
  .deed-list li {{ padding: 7px 10px; border-radius: 8px; background: var(--card); border: 1px solid var(--line-subtle); }}
  .insp-empty {{ padding: 18px 12px; text-align: center; font-size: 12px; color: var(--muted); border: 1px dashed var(--line); border-radius: 10px; }}
  .insp-source {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 8px 10px; border-radius: 9px; background: var(--card); border: 1px solid var(--line-subtle); font-size: 11px; color: var(--muted); }}
  .insp-source a {{ color: var(--gold-hi); text-decoration: none; font-weight: 600; }}
  .insp-source a:hover {{ text-decoration: underline; }}

  /* Floating Bottom Graph Toolbar + Legend */
  #dock {{
    position: absolute; bottom: 16px; left: 50%; transform: translateX(-50%);
    display: flex; flex-direction: column; align-items: center; gap: 8px; z-index: 21;
    max-width: calc(100% - 210px); transition: left 340ms var(--ease), max-width 340ms var(--ease);
  }}
  .toolbar {{
    display: flex; align-items: center; gap: 4px; padding: 4px; border-radius: 12px;
    background: var(--panel); backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
    border: 1px solid var(--line); box-shadow: var(--shadow); flex-wrap: nowrap;
  }}
  .tbtn {{
    padding: 6px 10px; border-radius: 8px; border: 1px solid transparent; background: transparent;
    color: var(--muted); font-family: var(--font-ui); font-size: 11.5px; font-weight: 500;
    cursor: pointer; white-space: nowrap; transition: background-color 160ms var(--ease), color 160ms var(--ease), border-color 160ms var(--ease);
  }}
  .tbtn:hover {{ color: var(--ink); background: var(--card-hover); }}
  .tbtn.active {{ background: rgba(220, 166, 60, 0.16); border-color: var(--line-strong); color: var(--gold-hi); font-weight: 600; }}
  .tbtn[data-layout].active {{ background: var(--vermilion); border-color: transparent; color: #fff6e2; font-weight: 600; }}
  body.light .tbtn.active {{ background: rgba(154, 102, 15, 0.14); border-color: var(--line-strong); color: #5c1921; }}
  body.light .tbtn[data-layout].active {{ background: var(--vermilion); color: #fff6e2; }}
  .tsep {{ width: 1px; height: 18px; background: var(--line); margin: 0 2px; }}
  .legend {{
    display: flex; gap: 4px; flex-wrap: wrap; justify-content: center; padding: 4px 10px;
    border-radius: 99px; background: var(--panel); backdrop-filter: blur(16px);
    border: 1px solid var(--line-subtle);
  }}
  .trad-dot {{ display: inline-block; width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; }}
  .leg-pill {{
    display: inline-flex; align-items: center; gap: 5px; padding: 2px 8px; border-radius: 99px;
    border: 1px solid transparent; background: transparent; color: var(--ink);
    font-size: 10.5px; font-weight: 500; cursor: pointer; opacity: 0.88;
    transition: opacity 150ms var(--ease), border-color 150ms var(--ease);
  }}
  .leg-pill:hover {{ border-color: var(--line); }}
  .leg-pill.off {{ opacity: 0.32; text-decoration: line-through; }}
  .leg-sw {{ width: 9px; height: 3px; border-radius: 2px; }}

  /* Minimap */
  #minimap-wrap {{
    position: absolute; bottom: 16px; right: 16px; width: 148px; height: 96px;
    border-radius: 10px; background: var(--panel); backdrop-filter: blur(16px);
    border: 1px solid var(--line); box-shadow: var(--shadow); overflow: hidden; z-index: 21; cursor: crosshair;
    transition: opacity 220ms var(--ease);
  }}
  #minimap {{ width: 100%; height: 100%; display: block; }}

  /* Command Palette */
  #cmd-backdrop {{
    position: fixed; inset: 0; background: rgba(6, 4, 4, 0.62); backdrop-filter: blur(5px);
    display: none; align-items: flex-start; justify-content: center; padding-top: 10vh; z-index: 60;
  }}
  #cmd-backdrop.open {{ display: flex; animation: fadeIn 150ms var(--ease); }}
  @keyframes fadeIn {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
  #cmd-box, #cmp-box {{
    width: min(560px, 92vw); background: var(--panel-solid); border: 1px solid var(--gold);
    border-radius: 14px; box-shadow: 0 28px 68px rgba(0, 0, 0, 0.62); overflow: hidden;
    animation: cmdPop 200ms var(--ease);
  }}
  #cmp-backdrop {{
    position: fixed; inset: 0; background: rgba(6, 4, 4, 0.66); backdrop-filter: blur(6px);
    display: none; align-items: center; justify-content: center; padding: 18px; z-index: 62;
  }}
  #cmp-backdrop.open {{ display: flex; animation: fadeIn 150ms var(--ease); }}
  #cmp-box {{ width: min(820px, 95vw); max-height: 88vh; overflow-y: auto; padding: 18px; }}
  .cmp-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-top: 12px; }}
  .cmp-col {{ background: var(--card); border: 1px solid var(--line-subtle); border-radius: 12px; padding: 12px; font-size: 12px; line-height: 1.5; }}
  @media (max-width: 680px) {{ .cmp-grid {{ grid-template-columns: 1fr; }} }}
  @keyframes cmdPop {{ from {{ opacity: 0; transform: translateY(-10px) scale(0.97); }} to {{ opacity: 1; transform: translateY(0) scale(1); }} }}
  #cmd-input {{ border: 0; border-bottom: 1px solid var(--line); border-radius: 0; padding: 14px 16px; font-size: 15px; background: transparent; }}
  #cmd-results {{ max-height: 360px; overflow-y: auto; padding: 6px; }}
  .cmd-item {{
    display: flex; align-items: center; gap: 10px; padding: 8px 10px; border-radius: 9px;
    cursor: pointer; transition: background 120ms var(--ease);
  }}
  .cmd-item:hover, .cmd-item.sel {{ background: var(--card-hover); }}
  .cmd-thumb {{ width: 34px; height: 42px; flex-shrink: 0; background: var(--card); border-radius: 6px; display: flex; align-items: center; justify-content: center; overflow: hidden; }}
  .cmd-thumb svg {{ width: 30px; height: 40px; }}

  /* Directory & Script -> Cast Panes */
  #dir-pane, #script-pane {{ padding: 18px 22px; overflow-y: auto; background: var(--bg); }}
  .dir-top {{ display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 12px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(196px, 1fr)); gap: 14px; }}
  .char-card {{
    background: var(--panel-solid); border: 1px solid var(--line-subtle); border-radius: 13px;
    padding: 11px; cursor: pointer; transition: border-color 180ms var(--ease), box-shadow 200ms var(--ease);
  }}
  .char-card:hover {{ border-color: var(--gold); box-shadow: var(--shadow); }}
  .char-card:hover .sprite-box svg {{ transform: translateY(-3px) scale(1.03); }}
  .sprite-box {{
    height: 158px; display: flex; align-items: center; justify-content: center;
    background:
      radial-gradient(circle at 50% 44%, rgba(220, 166, 60, 0.12), transparent 64%),
      repeating-radial-gradient(circle at 50% 44%, transparent 0 36px, rgba(220, 166, 60, 0.06) 36px 37px),
      var(--card);
    border: 1px solid var(--line-subtle); border-radius: 9px; margin-bottom: 10px; overflow: hidden;
  }}
  .sprite-box svg {{ max-height: 148px; width: auto; height: 148px; transition: transform 240ms var(--ease); }}
  .pager {{ display: flex; gap: 10px; align-items: center; justify-content: center; margin: 18px 0 8px; font-size: 12px; font-variant-numeric: tabular-nums; }}
  .pager button {{ width: auto; padding: 7px 15px; }}

  @media (max-width: 900px) {{
    #mobile-toggle {{ display: inline-flex; }}
    .cmd-trigger {{ min-width: 0; padding: 0 9px; height: 34px; }}
    .cmd-trigger .cmd-lbl, .cmd-trigger .kbd {{ display: none; }}
    #left-rail {{ top: 8px; left: 8px; bottom: 8px; width: min(320px, 88vw); }}
    #inspector {{ top: auto; left: 8px; right: 8px; bottom: 8px; width: auto; max-height: 62vh; transform: translateY(calc(100% + 18px)); }}
    #inspector.open {{ transform: translateY(0); }}
    #minimap-wrap, .legend {{ display: none; }}
    #dock {{ bottom: 10px; max-width: calc(100% - 16px); }}
    .brand-title {{ font-size: 19px; }}
  }}
  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation-duration: 0.01ms !important; animation-iteration-count: 1 !important; transition-duration: 0.01ms !important; }}
  }}
</style>
</head>
<body>
<header>
  <button class="icon-btn" id="mobile-toggle" aria-label="Toggle filters panel">
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="4" y1="6" x2="20" y2="6"/><line x1="4" y1="12" x2="20" y2="12"/><line x1="4" y1="18" x2="20" y2="18"/></svg>
  </button>
  <div class="brand" id="brand-home" title="Reset view">
    <svg viewBox="0 0 32 32" fill="none"><circle cx="16" cy="16" r="13" stroke="currentColor" stroke-width="1.6" stroke-dasharray="3 3" style="color:var(--gold)"/><path d="M16 6 L20 14 L16 26 L12 14 Z" fill="var(--vermilion)" stroke="var(--gold)" stroke-width="1.4"/><circle cx="16" cy="14" r="2.6" fill="var(--gold-hi)"/></svg>
    <span class="brand-title">Mythopedia</span>
  </div>
  <nav class="tabs" role="tablist">
    <button class="tab active" data-tab="tree-pane" role="tab">Atlas</button>
    <button class="tab" data-tab="dir-pane" id="dir-tab-btn" role="tab">Directory</button>
    <button class="tab" data-tab="script-pane" role="tab">Script → Cast</button>
    <button class="tab" data-tab="scene-pane" role="tab">Scene</button>
  </nav>
  <div class="spacer"></div>
  <button class="cmd-trigger" id="cmd-open-btn" aria-label="Search characters">
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><line x1="16.5" y1="16.5" x2="21" y2="21"/></svg>
    <span class="cmd-lbl" id="cmd-lbl">Search characters</span>
    <span class="kbd">⌘K</span>
  </button>
  <button class="icon-btn" id="cmp-open-btn" title="Compare two characters">Compare</button>
  <button class="icon-btn" id="theme-btn" aria-label="Toggle theme" title="Toggle Dark / Parchment Light">
    <svg id="theme-ico" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
  </button>
</header>

<div id="app">
  <!-- Main Animated Graph Atlas -->
  <main class="main-pane active" id="tree-pane">
    <div id="globe" aria-label="3D celestial sphere relationship graph"></div>
    <svg id="svg" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Interactive Hindu mythology relationship graph"></svg>
    <div id="yuga-bar" role="group" aria-label="Filter by Yuga"></div>

    <aside id="left-rail" aria-label="Filters and shortest path">
      <div class="rail-head">
        <span class="rail-title">Filters &amp; Path</span>
        <button class="icon-btn" id="rail-close" style="height:26px;padding:0 7px" aria-label="Hide panel"><svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg></button>
      </div>
      <div class="stat-line" id="counts"></div>
      <input id="search" placeholder="Filter name, IAST, Devanagari…" />
      <div class="row">
        <select id="trad"><option value="">All traditions</option></select>
        <select id="realm-sel"><option value="">All realms</option></select>
      </div>
      <div class="row">
        <select id="yuga-sel"><option value="">All yugas</option></select>
        <select id="race-sel"><option value="">All races</option></select>
      </div>
      <select id="verified-sel">
        <option value="">All appearance sources</option>
        <option value="scripture_verified">Scripture verified</option>
        <option value="tradition_default">Tradition default</option>
        <option value="race_fallback">Race fallback</option>
      </select>
      <div class="group-box">
        <div class="rail-title">Find Connection</div>
        <div class="row">
          <input id="from-inp" placeholder="From…" list="node-list" />
          <input id="to-inp" placeholder="To…" list="node-list" />
        </div>
        <button class="btn" id="find-btn">Trace Lineage Path</button>
        <div id="path-out"></div>
        <datalist id="node-list"></datalist>
      </div>
      <div class="row">
        <button class="btn sec" id="export-svg-btn">Export SVG</button>
        <button class="btn sec" id="export-png-btn">Export PNG</button>
      </div>
    </aside>

    <section id="inspector" aria-label="Character inspector"></section>

    <div id="hover-card">
      <div id="hover-sprite"></div>
      <div id="hover-meta">
        <div id="hover-title"></div>
        <div id="hover-sub"></div>
      </div>
    </div>

    <div id="dock">
      <div class="toolbar">
        <button class="tbtn" id="rail-toggle" title="Toggle Filters">Filters</button>
        <div class="tsep"></div>
        <button class="tbtn active" data-layout="sphere3d">3D Sphere</button>
        <button class="tbtn" data-layout="tradition">Constellation</button>
        <button class="tbtn" data-layout="yuga">Yuga Timeline</button>
        <button class="tbtn" data-layout="ego">Radial Focus</button>
        <button class="tbtn" id="spin-btn" title="Toggle 3D auto-rotation">Spin</button>
        <div class="tsep"></div>
        <button class="tbtn" data-hops="0">All</button>
        <button class="tbtn" data-hops="1">1-Hop</button>
        <button class="tbtn" data-hops="2">2-Hop</button>
        <div class="tsep"></div>
        <button class="tbtn" id="zoom-out" title="Zoom out">−</button>
        <button class="tbtn" id="zoom-fit" title="Fit view">Fit</button>
        <button class="tbtn" id="zoom-in" title="Zoom in">+</button>
        <button class="tbtn" id="reset-btn" title="Reset (Esc)">Reset</button>
      </div>
      <div class="legend" id="legend"></div>
    </div>

    <div id="minimap-wrap" title="Click to navigate graph">
      <svg id="minimap" viewBox="-1200 -960 2400 1920"></svg>
    </div>
  </main>

  <!-- Full Directory (ALL 1,938!) -->
  <main class="main-pane" id="dir-pane">
    <div class="dir-top">
      <input id="dir-search" placeholder="Search name, IAST, Devanagari" style="max-width:340px" />
      <select id="dir-trad" style="max-width:160px"><option value="">All traditions</option></select>
      <select id="dir-yuga" style="max-width:155px"><option value="">All yugas</option></select>
      <select id="dir-race" style="max-width:155px"><option value="">All races</option></select>
      <select id="dir-ver" style="max-width:165px"><option value="">All statuses</option><option value="scripture_verified">Scripture verified</option><option value="race_fallback">Race fallback</option><option value="__saved__">Saved bookmarks</option></select>
      <span class="stat-line" id="dir-count"></span>
    </div>
    <div class="grid" id="dir-grid"></div>
    <div class="pager">
      <button class="btn sec" id="prev-page">Prev</button>
      <span id="page-info"></span>
      <button class="btn sec" id="next-page">Next</button>
    </div>
  </main>

  <!-- Script -> Cast & Reel Prompts -->
  <main class="main-pane" id="script-pane">
    <div class="group-box" style="max-width:920px">
      <div style="font-family:var(--font-display);font-size:24px;font-weight:700;color:var(--gold-hi)">Script → Cast, Sprites &amp; Reel Prompts</div>
      <div class="stat-line">Paste any English or Hindi mythology script to detect cast, preview SVG sprites, inspect lineage links, infer the biome/realm hint, and copy image prompts.</div>
      <input id="sc-title" placeholder="Story title (e.g. Hanuman & Ravana in Lanka)" />
      <textarea id="sc-text" rows="5">Hanuman leapt across the ocean to Lanka, met Sita, and faced Ravana's warriors to serve Rama.</textarea>
      <div class="row">
        <select id="sc-style" style="max-width:210px">
          <option value="scroll">Style: Scroll Cinema</option>
          <option value="miniature">Style: Pahari Miniature</option>
          <option value="cinematic">Style: Cinematic</option>
          <option value="3d">Style: Stylized 3D</option>
        </select>
        <button class="btn" id="sc-run-btn" style="max-width:200px">Analyze Script</button>
      </div>
    </div>
    <div id="sc-out" style="margin-top:14px;max-width:1180px"></div>
  <!-- Scene Composer -->
  <main class="main-pane" id="scene-pane">
    <div class="group-box" style="max-width:1080px">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap">
        <div>
          <div style="font-family:var(--font-display);font-size:24px;font-weight:700;color:var(--gold-hi)">Multi-Character Scene Composer</div>
          <div class="stat-line">Arrange 2–4 characters with custom facing and pedestals, then export one composite SVG or PNG.</div>
        </div>
        <div class="row" style="gap:6px">
          <button class="btn sec" id="scn-dl-svg" style="width:auto">Export SVG</button>
          <button class="btn" id="scn-dl-png" style="width:auto">Export PNG</button>
        </div>
      </div>
      <div class="row" id="scn-slots" style="flex-wrap:wrap;gap:8px;margin-top:6px"></div>
    </div>
    <div class="group-box" id="scn-preview" style="margin-top:12px;max-width:1080px;align-items:center;justify-content:center;min-height:360px;overflow:hidden"></div>
  </main>
</div>

<!-- Command Palette (Cmd+K / /) -->
<div id="cmd-backdrop" role="dialog" aria-modal="true" aria-label="Quick character search">
  <div id="cmd-box">
    <input id="cmd-input" placeholder="Jump to any character (Krishna, Vasiṣṭha, हनुमान, Varaha)…" />
    <div id="cmd-results"></div>
  </div>
</div>

<!-- Side-by-Side Compare Modal -->
<div id="cmp-backdrop" role="dialog" aria-modal="true" aria-label="Compare two characters">
  <div id="cmp-box">
    <div class="rail-head" style="margin-bottom:10px">
      <div style="font-family:var(--font-display);font-size:24px;font-weight:700;color:var(--gold-hi)">Compare Characters</div>
      <button class="icon-btn" id="cmp-close" style="height:28px;padding:0 8px" aria-label="Close compare"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg></button>
    </div>
    <div class="row">
      <input id="cmp-a" placeholder="First character (e.g. Rama)" list="all-char-list" value="Rama" />
      <input id="cmp-b" placeholder="Second character (e.g. Krishna)" list="all-char-list" value="Krishna" />
      <button class="btn" id="cmp-run" style="max-width:130px">Compare</button>
    </div>
    <datalist id="all-char-list"></datalist>
    <div id="cmp-path" class="group-box" style="margin-top:10px;font-size:12px"></div>
    <div class="cmp-grid" id="cmp-grid"></div>
  </div>
</div>

<script>
{svg_js}
const DATA = {payload};
const escHtml = s => String(s ?? "").replace(/[&<>"']/g, m => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[m]));
const REDUCED = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const TRAD_COLORS = {{
  Mahabharata:"#4a88e0", Ramayana:"#e8833a", Vishnu:"#38b6dc", Shiva:"#9bb8d6",
  Devi:"#e04f73", Puranas:"#c9983e", Upanishads:"#9f7be6", Vedas:"#e8c152",
  Asura:"#c4473d", Naga:"#3ab88c", Celestial:"#f0d9b5", Beast:"#7eb856", Core:"#dca63c"
}};
const REL_STYLE = {{
  parent_of:  {{ color:"#dfa93b", dash:"",      label:"Parent"  }},
  spouse_of:  {{ color:"#e06b8b", dash:"",      label:"Spouse"  }},
  sibling_of: {{ color:"#53b8a8", dash:"5 3",   label:"Sibling" }},
  guru_of:    {{ color:"#a98be0", dash:"",      label:"Guru"    }},
  avatar_of:  {{ color:"#5ca0f2", dash:"7 3",   label:"Avatar"  }},
  mount_of:   {{ color:"#e49b3a", dash:"3 3",   label:"Mount"   }},
  ally_of:    {{ color:"#6fb87d", dash:"",      label:"Ally"    }},
  rival_of:   {{ color:"#d44c54", dash:"8 4",   label:"Rival"   }},
  friend_of:  {{ color:"#7ccbc0", dash:"4 3",   label:"Friend"  }},
  created_by: {{ color:"#d9a949", dash:"2 3",   label:"Created" }}
}};
const YUGA_ORDER = ["Timeless","Satya Yuga","Treta Yuga","Dvapara Yuga","Kali Yuga","Multiple Yugas"];
const SYM = new Set(["spouse_of","sibling_of","ally_of","rival_of","friend_of"]);
const INV = {{parent_of:"child_of",guru_of:"disciple_of",avatar_of:"has_avatar",mount_of:"rides",created_by:"created"}};
const INV_LBL = {{parent_of:"Child of",guru_of:"Disciple of",avatar_of:"Has avatar / form",mount_of:"Rides (Vahana)",created_by:"Created"}};
const STYLE_PREFIX = {{
  miniature:"Ornate Indian Pahari/Rajasthani miniature painting, warm antique parchment grain, gold leaf trim, respectful traditional iconography",
  cinematic:"Dramatic cinematic lighting, volumetric sunbeams, atmospheric chiaroscuro, painterly epic realism, respectful depiction",
  scroll:"Shadow-puppet illuminated scroll cinema, backlit silhouettes, carved prabhamandala halo, floating serif aesthetic",
  "3d":"Stylized 3D animated character turnaround, clean studio rim lighting, faithful traditional jewelry and attire"
}};

const charMap = new Map(DATA.chars.map(c => [c.id, c]));
const nameIdx = new Map();
DATA.chars.forEach(c => {{
  nameIdx.set(c.id.toLowerCase(), c);
  if (c.name_hi) nameIdx.set(c.name_hi, c);
  if (c.name_iast) nameIdx.set(c.name_iast.toLowerCase(), c);
  (c.aliases||[]).forEach(a => {{ if (!nameIdx.has(a.toLowerCase())) nameIdx.set(a.toLowerCase(), c); }});
}});
const linkedNodes = DATA.chars.filter(c => c.linked);
const adj = new Map(linkedNodes.map(n => [n.id, []]));
DATA.edges.forEach(e => {{
  const lbl = e.relation_label || e.relation.replace(/_/g," ");
  adj.get(e.from)?.push({{from:e.from, to:e.to, rel:e.relation, rawRel:e.relation, label:lbl, desc:e.description||"", yuga:e.yuga||"", source:e.source}});
  const rr = SYM.has(e.relation) ? e.relation : (INV[e.relation] || e.relation);
  const rlbl = SYM.has(e.relation) ? lbl : (INV_LBL[e.relation] || rr.replace(/_/g," "));
  adj.get(e.to)?.push({{from:e.to, to:e.from, rel:rr, rawRel:e.relation, label:rlbl, desc:e.description||"", yuga:e.yuga||"", source:e.source}});
}});

// State
let layout = (typeof ForceGraph3D !== "undefined") ? "sphere3d" : "tradition"; // sphere3d | tradition | yuga | ego
let focusHops = 0;        // 0 | 1 | 2
let selected = null;
let hovered = null;
let pathNodes = new Set(), pathEdges = new Set();
let activeRelTypes = new Set(Object.keys(REL_STYLE));
let view = {{x:-1350, y:-1000, w:2700, h:2000}};
let animPos = new Map();
let targetPos = new Map();
let morphRaf = 0, camRaf = 0;
let G3D = null, nodes3d = [], links3d = [];
let opaqueSphereGeo = null, selRingGeo = null, collarRingGeo = null, eclipticBeadsGeo = null;
let matcapTexMap = {{}}, coronaTexDark = null, coronaTexLight = null;
let armillaryGroup = null, activeBeacon = null, beaconRaf = 0;
const opaqueNodeMats = new Map();
const labelTexCache = new Map();
const labelMatCache = new Map();
const coronaMats = new Map();
let collarMat = null, beadMat = null;
const nbrRingMats = new Map();
const selRingMats = new Map();

function getMatcapTex(kind) {{
  if (matcapTexMap[kind]) return matcapTexMap[kind];
  const T = window.THREE, sz = 256, c = document.createElement("canvas");
  c.width = sz; c.height = sz;
  const ctx = c.getContext("2d");
  ctx.fillStyle = kind === "matte" ? "#1e1f2b" : "#12121a";
  ctx.fillRect(0, 0, sz, sz);
  const g = ctx.createRadialGradient(sz * 0.34, sz * 0.29, sz * 0.04, sz * 0.50, sz * 0.50, sz * 0.50);
  if (kind === "solar") {{
    g.addColorStop(0.0, "#fffdf0");
    g.addColorStop(0.28, "#ffe79b");
    g.addColorStop(0.60, "#e8ad38");
    g.addColorStop(0.86, "#9c6014");
    g.addColorStop(0.96, "#ffe6a1");
    g.addColorStop(1.0, "#75440b");
  }} else if (kind === "matte") {{
    g.addColorStop(0.0, "#cfd3e0");
    g.addColorStop(0.35, "#9a9fb2");
    g.addColorStop(0.75, "#595e70");
    g.addColorStop(1.0, "#383c4a");
  }} else {{
    // Polished gemstone mineral matcap with crisp specular & Fresnel rim
    g.addColorStop(0.0, "#ffffff");
    g.addColorStop(0.18, "#f2f4fa");
    g.addColorStop(0.50, "#c2c6d4");
    g.addColorStop(0.80, "#505466");
    g.addColorStop(0.93, "#9aa2bc");
    g.addColorStop(1.0, "#3d4050");
  }}
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.arc(sz / 2, sz / 2, sz / 2, 0, Math.PI * 2); ctx.fill();
  if (kind !== "matte") {{
    const spec = ctx.createRadialGradient(sz * 0.33, sz * 0.27, 2, sz * 0.33, sz * 0.27, kind === "solar" ? sz * 0.26 : sz * 0.19);
    spec.addColorStop(0, kind === "solar" ? "rgba(255,252,228,0.92)" : "rgba(255,255,255,0.82)");
    spec.addColorStop(1, "rgba(255,255,255,0)");
    ctx.fillStyle = spec;
    ctx.beginPath(); ctx.arc(sz / 2, sz / 2, sz / 2, 0, Math.PI * 2); ctx.fill();
  }}
  const tex = new T.CanvasTexture(c);
  tex.needsUpdate = true;
  matcapTexMap[kind] = tex;
  return tex;
}}

function getCoronaTex(isLight) {{
  if (isLight && coronaTexLight) return coronaTexLight;
  if (!isLight && coronaTexDark) return coronaTexDark;
  const T = window.THREE, sz = 256, c = document.createElement("canvas");
  c.width = sz; c.height = sz;
  const ctx = c.getContext("2d");
  const g = ctx.createRadialGradient(sz / 2, sz / 2, sz * 0.12, sz / 2, sz / 2, sz * 0.50);
  if (isLight) {{
    g.addColorStop(0.0, "rgba(202, 138, 22, 0.52)");
    g.addColorStop(0.42, "rgba(202, 138, 22, 0.20)");
    g.addColorStop(1.0, "rgba(202, 138, 22, 0)");
  }} else {{
    g.addColorStop(0.0, "rgba(255, 228, 140, 0.72)");
    g.addColorStop(0.36, "rgba(220, 166, 60, 0.30)");
    g.addColorStop(0.70, "rgba(178, 92, 42, 0.10)");
    g.addColorStop(1.0, "rgba(220, 166, 60, 0)");
  }}
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, sz, sz);
  const tex = new T.CanvasTexture(c);
  tex.needsUpdate = true;
  if (isLight) coronaTexLight = tex; else coronaTexDark = tex;
  return tex;
}}

function getNameBadgeSprite(n, borderHex, isLight) {{
  const T = window.THREE, text = n.id, sub = n.name_hi || "";
  const key = text + "|" + sub + "|" + borderHex + "|" + (isLight ? "L" : "D");
  let tex = labelTexCache.get(key);
  if (!tex) {{
    const c = document.createElement("canvas"), ctx = c.getContext("2d");
    ctx.font = "600 30px 'Plus Jakarta Sans', system-ui, sans-serif";
    const wMain = ctx.measureText(text).width;
    ctx.font = "500 20px 'Noto Serif Devanagari', Georgia, serif";
    const wSub = sub ? ctx.measureText(sub).width : 0;
    const tw = Math.ceil(Math.max(wMain, wSub));
    c.width = Math.max(140, tw + 52);
    c.height = sub ? 84 : 58;
    const rr = 20;
    ctx.fillStyle = isLight ? "rgba(252, 246, 232, 0.96)" : "rgba(13, 11, 22, 0.94)";
    ctx.beginPath();
    ctx.moveTo(rr, 4); ctx.lineTo(c.width - rr, 4); ctx.quadraticCurveTo(c.width - 4, 4, c.width - 4, rr);
    ctx.lineTo(c.width - 4, c.height - rr); ctx.quadraticCurveTo(c.width - 4, c.height - 4, c.width - rr, c.height - 4);
    ctx.lineTo(rr, c.height - 4); ctx.quadraticCurveTo(4, c.height - 4, 4, c.height - rr);
    ctx.lineTo(4, rr); ctx.quadraticCurveTo(4, 4, rr, 4); ctx.closePath();
    ctx.fill();
    ctx.lineWidth = 3.5;
    ctx.strokeStyle = isLight ? "#9a660f" : borderHex;
    ctx.stroke();
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.font = "600 30px 'Plus Jakarta Sans', system-ui, sans-serif";
    ctx.fillStyle = isLight ? "#221712" : "#ffe6a1";
    ctx.fillText(text, c.width / 2, sub ? 30 : c.height / 2 + 1);
    if (sub) {{
      ctx.font = "500 20px 'Noto Serif Devanagari', Georgia, serif";
      ctx.fillStyle = isLight ? "#654e3e" : "#cbb898";
      ctx.fillText(sub, c.width / 2, 60);
    }}
    tex = new T.CanvasTexture(c);
    tex.minFilter = T.LinearFilter;
    tex.needsUpdate = true;
    labelTexCache.set(key, tex);
  }}
  let spMat = labelMatCache.get(key);
  if (!spMat) {{
    spMat = new T.SpriteMaterial({{ map: tex, transparent: true, depthTest: false, depthWrite: false }});
    labelMatCache.set(key, spMat);
  }}
  const sp = new T.Sprite(spMat);
  const h = n.name_hi ? 13.5 : 9.6;
  sp.scale.set(h * (tex.image.width / tex.image.height), h, 1);
  sp.renderOrder = 30;
  return sp;
}}

function startBeaconLoop() {{
  if (beaconRaf || REDUCED || !activeBeacon) return;
  const tick = (now) => {{
    if (!activeBeacon || !activeBeacon.parent) {{
      beaconRaf = 0;
      return;
    }}
    if (!document.hidden) {{
      const u = activeBeacon.userData;
      if (u.r1) {{ u.r1.rotation.z += 0.009; u.r1.rotation.x = Math.PI * 0.38 + Math.sin(now * 0.0014) * 0.06; }}
      if (u.r2) {{ u.r2.rotation.z -= 0.0068; u.r2.rotation.y = Math.PI * 0.42 + Math.cos(now * 0.0011) * 0.08; }}
      if (u.beads) u.beads.rotation.y += 0.0085;
      if (u.corona && u.coronaBase) {{
        const k = u.coronaBase * (1 + Math.sin(now * 0.0028) * 0.085);
        u.corona.scale.set(k, k, 1);
      }}
    }}
    beaconRaf = requestAnimationFrame(tick);
  }};
  beaconRaf = requestAnimationFrame(tick);
}}

function getNodeMat(hex, matKind) {{
  const T = window.THREE, key = hex + "|" + matKind;
  let mat = opaqueNodeMats.get(key);
  if (!mat) {{
    const baseOpts = {{ color: new T.Color(matKind === "solar" ? "#ffffff" : hex), transparent: false, opacity: 1, depthWrite: true, depthTest: true }};
    mat = T.MeshMatcapMaterial
      ? new T.MeshMatcapMaterial({{ ...baseOpts, matcap: getMatcapTex(matKind) }})
      : new T.MeshBasicMaterial({{ ...baseOpts, color: new T.Color(hex) }});
    opaqueNodeMats.set(key, mat);
  }}
  return mat;
}}

function getOpaqueNodeObj(n) {{
  if (!window.THREE) return false;
  const T = window.THREE;
  if (!opaqueSphereGeo) opaqueSphereGeo = new T.SphereGeometry(1, 32, 32);
  const isSel = selected === n.id;
  const isPath = pathNodes.has(n.id);
  const isLight = document.body.classList.contains("light");
  const isNbr = !isSel && !isPath && selected && (adj.get(selected) || []).some(e => e.to === n.id);
  const isDim = Boolean(selected) && !isSel && !isPath && !isNbr;
  const tradHex = TRAD_COLORS[n.tradition] || "#dca63c";
  const hex = isSel ? "#ffe89a" : isPath ? "#ffd466" : isDim ? (isLight ? "#c6bcae" : "#3a4058") : tradHex;
  const matKind = (isSel || isPath) ? "solar" : isDim ? "matte" : "mineral";

  const mesh = new T.Mesh(opaqueSphereGeo, getNodeMat(hex, matKind));
  const deg = (adj.get(n.id) || []).length;
  const baseRad = Math.cbrt(1 + deg / 4) * 3.9;
  const rad = isSel ? baseRad * 1.56 : isPath ? baseRad * 1.28 : isNbr ? baseRad * 1.15 : isDim ? baseRad * 0.78 : baseRad;
  mesh.scale.set(rad, rad, rad);
  mesh.renderOrder = 0;

  if (isSel || isPath) {{
    if (!selRingGeo) selRingGeo = new T.TorusGeometry(1.52, 0.085, 12, 64);
    const grp = new T.Group();
    grp.add(mesh);

    // Soft astronomical star corona BEHIND the opaque sphere (never blurs inside)
    const cKey = isLight ? "L" : "D";
    let coronaMat = coronaMats.get(cKey);
    if (!coronaMat) {{
      coronaMat = new T.SpriteMaterial({{
        map: getCoronaTex(isLight),
        transparent: true,
        depthWrite: false,
        blending: isLight ? T.NormalBlending : T.AdditiveBlending,
      }});
      coronaMats.set(cKey, coronaMat);
    }}
    const corona = new T.Sprite(coronaMat);
    const cSz = rad * (isSel ? 5.6 : 4.1);
    corona.scale.set(cSz, cSz, 1);
    corona.renderOrder = -1;
    grp.add(corona);

    const rmKey = (isLight ? "L" : "D") + (isSel ? "sel" : "path");
    let ringMat = selRingMats.get(rmKey);
    if (!ringMat) {{
      ringMat = new T.MeshBasicMaterial({{ color: isLight ? 0x9a660f : (isSel ? 0xffe89a : 0xffd466), transparent: true, opacity: isSel ? 0.96 : 0.72 }});
      selRingMats.set(rmKey, ringMat);
    }}
    const r1 = new T.Mesh(selRingGeo, ringMat);
    r1.scale.set(rad, rad, rad);
    r1.rotation.set(Math.PI * 0.38, 0.16, 0);
    grp.add(r1);

    if (isSel) {{
      const r2 = new T.Mesh(selRingGeo, ringMat);
      r2.scale.set(rad * 1.22, rad * 1.22, rad * 1.22);
      r2.rotation.set(-0.34, Math.PI * 0.42, 0);
      grp.add(r2);

      // 24 tiny brass ecliptic beads orbiting the selected star
      if (!eclipticBeadsGeo) {{
        const bc = 24, bPos = new Float32Array(bc * 3);
        for (let i = 0; i < bc; i++) {{
          const a = (i / bc) * Math.PI * 2;
          bPos[i * 3] = Math.cos(a) * 1.92;
          bPos[i * 3 + 1] = 0;
          bPos[i * 3 + 2] = Math.sin(a) * 1.92;
        }}
        eclipticBeadsGeo = new T.BufferGeometry();
        eclipticBeadsGeo.setAttribute("position", new T.BufferAttribute(bPos, 3));
      }}
      if (!beadMat) beadMat = new T.PointsMaterial({{ color: 0xffe6a1, size: 2.6, transparent: true, opacity: 0.9, depthWrite: false }});
      beadMat.color.setHex(isLight ? 0x9a660f : 0xffe6a1);
      const beads = new T.Points(eclipticBeadsGeo, beadMat);
      beads.scale.set(rad, rad, rad);
      beads.rotation.x = 0.24;
      grp.add(beads);

      grp.userData = {{ r1, r2, beads, corona, coronaBase: cSz }};
      activeBeacon = grp;
      startBeaconLoop();

      const badge = getNameBadgeSprite(n, tradHex, isLight);
      badge.position.set(0, rad * 1.9 + 9, 0);
      grp.add(badge);
    }}
    return grp;
  }}

  // Subtle brass equatorial collar on major hubs (>= 8 links) OR crisp tradition rim on 1-hop neighbors
  if (!isDim && (deg >= 8 || isNbr)) {{
    if (!collarRingGeo) collarRingGeo = new T.TorusGeometry(1.32, 0.055, 8, 48);
    if (!collarMat) collarMat = new T.MeshBasicMaterial({{ color: 0xdca63c, transparent: true, opacity: 0.65 }});
    const grp = new T.Group();
    grp.add(mesh);
    let matR = collarMat;
    if (isNbr) {{
      matR = nbrRingMats.get(tradHex);
      if (!matR) {{
        matR = new T.MeshBasicMaterial({{ color: new T.Color(tradHex), transparent: true, opacity: 0.85 }});
        nbrRingMats.set(tradHex, matR);
      }}
    }}
    const collar = new T.Mesh(collarRingGeo, matR);
    collar.scale.set(rad, rad, rad);
    collar.rotation.x = Math.PI * 0.42;
    grp.add(collar);
    return grp;
  }}
  return mesh;
}}

function apply3DThemeLighting() {{
  if (!G3D || !window.THREE) return;
  const isLight = document.body.classList.contains("light");
  if (collarMat) collarMat.color.setHex(isLight ? 0x8a5d14 : 0xdca63c);
  if (beadMat) beadMat.color.setHex(isLight ? 0x9a660f : 0xffe6a1);
  if (armillaryGroup) {{
    armillaryGroup.children.forEach(ch => {{
      if (ch.material && ch.userData && ch.userData.baseOp !== undefined) {{
        ch.material.color.setHex(isLight ? 0x8a5d14 : 0xdca63c);
        ch.material.opacity = isLight ? ch.userData.baseOp * 1.35 : ch.userData.baseOp;
      }}
    }});
  }}
}}
const curPos = id => animPos.get(id) || targetPos.get(id) || {{x:0,y:0}};

// Layout calculators
const tradRings = [];
function computeTraditionPos() {{
  const map = new Map(), groups = {{}};
  tradRings.length = 0;
  linkedNodes.forEach(n => (groups[n.tradition] ||= []).push(n));
  const gNames = Object.keys(groups).sort();
  gNames.forEach((g, gi) => {{
    const arr = groups[g].slice().sort((a,b) => (adj.get(b.id)||[]).length - (adj.get(a.id)||[]).length);
    const angle = (gi / gNames.length) * Math.PI * 2 - Math.PI / 2;
    const cx = Math.cos(angle) * 900, cy = Math.sin(angle) * 740;
    const maxR = Math.max(95, 70 + Math.sqrt(arr.length) * 52);
    tradRings.push({{ name: g, cx, cy, r: maxR }});
    arr.forEach((n, i) => {{
      if (i === 0) {{ map.set(n.id, {{x: cx, y: cy}}); return; }}
      const r = 46 + Math.sqrt(i) * 46;
      const a = i * 2.3999632;
      map.set(n.id, {{x: cx + Math.cos(a) * r, y: cy + Math.sin(a) * r}});
    }});
  }});
  return map;
}}
function computeYugaPos() {{
  const map = new Map(), yGroups = {{}};
  linkedNodes.forEach(n => (yGroups[n.yuga || "Multiple Yugas"] ||= []).push(n));
  YUGA_ORDER.forEach((yg, ci) => {{
    const arr = (yGroups[yg] || []).slice().sort((a,b) => (adj.get(b.id)||[]).length - (adj.get(a.id)||[]).length);
    const xBase = (ci - 2.5) * 460;
    arr.forEach((n, i) => {{
      map.set(n.id, {{x: xBase + ((i % 3) - 1) * 130, y: -740 + Math.floor(i / 3) * 82}});
    }});
  }});
  return map;
}}
function computeEgoPos(root) {{
  const map = computeTraditionPos();
  if (!root || !adj.has(root)) return map;
  map.set(root, {{x: 0, y: 0}});
  const r1 = [], r2 = [], seen = new Set([root]);
  for (const e of (adj.get(root)||[])) if (!seen.has(e.to) && activeRelTypes.has(e.rawRel)) {{ seen.add(e.to); r1.push(e.to); }}
  r1.forEach((id, i) => {{
    const a = (i / Math.max(1, r1.length)) * Math.PI * 2 - Math.PI / 2;
    const rad = Math.max(210, Math.min(340, 140 + r1.length * 14));
    map.set(id, {{x: Math.cos(a) * rad, y: Math.sin(a) * rad}});
    for (const e of (adj.get(id)||[])) if (!seen.has(e.to) && activeRelTypes.has(e.rawRel)) {{ seen.add(e.to); r2.push(e.to); }}
  }});
  r2.forEach((id, i) => {{
    const a = (i / Math.max(1, r2.length)) * Math.PI * 2 - Math.PI / 2;
    const rad = Math.max(460, Math.min(680, 380 + r2.length * 6));
    map.set(id, {{x: Math.cos(a) * rad, y: Math.sin(a) * rad}});
  }});
  return map;
}}

function easeOutExpo(t) {{ return t >= 1 ? 1 : 1 - Math.pow(2, -10 * t); }}

// --- 3D Celestial Sphere Graph (`3d-force-graph@1.73.4`) ---
function linkNodeId(v) {{ return (v && typeof v === "object") ? v.id : v; }}
function init3D() {{
  if (G3D || typeof ForceGraph3D === "undefined") return Boolean(G3D);
  const elGlobe = document.getElementById("globe");
  if (!elGlobe) return false;
  nodes3d = linkedNodes.map(n => ({{ ...n }}));
  links3d = DATA.edges.map(e => ({{ ...e }})); // copy: the library rewrites from/to
  G3D = ForceGraph3D({{ controlType: "orbit" }})(elGlobe)
    .width(elGlobe.clientWidth || window.innerWidth)
    .height(elGlobe.clientHeight || (window.innerHeight - 54))
    .linkSource("from").linkTarget("to")
    .graphData({{ nodes: nodes3d, links: links3d }})
    .backgroundColor(document.body.classList.contains("light") ? "#f3ead6" : "#0b0a1f")
    .nodeColor(n => {{
      if (pathNodes.has(n.id) || selected === n.id) return "#ffe699";
      return TRAD_COLORS[n.tradition] || "#dfa93b";
    }})
    .nodeVal(n => 1 + (adj.get(n.id)?.length || 0) / 4)
    .nodeResolution(24)
    .nodeOpacity(1)
    .nodeThreeObject(n => getOpaqueNodeObj(n))
    .nodeLabel(n => {{ const deg = (adj.get(n.id)||[]).length; const tc = TRAD_COLORS[n.tradition] || "#dca63c"; return `<div style="padding:7px 10px;border-radius:9px;background:rgba(15,13,24,0.94);border:1px solid rgba(220,166,60,0.4);color:#f4ebd8;font-family:Plus Jakarta Sans,system-ui,sans-serif;font-size:12px;line-height:1.4;box-shadow:0 10px 28px rgba(0,0,0,0.45)">
      <div style="display:flex;align-items:center;gap:6px"><span style="width:8px;height:8px;border-radius:50%;background:${{tc}};display:inline-block"></span><b style="color:#ffe6a1;font-size:13px">${{n.id}}</b>${{n.name_hi ? ` <span style="color:#b8a58b">(${{n.name_hi}})</span>` : ""}}</div>
      <div style="color:#b8a58b;font-size:11px;margin-top:2px">${{n.tradition}} · ${{n.yuga}} · ${{deg}} ${{deg === 1 ? "link" : "links"}}</div>
    </div>`; }})
    .linkColor(l => {{
      const a = linkNodeId(l.from), b = linkNodeId(l.to);
      if (pathEdges.has(`${{a}}|${{b}}`) || pathEdges.has(`${{b}}|${{a}}`)) return "#ffe6a1";
      if (selected && a !== selected && b !== selected) return document.body.classList.contains("light") ? "#b5a996" : "#2e324a";
      return (REL_STYLE[l.relation] || {{ color: "#dca63c" }}).color;
    }})
    .linkCurvature(0.1)
    .linkWidth(l => {{
      const a = linkNodeId(l.from), b = linkNodeId(l.to);
      if (pathEdges.has(`${{a}}|${{b}}`) || pathEdges.has(`${{b}}|${{a}}`)) return 2.8;
      if (selected && (a === selected || b === selected)) return 1.8;
      return selected ? 0.25 : 0.4;
    }})
    .linkOpacity(0.32)
    .linkDirectionalParticles(l => {{
      const a = linkNodeId(l.from), b = linkNodeId(l.to);
      if (pathEdges.has(`${{a}}|${{b}}`) || pathEdges.has(`${{b}}|${{a}}`)) return 4;
      if (selected && (a === selected || b === selected)) return 2;
      return 0;
    }})
    .linkDirectionalParticleSpeed(0.008)
    .linkDirectionalParticleWidth(2.4)
    .linkDirectionalParticleColor(l => {{
      const a = linkNodeId(l.from), b = linkNodeId(l.to);
      if (pathEdges.has(`${{a}}|${{b}}`) || pathEdges.has(`${{b}}|${{a}}`)) return "#ffe6a1";
      return (REL_STYLE[l.relation] || {{ color: "#dca63c" }}).color;
    }})
    .linkLabel(l => `<div style="padding:6px 9px;border-radius:8px;background:rgba(15,13,24,0.94);border:1px solid rgba(220,166,60,0.38);color:#f4ebd8;font-size:11px;max-width:260px;line-height:1.4">
      <b style="color:#ffe6a1">${{linkNodeId(l.from)}} [${{l.relation_label || l.relation}}] ${{linkNodeId(l.to)}}</b>
      ${{l.description ? `<div style="color:#b8a58b;margin-top:3px">${{l.description}}</div>` : ""}}
    </div>`)
    .onNodeClick(n => {{
      fly3DToNode(n);
      inspect(n.id, false);
    }});

  // Pull nodes onto a glowing celestial sphere (radius 320)
  G3D.d3Force("sphere", alpha => nodes3d.forEach(n => {{
    const d = Math.hypot(n.x || 0, n.y || 0, n.z || 0) || 1;
    const k = ((320 - d) / d) * alpha;
    n.vx = (n.vx || 0) + (n.x || 0) * k;
    n.vy = (n.vy || 0) + (n.y || 0) * k;
    n.vz = (n.vz || 0) + (n.z || 0) * k;
  }}));

  const c = G3D.controls();
  if (c) {{
    c.autoRotate = !REDUCED;
    c.autoRotateSpeed = 0.45;
    c.addEventListener("start", () => {{ c.autoRotate = false; document.getElementById("spin-btn")?.classList.remove("active"); }});
  }}
  // Brass armillary rings + layered starfield (keep default lights so links/particles stay bright)
  try {{
    const scene = G3D.scene && G3D.scene();
    if (scene && window.THREE) {{
      const T = window.THREE;

      // Subtle concentric brass armillary astrolabe rings encircling the globe
      armillaryGroup = new T.Group();
      const mkRing = (rad, tube, rx, ry, rz, op) => {{
        const mat = new T.MeshBasicMaterial({{ color: 0xdca63c, transparent: true, opacity: op, depthWrite: false }});
        const m = new T.Mesh(new T.TorusGeometry(rad, tube, 8, 128), mat);
        m.rotation.set(rx, ry, rz);
        m.userData = {{ baseOp: op }};
        armillaryGroup.add(m);
      }};
      mkRing(332, 0.55, Math.PI / 2, 0, 0, 0.16);
      mkRing(332, 0.48, Math.PI / 2 + 0.41, 0.18, 0, 0.13);
      mkRing(356, 0.35, 0.12, Math.PI / 2.2, 0, 0.08);
      // 120 brass degree ticks on equatorial ring
      const tickCount = 120, tickPos = new Float32Array(tickCount * 3);
      for (let i = 0; i < tickCount; i++) {{
        const a = (i / tickCount) * Math.PI * 2;
        tickPos[i * 3] = Math.cos(a) * 344;
        tickPos[i * 3 + 1] = 0;
        tickPos[i * 3 + 2] = Math.sin(a) * 344;
      }}
      const tGeo = new T.BufferGeometry();
      tGeo.setAttribute("position", new T.BufferAttribute(tickPos, 3));
      const tMat = new T.PointsMaterial({{ color: 0xdca63c, size: 2.0, transparent: true, opacity: 0.28, depthWrite: false }});
      const ticks = new T.Points(tGeo, tMat);
      ticks.userData = {{ baseOp: 0.28 }};
      armillaryGroup.add(ticks);
      scene.add(armillaryGroup);

      // Two-layer warm gold + cool indigo celestial starfield
      const addStars = (cnt, rMin, rMax, hex, sz, op) => {{
        const posArr = new Float32Array(cnt * 3);
        for (let i = 0; i < cnt; i++) {{
          const r = rMin + Math.random() * (rMax - rMin);
          const th = Math.random() * Math.PI * 2, ph = Math.acos(2 * Math.random() - 1);
          posArr[i*3] = r * Math.sin(ph) * Math.cos(th);
          posArr[i*3+1] = r * Math.sin(ph) * Math.sin(th);
          posArr[i*3+2] = r * Math.cos(ph);
        }}
        const geo = new T.BufferGeometry();
        geo.setAttribute("position", new T.BufferAttribute(posArr, 3));
        const mat = new T.PointsMaterial({{ color: hex, size: sz, transparent: true, opacity: op, depthWrite: false }});
        scene.add(new T.Points(geo, mat));
      }};
      addStars(650, 900, 1750, 0xffe6a1, 2.3, 0.42);
      addStars(900, 1200, 2400, 0xa8beec, 1.5, 0.28);
      apply3DThemeLighting();
    }}
  }} catch {{}}
  window.addEventListener("resize", () => {{
    if (G3D && elGlobe.clientWidth > 0) G3D.width(elGlobe.clientWidth).height(elGlobe.clientHeight);
  }});
  return true;
}}

function fly3DToNode(nOrId) {{
  if (!G3D) return;
  const n = (typeof nOrId === "string") ? nodes3d.find(x => x.id === nOrId) : nOrId;
  if (!n) return;
  const k = 1 + 140 / (Math.hypot(n.x || 0, n.y || 0, n.z || 0) || 1);
  G3D.cameraPosition({{ x: (n.x || 0) * k, y: (n.y || 0) * k, z: (n.z || 0) * k }}, n, REDUCED ? 0 : 1200);
}}

function refresh3D() {{
  if (!G3D) return;
  if (beaconRaf) {{ cancelAnimationFrame(beaconRaf); beaconRaf = 0; }}
  activeBeacon = null;
  const ego = (focusHops > 0 && selected && adj.has(selected)) ? egoSet(selected, focusHops) : null;
  const visSet = new Set(linkedNodes.filter(n => (!ego || ego.has(n.id) || pathNodes.has(n.id)) && matchFilter(n)).map(n => n.id));
  G3D
    .backgroundColor(document.body.classList.contains("light") ? "#f3ead6" : "#090814")
    .nodeVisibility(n => visSet.has(n.id))
    .linkVisibility(l => activeRelTypes.has(l.relation) && visSet.has(linkNodeId(l.from)) && visSet.has(linkNodeId(l.to)))
    .nodeOpacity(1)
    .nodeThreeObject(n => getOpaqueNodeObj(n))
    .nodeColor(G3D.nodeColor())
    .linkColor(G3D.linkColor())
    .linkWidth(G3D.linkWidth())
    .linkDirectionalParticles(G3D.linkDirectionalParticles());
  apply3DThemeLighting();
  if (typeof G3D.refresh === "function") G3D.refresh();
}}

function syncModeClass() {{
  const is3d = layout === "sphere3d" && init3D();
  document.body.classList.toggle("mode-3d", is3d);
  document.getElementById("minimap-wrap").style.display = is3d ? "none" : "";
  document.getElementById("spin-btn").style.display = is3d ? "" : "none";
  if (is3d) {{
    const elGlobe = document.getElementById("globe");
    if (elGlobe && elGlobe.clientWidth > 0) G3D.width(elGlobe.clientWidth).height(elGlobe.clientHeight);
    refresh3D();
  }}
}}

function morphToLayout(nextLayout, nextFocus) {{
  if (nextLayout) layout = nextLayout;
  if (nextFocus !== undefined) focusHops = nextFocus;
  document.querySelectorAll("[data-layout]").forEach(b => b.classList.toggle("active", b.dataset.layout === layout));
  document.querySelectorAll("[data-hops]").forEach(b => b.classList.toggle("active", Number(b.dataset.hops) === focusHops));
  syncModeClass();
  if (layout === "sphere3d") {{
    if (selected) fly3DToNode(selected);
    return;
  }}
  const next = layout === "yuga" ? computeYugaPos() : (layout === "ego" ? computeEgoPos(selected || "Krishna") : computeTraditionPos());
  const start = new Map();
  linkedNodes.forEach(n => start.set(n.id, {{ ...(animPos.get(n.id) || next.get(n.id) || {{x:0,y:0}}) }}));
  targetPos = next;
  if (morphRaf) cancelAnimationFrame(morphRaf);
  if (REDUCED) {{
    animPos = new Map([...next.entries()].map(([k,v]) => [k, {{...v}}]));
    renderTree(); updateMinimap(); return;
  }}
  const t0 = performance.now(), dur = 520;
  function step(now) {{
    const p = easeOutExpo(Math.min(1, (now - t0) / dur));
    linkedNodes.forEach(n => {{
      const a = start.get(n.id), b = next.get(n.id);
      if (a && b) animPos.set(n.id, {{ x: a.x + (b.x - a.x) * p, y: a.y + (b.y - a.y) * p }});
    }});
    renderTree();
    if (p < 1) morphRaf = requestAnimationFrame(step);
    else updateMinimap();
  }}
  morphRaf = requestAnimationFrame(step);
}}

function flyCameraTo(target, dur = 420) {{
  if (camRaf) cancelAnimationFrame(camRaf);
  if (REDUCED) {{ view = {{...target}}; applyView(); updateMinimap(); return; }}
  const s = {{...view}}, t0 = performance.now();
  function step(now) {{
    const p = easeOutExpo(Math.min(1, (now - t0) / dur));
    view.x = s.x + (target.x - s.x) * p; view.y = s.y + (target.y - s.y) * p;
    view.w = s.w + (target.w - s.w) * p; view.h = s.h + (target.h - s.h) * p;
    applyView(); updateMinimap();
    if (p < 1) camRaf = requestAnimationFrame(step);
  }}
  camRaf = requestAnimationFrame(step);
}}

// Init initial positions instantly
targetPos = computeTraditionPos();
animPos = new Map([...targetPos.entries()].map(([k,v]) => [k, {{...v}}]));

// Populate dropdowns & legend
document.getElementById("counts").textContent = `${{DATA.chars.length.toLocaleString()}} characters · ${{linkedNodes.length}} linked · ${{DATA.edges.length}} edges`;
document.getElementById("dir-tab-btn").textContent = `Directory (${{DATA.chars.length.toLocaleString()}})`;
document.getElementById("cmd-lbl").textContent = `Search ${{DATA.chars.length.toLocaleString()}} characters…`;
const fillSel = (id, vals) => {{ const s = document.getElementById(id); vals.forEach(v => {{ const o = document.createElement("option"); o.value = v; o.textContent = v; s.appendChild(o); }}); }};
const trList = [...new Set(DATA.chars.map(c => c.tradition).filter(Boolean))].sort();
const ygList = [...new Set(DATA.chars.map(c => c.yuga).filter(Boolean))].sort();
const rcList = [...new Set(DATA.chars.map(c => c.race).filter(Boolean))].sort();
const rlList = [...new Set(DATA.chars.map(c => c.realm).filter(Boolean))].sort();
fillSel("trad", trList); fillSel("dir-trad", trList);
fillSel("yuga-sel", ygList); fillSel("dir-yuga", ygList);
fillSel("race-sel", rcList); fillSel("dir-race", rcList);
fillSel("realm-sel", rlList);
const dl = document.getElementById("node-list");
linkedNodes.forEach(n => {{ const o = document.createElement("option"); o.value = n.id; dl.appendChild(o); }});
const allDl = document.getElementById("all-char-list");
DATA.chars.forEach(n => {{ const o = document.createElement("option"); o.value = n.id; allDl.appendChild(o); }});

const BM_KEY = "mythopedia_bookmarks_v1";
const bookmarks = new Set(JSON.parse(localStorage.getItem(BM_KEY) || "[]"));
function saveBookmarks() {{ try {{ localStorage.setItem(BM_KEY, JSON.stringify([...bookmarks])); }} catch {{}} }}
function getFallback(c) {{ return (DATA.fallbacks && DATA.fallbacks[c.race]) || ""; }}

const yugaBar = document.getElementById("yuga-bar");
function setYugaFilter(val) {{
  document.getElementById("yuga-sel").value = val;
  document.getElementById("dir-yuga").value = val;
  yugaBar.querySelectorAll(".ypill").forEach(p => p.classList.toggle("active", p.dataset.yuga === val));
  dirPage = 0;
  renderTree(); refresh3D();
  if (document.getElementById("dir-pane").classList.contains("active")) renderDir();
}}
[["", "All Yugas"], ...YUGA_ORDER.map(y => [y, y === "Multiple Yugas" ? "Multi-Yuga" : y.replace(" Yuga", "")])].forEach(([val, lbl]) => {{
  const cnt = val ? linkedNodes.filter(n => n.yuga === val).length : linkedNodes.length;
  const b = document.createElement("button");
  b.className = "ypill" + (val === "" ? " active" : "");
  b.dataset.yuga = val;
  b.innerHTML = `${{escHtml(lbl)}}<span>${{cnt}}</span>`;
  b.onclick = () => setYugaFilter(val);
  yugaBar.appendChild(b);
}});

const legendEl = document.getElementById("legend");
let legendMode = "links";
function renderLegend() {{
  legendEl.innerHTML = "";
  const swBtn = document.createElement("button");
  swBtn.className = "leg-pill";
  swBtn.style.cssText = "border-color:var(--line);color:var(--gold-hi);font-weight:600;margin-right:2px";
  swBtn.textContent = legendMode === "links" ? "Links" : "Traditions";
  swBtn.title = "Switch legend between relationship links and node tradition colors";
  swBtn.onclick = () => {{ legendMode = legendMode === "links" ? "traditions" : "links"; renderLegend(); }};
  legendEl.appendChild(swBtn);

  if (legendMode === "links") {{
    Object.entries(REL_STYLE).forEach(([rel, st]) => {{
      const b = document.createElement("button");
      b.className = "leg-pill" + (activeRelTypes.has(rel) ? "" : " off");
      b.innerHTML = `<span class="leg-sw" style="background:${{st.color}}"></span>${{escHtml(st.label)}}`;
      b.onclick = () => {{
        if (activeRelTypes.has(rel)) {{ activeRelTypes.delete(rel); b.classList.add("off"); }}
        else {{ activeRelTypes.add(rel); b.classList.remove("off"); }}
        renderTree(); refresh3D();
      }};
      legendEl.appendChild(b);
    }});
  }} else {{
    const curTrad = document.getElementById("trad").value;
    Object.entries(TRAD_COLORS).filter(([k]) => k !== "Core").forEach(([tr, col]) => {{
      const b = document.createElement("button");
      b.className = "leg-pill" + (curTrad && curTrad !== tr ? " off" : "");
      b.innerHTML = `<span class="trad-dot" style="background:${{col}}"></span>${{escHtml(tr)}}`;
      b.onclick = () => {{
        const sel = document.getElementById("trad");
        sel.value = sel.value === tr ? "" : tr;
        renderLegend(); renderTree(); refresh3D();
      }};
      legendEl.appendChild(b);
    }});
  }}
}}
renderLegend();

// Helpers
function makePrompt(c, style = "scroll") {{
  const fb = getFallback(c);
  const vis = (c.app_src === "race_fallback" || !c.attire) && fb ? fb : [c.features, c.attire].filter(Boolean).join("; ");
  return [STYLE_PREFIX[style] || STYLE_PREFIX.scroll, `${{c.id}}${{c.race !== "Manava" ? "; " + c.race : ""}}${{vis ? "; " + vis : ""}}`, "vertical 9:16 portrait composition, no text, no watermarks"].filter(Boolean).join(". ") + ".";
}}
function copyText(txt, btn) {{
  navigator.clipboard?.writeText(txt).then(() => {{
    if (btn) {{ const o = btn.textContent; btn.textContent = "Copied!"; setTimeout(() => btn.textContent = o, 1300); }}
  }});
}}
function downloadSvgChar(id) {{
  const c = charMap.get(id); if (!c) return;
  const blob = new Blob([renderCharacterSvg(c, {{width:360, height:480}})], {{type:"image/svg+xml;charset=utf-8"}});
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = `${{id.toLowerCase().replace(/\\s+/g,"-")}}.svg`; a.click();
}}
function matchFilter(n, prefix = "") {{
  const q = document.getElementById(prefix ? prefix + "search" : "search").value.trim().toLowerCase();
  const tf = document.getElementById(prefix ? prefix + "trad" : "trad").value;
  const yf = document.getElementById(prefix ? prefix + "yuga" : "yuga-sel").value;
  const rf = document.getElementById(prefix ? prefix + "race" : "race-sel").value;
  const lf = prefix ? "" : document.getElementById("realm-sel").value;
  const vf = document.getElementById(prefix ? prefix + "ver" : "verified-sel").value;
  if (tf && n.tradition !== tf) return false;
  if (yf && n.yuga !== yf) return false;
  if (rf && n.race !== rf) return false;
  if (lf && n.realm !== lf) return false;
  if (vf === "__saved__" && !bookmarks.has(n.id)) return false;
  if (vf && vf !== "__saved__" && n.app_src !== vf && n.verified !== vf) return false;
  if (!q) return true;
  return (n.id + " " + n.name_hi + " " + n.name_iast + " " + n.race + " " + n.yuga + " " + n.realm + " " + (n.aliases||[]).join(" ") + " " + (n.bio||"")).toLowerCase().includes(q);
}}
function egoSet(root, maxHops) {{
  const s = new Set([root]); let fr = [root];
  for (let h = 0; h < maxHops; h++) {{
    const nx = [];
    for (const u of fr) for (const r of (adj.get(u)||[])) if (activeRelTypes.has(r.rawRel) && !s.has(r.to)) {{ s.add(r.to); nx.push(r.to); }}
    fr = nx;
  }}
  return s;
}}

// Render SVG Constellation Graph
const svg = document.getElementById("svg"), ns = "http://www.w3.org/2000/svg";
function el(tag, attrs, parent) {{ const node = document.createElementNS(ns, tag); for (const [k,v] of Object.entries(attrs)) node.setAttribute(k, v); if (parent) parent.appendChild(node); return node; }}
function applyView() {{ svg.setAttribute("viewBox", `${{view.x.toFixed(1)}} ${{view.y.toFixed(1)}} ${{view.w.toFixed(1)}} ${{view.h.toFixed(1)}}`); }}

function bezierPath(p1, p2, extraBend = 0) {{
  const dx = p2.x - p1.x, dy = p2.y - p1.y;
  const dist = Math.hypot(dx, dy) || 1;
  const bend = Math.min(72, dist * 0.14) + extraBend;
  const mx = (p1.x + p2.x) / 2 - (dy / dist) * bend;
  const my = (p1.y + p2.y) / 2 + (dx / dist) * bend;
  return {{ d: `M ${{p1.x.toFixed(1)}} ${{p1.y.toFixed(1)}} Q ${{mx.toFixed(1)}} ${{my.toFixed(1)}} ${{p2.x.toFixed(1)}} ${{p2.y.toFixed(1)}}`, mx: (p1.x + 2*mx + p2.x)/4, my: (p1.y + 2*my + p2.y)/4 }};
}}

function renderTree() {{
  svg.innerHTML = "";
  const defs = el("defs", {{}}, svg);
  const glow = el("filter", {{id:"glow-gold", x:"-60%", y:"-60%", width:"220%", height:"220%"}}, defs);
  el("feGaussianBlur", {{stdDeviation:"5", result:"b"}}, glow);
  const mg = el("feMerge", {{}}, glow); el("feMergeNode", {{in:"b"}}, mg); el("feMergeNode", {{in:"SourceGraphic"}}, mg);
  Object.entries(REL_STYLE).forEach(([rel, st]) => {{
    const m = el("marker", {{id:`arr-${{rel}}`, viewBox:"0 0 10 10", refX:"18", refY:"5", markerWidth:"6", markerHeight:"6", orient:"auto-start-reverse"}}, defs);
    el("path", {{d:"M 0 0 L 10 5 L 0 10 z", fill:st.color}}, m);
  }});
  const mHi = el("marker", {{id:"arr-hi", viewBox:"0 0 10 10", refX:"18", refY:"5", markerWidth:"6.5", markerHeight:"6.5", orient:"auto-start-reverse"}}, defs);
  el("path", {{d:"M 0 0 L 10 5 L 0 10 z", fill:"#ffe699"}}, mHi);

  // Subtle background constellation / timeline guides
  const bgL = el("g", {{}}, svg);
  if (layout === "tradition") {{
    tradRings.forEach(tr => {{
      el("circle", {{cx:tr.cx, cy:tr.cy, r:tr.r, class:"cluster-ring"}}, bgL);
      const t = el("text", {{x:tr.cx, y:tr.cy - tr.r - 12, "text-anchor":"middle", class:"cluster-label"}}, bgL);
      t.textContent = tr.name;
    }});
  }} else if (layout === "yuga") {{
    YUGA_ORDER.forEach((yg, ci) => {{
      const x = (ci - 2.5) * 440;
      el("line", {{x1:x, y1:-820, x2:x, y2:1200, stroke:"var(--line-subtle)", "stroke-dasharray":"6 8"}}, bgL);
      const t = el("text", {{x, y:-790, "text-anchor":"middle", class:"cluster-label"}}, bgL);
      t.textContent = yg;
    }});
  }} else if (layout === "ego") {{
    [260, 520].forEach(r => el("circle", {{cx:0, cy:0, r, class:"cluster-ring"}}, bgL));
  }}

  const effHops = focusHops > 0 ? focusHops : (layout === "ego" ? 2 : 0);
  const ego = (effHops > 0 && selected && adj.has(selected)) ? egoSet(selected, effHops) : null;
  const vis = new Set(linkedNodes.filter(n => (!ego || ego.has(n.id) || pathNodes.has(n.id)) && matchFilter(n)).map(n => n.id));
  const activeNode = hovered || selected;
  const nbrs = activeNode && adj.has(activeNode) ? egoSet(activeNode, 1) : null;
  const zoomedOut = view.w > 2200;

  // Curved Bezier edges (separate parallel edges between same pair!)
  const eL = el("g", {{}}, svg), lblL = el("g", {{}}, svg);
  const pairCounts = new Map(), pairSeen = new Map();
  DATA.edges.forEach(e => {{
    if (!activeRelTypes.has(e.relation) || !vis.has(e.from) || !vis.has(e.to)) return;
    const pk = e.from < e.to ? `${{e.from}}|${{e.to}}` : `${{e.to}}|${{e.from}}`;
    pairCounts.set(pk, (pairCounts.get(pk) || 0) + 1);
  }});
  DATA.edges.forEach(e => {{
    if (!activeRelTypes.has(e.relation) || !vis.has(e.from) || !vis.has(e.to)) return;
    const pk = e.from < e.to ? `${{e.from}}|${{e.to}}` : `${{e.to}}|${{e.from}}`;
    const total = pairCounts.get(pk) || 1;
    const idx = pairSeen.get(pk) || 0;
    pairSeen.set(pk, idx + 1);
    const extraBend = total > 1 ? (idx - (total - 1) / 2) * 58 : 0;
    const p1 = curPos(e.from), p2 = curPos(e.to);
    const st = REL_STYLE[e.relation] || {{ color:"#dfa93b", dash:"" }};
    const isP = pathEdges.has(`${{e.from}}|${{e.to}}`) || pathEdges.has(`${{e.to}}|${{e.from}}`);
    const isAct = activeNode && (e.from === activeNode || e.to === activeNode);
    const {{ d, mx, my }} = bezierPath(p1, p2, extraBend);
    const dim = pathNodes.size ? !isP : (activeNode ? !isAct : false);
    const p = el("path", {{
      d, class: "edge-path" + (isP ? " path-flow" : ""),
      stroke: isP ? "#ffe699" : st.color,
      "stroke-width": isP ? 4.2 : (isAct ? 2.4 : 1.15),
      ...(isP ? {{}} : (st.dash ? {{"stroke-dasharray": st.dash}} : {{}})),
      opacity: isP ? 1 : (isAct ? 0.92 : (dim ? 0.08 : 0.28)),
      ...(isP ? {{"marker-end":"url(#arr-hi)"}} : (isAct ? {{"marker-end":`url(#arr-${{e.relation}})`}} : {{}}))
    }}, eL);
    const tt = el("title", {{}}, p);
    tt.textContent = `${{e.from}} → [${{e.relation_label || e.relation}}] → ${{e.to}}${{e.yuga ? " ("+e.yuga+")" : ""}}${{e.description ? "\\n"+e.description : ""}}`;
    if (isP || (isAct && (layout === "ego" || focusHops === 1))) {{
      const tShift = (idx % 2 === 0 ? -1 : 1) * 10;
      const lb = el("text", {{x:mx, y:my + tShift, "text-anchor":"middle", class:"edge-arc-label"}}, lblL);
      lb.textContent = st.label || e.relation;
    }}
  }});

  // Nodes with animated halo rings & smart LOD labels
  const nL = el("g", {{}}, svg);
  linkedNodes.forEach(n => {{
    if (!vis.has(n.id)) return;
    const p = curPos(n.id), deg = (adj.get(n.id)||[]).length;
    const r = Math.min(24, 8.5 + Math.sqrt(deg) * 2.5);
    const isP = pathNodes.has(n.id), isSel = selected === n.id, isHov = hovered === n.id;
    const isNear = nbrs && nbrs.has(n.id);
    const dim = pathNodes.size ? !isP : (activeNode ? !isNear : false);
    const g = el("g", {{
      class: "node-g" + (isSel ? " is-selected" : ""),
      transform: `translate(${{p.x.toFixed(1)}},${{p.y.toFixed(1)}})`,
      opacity: isP || isSel || isHov ? 1 : (dim ? 0.18 : 0.96)
    }}, nL);
    el("circle", {{r: r + 8, class:"node-ring"}}, g);
    el("circle", {{
      r: isSel || isP || isHov ? r + 3.5 : r, class:"node-core",
      fill: TRAD_COLORS[n.tradition] || "#dfa93b",
      stroke: isSel || isP || isHov ? "#ffe699" : (document.body.classList.contains("light") ? "#221712" : "#0e0b0a"),
      "stroke-width": isSel || isP || isHov ? 3.2 : 1.8,
      ...(isSel || isP ? {{filter:"url(#glow-gold)"}} : {{}})
    }}, g);
    const showLabel = isSel || isP || isHov || isNear || layout === "ego" || focusHops > 0 || (!zoomedOut) || deg >= 6;
    if (showLabel) {{
      const lb = el("text", {{y: r + 15, class:"node-label", "font-size": isSel || isP || isHov ? 18 : 13}}, g);
      lb.textContent = n.id;
    }}
    g.addEventListener("pointerenter", ev => showHover(n, ev));
    g.addEventListener("pointermove", moveHover);
    g.addEventListener("pointerleave", hideHover);
    g.addEventListener("click", ev => {{ ev.stopPropagation(); inspect(n.id, true); }});
  }});
  applyView();
}}

// Hover preview card
const hoverCard = document.getElementById("hover-card");
function showHover(n, ev) {{
  hovered = n.id;
  document.getElementById("hover-sprite").innerHTML = renderCharacterSvg(n, {{width:120, height:160}});
  document.getElementById("hover-title").textContent = n.id + (n.name_hi ? ` (${{n.name_hi}})` : "");
  document.getElementById("hover-sub").textContent = `${{n.yuga}} · ${{n.race}} · ${{(adj.get(n.id)||[]).length}} links`;
  hoverCard.classList.add("show");
  moveHover(ev);
  renderTree();
}}
function moveHover(ev) {{
  const x = Math.min(window.innerWidth - 295, ev.clientX + 16);
  const y = Math.min(window.innerHeight - 110, Math.max(66, ev.clientY - 36));
  hoverCard.style.left = x + "px"; hoverCard.style.top = y + "px";
}}
function hideHover() {{ hovered = null; hoverCard.classList.remove("show"); renderTree(); }}

// Minimap
function updateMinimap() {{
  const mm = document.getElementById("minimap"); if (!mm) return;
  mm.innerHTML = "";
  const g = el("g", {{}}, mm);
  linkedNodes.forEach(n => {{
    const p = curPos(n.id);
    el("circle", {{cx:p.x, cy:p.y, r: pathNodes.has(n.id) || n.id === selected ? 42 : 20, fill: n.id === selected ? "#ffe699" : (TRAD_COLORS[n.tradition]||"#dfa93b"), opacity: pathNodes.size && !pathNodes.has(n.id) ? 0.25 : 0.85}}, g);
  }});
  el("rect", {{x:view.x, y:view.y, width:view.w, height:view.h, fill:"rgba(223,169,59,0.08)", stroke:"#ffe699", "stroke-width":22}}, mm);
}}
document.getElementById("minimap-wrap").onclick = ev => {{
  const r = ev.currentTarget.getBoundingClientRect();
  const wx = -1200 + ((ev.clientX - r.left) / r.width) * 2400;
  const wy = -960 + ((ev.clientY - r.top) / r.height) * 1920;
  flyCameraTo({{ ...view, x: wx - view.w / 2, y: wy - view.h / 2 }}, 300);
}};

const STAR_SVG_ON = '<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>';
const STAR_SVG_OFF = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>';
const CLOSE_SVG = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>';
const BACK_SVG = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M15 18l-6-6 6-6"/></svg>';
const SHARE_SVG = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>';
const inspHistory = [];
let inspTab = "overview";
// Inspector — Enterprise Dossier
function inspect(id, recenter = true, fromBack = false) {{
  if (!fromBack && selected && selected !== id) {{
    inspHistory.push(selected);
    if (inspHistory.length > 20) inspHistory.shift();
  }}
  selected = id;
  const n = charMap.get(id); if (!n) return;
  history.replaceState(null, "", "#" + encodeURIComponent(id));
  const box = document.getElementById("inspector");
  const accent = TRAD_COLORS[n.tradition] || "#dca63c";
  box.style.setProperty("--node-accent", accent);
  const rels = (adj.get(id) || []).filter(r => activeRelTypes.has(r.rawRel));
  const fb = getFallback(n);
  const visDesc = (n.app_src === "race_fallback" || !n.attire) && fb ? fb : n.attire;
  const meta = [n.name_iast, n.pron ? `/${{n.pron}}/` : ""].filter(Boolean).join(" · ");
  const provCls = n.app_src === "scripture_verified" ? "verified" : (n.app_src === "tradition_default" ? "tradition" : "");
  const provLbl = n.app_src === "scripture_verified" ? "Verified" : (n.app_src === "tradition_default" ? "Tradition" : "Fallback");
  const dlRow = (k, val) => val ? `<div class="insp-dl-row"><div class="insp-dl-k">${{escHtml(k)}}</div><div class="insp-dl-v">${{escHtml(val)}}</div></div>` : "";
  const isBm = bookmarks.has(id);
  const promptText = makePrompt(n, "scroll");
  let inspFacing = 1;
  let inspPedestal = n.archetype === "deity_cosmic" ? "lotus" : "none";
  const loreRows = [
    dlRow("Mount", n.mount),
    dlRow("Appearance", visDesc),
    dlRow("Weapons", (n.weapons||[]).join(", ")),
    dlRow("Boons", (n.boons||[]).join(", ")),
    dlRow("Curses", (n.curses||[]).join(", ")),
    dlRow("Festivals", (n.festivals||[]).join(", ")),
    dlRow("Aliases", (n.aliases||[]).join(", ")),
  ].filter(Boolean).join("");
  const relHtml = (list) => list.map(r => {{
    const st = REL_STYLE[r.rawRel] || {{color:"#dfa93b"}};
    const safeTo = escHtml(r.to.replace(/'/g, "\\\\'"));
    return `<div class="rel-row" style="--rel-col:${{st.color}}" role="button" tabindex="0" onclick="inspect('${{safeTo}}', true)" onkeydown="if(event.key==='Enter'||event.key===' ')inspect('${{safeTo}}', true)">
      <div class="rel-head">
        <div><span class="rel-dot" style="background:${{st.color}}"></span><b>${{escHtml(r.to)}}</b></div>
        <span class="rel-tag">${{escHtml(r.label)}}</span>
      </div>
      ${{r.desc ? `<div style="font-size:11px;color:var(--muted);margin-top:3px;line-height:1.38">${{escHtml(r.desc)}}</div>` : ""}}
      ${{r.yuga ? `<div style="font-size:9.5px;color:var(--muted);margin-top:3px;opacity:0.8">${{escHtml(r.yuga)}}</div>` : ""}}
    </div>`;
  }}).join("") || '<div class="insp-empty">No matching links in the current filter.</div>';

  box.innerHTML = `
    <div class="insp-sticky-head">
      <div class="insp-head">
        <div class="insp-title-wrap">
          <div class="insp-name-row">
            <div class="insp-name">${{escHtml(n.id)}}</div>
            <span class="prov-badge ${{provCls}}" title="Appearance source: ${{escHtml(n.app_src.replace(/_/g, ' '))}}">${{escHtml(provLbl)}}</span>
          </div>
          ${{n.name_hi ? `<div class="insp-hi">${{escHtml(n.name_hi)}}</div>` : ""}}
          ${{meta ? `<div class="insp-meta" title="${{escHtml(meta)}}">${{escHtml(meta)}}</div>` : ""}}
        </div>
        <div class="insp-head-actions">
          <button class="insp-icon" id="insp-back-btn" title="Previous character" aria-label="Back" ${{inspHistory.length ? "" : "disabled"}}>${{BACK_SVG}}</button>
          <button class="insp-icon" id="insp-share-btn" title="Copy shareable link" aria-label="Share link">${{SHARE_SVG}}</button>
          <button class="insp-icon ${{isBm ? 'saved' : ''}}" id="bm-btn" title="Bookmark character" aria-label="Bookmark" aria-pressed="${{isBm}}">${{isBm ? STAR_SVG_ON : STAR_SVG_OFF}}</button>
          <button class="insp-icon" id="insp-close" title="Close inspector (Esc)" aria-label="Close inspector">${{CLOSE_SVG}}</button>
        </div>
      </div>
    </div>
    <div class="insp-scroll">
      <div class="sprite-stage" id="insp-stage-wrap">
        <div id="insp-stage">${{renderCharacterSvg(n, {{width:260, height:340, facing:inspFacing, pedestal:inspPedestal}})}}</div>
        <div class="stage-hud">
          <button class="stage-pill" id="insp-face-btn" title="Flip character facing direction">{ico_flip} Facing: R</button>
          <button class="stage-pill" id="insp-ped-btn" title="Cycle pedestal style">{ico_sparkles} Base: ${{inspPedestal}}</button>
        </div>
      </div>
      <div class="insp-actions">
        <button class="insp-act-btn primary" id="insp-cmp-btn">{ico_compare} Compare</button>
        <button class="insp-act-btn" id="copy-pr-btn">{ico_copy} Prompt</button>
        <div class="insp-export-wrap">
          <button class="insp-act-btn" id="insp-exp-toggle" style="width:100%" aria-haspopup="menu" aria-expanded="false">{ico_download} Export</button>
          <div class="insp-export-menu" id="insp-exp-menu" role="menu">
            <button class="insp-menu-item" id="copy-svg-btn" role="menuitem">Copy SVG <span>Vector</span></button>
            <button class="insp-menu-item" id="dl-svg-btn" role="menuitem">Download SVG <span>.svg</span></button>
            <button class="insp-menu-item" id="dl-png-btn" role="menuitem">Download PNG <span>540×720</span></button>
            <button class="insp-menu-item" id="dl-card-btn" role="menuitem">Reel Card PNG <span>9:16</span></button>
          </div>
        </div>
      </div>
      <div class="insp-tabs" role="tablist" aria-label="Character details">
        <button class="insp-tab ${{inspTab==='overview'?'active':''}}" role="tab" data-it="overview" aria-selected="${{inspTab==='overview'}}">Overview</button>
        <button class="insp-tab ${{inspTab==='lore'?'active':''}}" role="tab" data-it="lore" aria-selected="${{inspTab==='lore'}}">Lore &amp; Traits</button>
        <button class="insp-tab ${{inspTab==='links'?'active':''}}" role="tab" data-it="links" aria-selected="${{inspTab==='links'}}">Links (${{rels.length}})</button>
      </div>
      <div class="insp-tab-pane ${{inspTab==='overview'?'active':''}}" data-ip="overview" role="tabpanel">
        <div>
          <span class="chip gold">${{escHtml(n.tradition)}}</span><span class="chip">${{escHtml(n.yuga)}}</span>
          <span class="chip">${{escHtml(n.race)}}</span><span class="chip">${{escHtml(n.realm)}}</span>
        </div>
        <div class="insp-kpi-row">
          <div class="insp-kpi"><div class="insp-kpi-val">${{rels.length}}</div><div class="insp-kpi-lbl">Links</div></div>
          <div class="insp-kpi"><div class="insp-kpi-val">${{(n.deeds||[]).length}}</div><div class="insp-kpi-lbl">Deeds</div></div>
          <div class="insp-kpi"><div class="insp-kpi-val">${{(n.weapons||[]).length}}</div><div class="insp-kpi-lbl">Weapons</div></div>
        </div>
        ${{n.bio ? `<p class="insp-bio">${{escHtml(n.bio)}}</p>` : ""}}
        ${{n.symbolism ? `<div class="insp-callout"><b>Symbolism:</b> ${{escHtml(n.symbolism)}}</div>` : ""}}
        ${{n.source ? `<div class="insp-source"><span>Source</span>${{n.ref_url && /^https?:\\/\\//i.test(n.ref_url) ? `<a href="${{escHtml(n.ref_url)}}" target="_blank" rel="noopener">${{escHtml(n.source)}} ↗</a>` : `<span>${{escHtml(n.source)}}</span>`}}</div>` : ""}}
      </div>
      <div class="insp-tab-pane ${{inspTab==='lore'?'active':''}}" data-ip="lore" role="tabpanel">
        ${{loreRows ? `<div class="insp-dl">${{loreRows}}</div>` : '<div class="insp-empty">No curated trait details yet.</div>'}}
        ${{(n.deeds||[]).length ? `<div class="sec-h">Key Deeds (${{n.deeds.length}})</div><ul class="deed-list">${{n.deeds.map(d => `<li>${{escHtml(d)}}</li>`).join("")}}</ul>` : ""}}
      </div>
      <div class="insp-tab-pane ${{inspTab==='links'?'active':''}}" data-ip="links" role="tabpanel">
        ${{rels.length > 5 ? `<input class="rel-filter" id="insp-rel-filter" type="search" placeholder="Filter ${{rels.length}} links by name or relation…" aria-label="Filter relationships" />` : ""}}
        <div id="insp-rel-list">${{relHtml(rels)}}</div>
      </div>
    </div>
  `;
  box.classList.remove("open");
  void box.offsetWidth;
  box.classList.add("open");
  document.body.classList.add("inspector-open");
  const tabs = Array.from(box.querySelectorAll(".insp-tab"));
  const setTab = (key) => {{
    inspTab = key;
    tabs.forEach(t => {{
      const on = t.dataset.it === key;
      t.classList.toggle("active", on);
      t.setAttribute("aria-selected", String(on));
    }});
    box.querySelectorAll(".insp-tab-pane").forEach(p => p.classList.toggle("active", p.dataset.ip === key));
  }};
  tabs.forEach((t, idx) => {{
    t.onclick = () => setTab(t.dataset.it);
    t.onkeydown = ev => {{
      if (ev.key === "ArrowRight") {{ ev.preventDefault(); const nt = tabs[(idx + 1) % tabs.length]; nt.focus(); setTab(nt.dataset.it); }}
      else if (ev.key === "ArrowLeft") {{ ev.preventDefault(); const pt = tabs[(idx - 1 + tabs.length) % tabs.length]; pt.focus(); setTab(pt.dataset.it); }}
    }};
  }});
  const rf = document.getElementById("insp-rel-filter");
  if (rf) {{
    rf.oninput = () => {{
      const q = rf.value.trim().toLowerCase();
      const filtered = q ? rels.filter(r => r.to.toLowerCase().includes(q) || r.label.toLowerCase().includes(q) || (r.desc||"").toLowerCase().includes(q)) : rels;
      document.getElementById("insp-rel-list").innerHTML = relHtml(filtered);
    }};
  }}
  document.getElementById("insp-back-btn").onclick = () => {{
    const prev = inspHistory.pop();
    if (prev) inspect(prev, true, true);
  }};
  document.getElementById("insp-share-btn").onclick = e => copyText(location.href, e.currentTarget);
  document.getElementById("bm-btn").onclick = e => {{
    const btn = e.currentTarget;
    if (bookmarks.has(id)) {{ bookmarks.delete(id); btn.innerHTML = STAR_SVG_OFF; btn.classList.remove("saved"); btn.setAttribute("aria-pressed", "false"); }}
    else {{ bookmarks.add(id); btn.innerHTML = STAR_SVG_ON; btn.classList.add("saved"); btn.setAttribute("aria-pressed", "true"); }}
    saveBookmarks();
  }};
  const renderInspStage = () => {{
    document.getElementById("insp-stage").innerHTML = renderCharacterSvg(n, {{width:260, height:340, facing:inspFacing, pedestal:inspPedestal}});
    document.getElementById("insp-face-btn").innerHTML = "{ico_flip} Facing: " + (inspFacing === 1 ? "R" : "L");
    document.getElementById("insp-ped-btn").innerHTML = "{ico_sparkles} Base: " + inspPedestal;
  }};
  document.getElementById("insp-face-btn").onclick = () => {{ inspFacing = inspFacing === 1 ? -1 : 1; renderInspStage(); }};
  document.getElementById("insp-ped-btn").onclick = () => {{
    const order = ["none", "lotus", "arch"];
    inspPedestal = order[(order.indexOf(inspPedestal) + 1) % order.length];
    renderInspStage();
  }};
  const expToggle = document.getElementById("insp-exp-toggle");
  const expMenu = document.getElementById("insp-exp-menu");
  const closeExp = () => {{ expMenu.classList.remove("open"); expToggle.setAttribute("aria-expanded", "false"); }};
  expToggle.onclick = ev => {{
    ev.stopPropagation();
    const open = expMenu.classList.toggle("open");
    expToggle.setAttribute("aria-expanded", String(open));
  }};
  box.onclick = ev => {{ if (!ev.target.closest(".insp-export-wrap")) closeExp(); }};
  document.getElementById("insp-cmp-btn").onclick = () => openCompare(id, selected === "Krishna" ? "Arjuna" : "Krishna");
  document.getElementById("insp-close").onclick = () => {{ box.classList.remove("open"); document.body.classList.remove("inspector-open"); selected = null; renderTree(); refresh3D(); }};
  document.getElementById("copy-pr-btn").onclick = e => copyText(promptText, e.target);
  document.getElementById("copy-svg-btn").onclick = e => {{ copyText(renderCharacterSvg(n, {{width:360, height:480, facing:inspFacing, pedestal:inspPedestal}}), e.target); closeExp(); }};
  document.getElementById("dl-svg-btn").onclick = () => {{
    const blob = new Blob([renderCharacterSvg(n, {{width:360, height:480, facing:inspFacing, pedestal:inspPedestal}})], {{type:"image/svg+xml;charset=utf-8"}});
    const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = `${{id.toLowerCase().replace(/[^a-z0-9]+/g,"-")}}.svg`; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1500);
    closeExp();
  }};
  document.getElementById("dl-png-btn").onclick = () => {{
    const svgXml = renderCharacterSvg(n, {{width:540, height:720, facing:inspFacing, pedestal:inspPedestal}});
    const img = new Image();
    img.onload = () => {{
      const cv = document.createElement("canvas"); cv.width = 540; cv.height = 720;
      cv.getContext("2d").drawImage(img, 0, 0);
      const a = document.createElement("a"); a.href = cv.toDataURL("image/png"); a.download = `${{id.toLowerCase().replace(/[^a-z0-9]+/g,"-")}}.png`; a.click();
    }};
    img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svgXml);
    closeExp();
  }};
  document.getElementById("dl-card-btn").onclick = () => {{
    closeExp();
    const isLight = document.body.classList.contains("light");
    const bg = isLight ? "#f3ead6" : "#120d16";
    const fg = isLight ? "#241914" : "#f6e8c8";
    const sub = isLight ? "#6b5442" : "#c8b38e";
    const gold = "#dca63c";
    const esc = s => String(s || "").replace(/[&<>"]/g, m => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}}[m]));
    const sprite = renderCharacterSvg(n, {{width:420, height:540, facing:inspFacing, pedestal:inspPedestal}});
    const spriteInner = sprite.replace(/^<svg[^>]*>/, "").replace(/<\\/svg>$/, "");
    const rawBlurb = (n.symbolism || n.bio || "").replace(/\\s+/g, " ").trim().slice(0, 130);
    const wrapLines = (txt, max = 42) => {{
      const words = txt.split(" "); const lines = []; let cur = "";
      for (const w of words) {{
        if ((cur + " " + w).trim().length <= max) cur = (cur + " " + w).trim();
        else {{ if (cur) lines.push(cur); cur = w; if (lines.length === 2) break; }}
      }}
      if (cur && lines.length < 3) lines.push(cur);
      return lines;
    }};
    const blurbLines = rawBlurb ? wrapLines(rawBlurb) : [];
    const blurbSvg = blurbLines.length
      ? `<text x="270" y="808" text-anchor="middle" fill="${{fg}}" font-family="sans-serif" font-size="14" opacity="0.9">${{blurbLines.map((ln, idx) => `<tspan x="270" dy="${{idx === 0 ? 0 : 20}}">${{esc(ln)}}</tspan>`).join("")}}</text>`
      : "";
    const cardSvg = `<svg xmlns="http://www.w3.org/2000/svg" width="540" height="960" viewBox="0 0 540 960">
      <rect width="540" height="960" fill="${{bg}}"/>
      <rect x="20" y="20" width="500" height="920" rx="22" fill="none" stroke="${{gold}}" stroke-width="3"/>
      <rect x="30" y="30" width="480" height="900" rx="16" fill="none" stroke="${{gold}}" stroke-width="1" opacity="0.55"/>
      <text x="270" y="74" text-anchor="middle" fill="${{gold}}" font-family="sans-serif" font-size="13" letter-spacing="3">${{esc(n.tradition.toUpperCase())}} · ${{esc(n.yuga.toUpperCase())}}</text>
      <g transform="translate(60,92)">${{spriteInner}}</g>
      <text x="270" y="688" text-anchor="middle" fill="${{fg}}" font-family="Georgia, serif" font-size="40" font-weight="700">${{esc(n.id)}}</text>
      ${{n.name_hi ? `<text x="270" y="726" text-anchor="middle" fill="${{gold}}" font-family="serif" font-size="24">${{esc(n.name_hi)}}</text>` : ""}}
      <text x="270" y="766" text-anchor="middle" fill="${{sub}}" font-family="sans-serif" font-size="15">${{esc(n.race)}} · ${{esc(n.realm)}}</text>
      ${{blurbSvg}}
      <text x="270" y="902" text-anchor="middle" fill="${{sub}}" font-family="sans-serif" font-size="11" letter-spacing="2">MYTHOPEDIA ATLAS</text>
    </svg>`;
    const img = new Image();
    img.onload = () => {{
      const cv = document.createElement("canvas"); cv.width = 540; cv.height = 960;
      cv.getContext("2d").drawImage(img, 0, 0);
      const a = document.createElement("a"); a.href = cv.toDataURL("image/png"); a.download = `${{id.toLowerCase().replace(/[^a-z0-9]+/g,"-")}}-card.png`; a.click();
    }};
    img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(cardSvg);
  }};
  if (layout === "sphere3d" && G3D && adj.has(id)) {{
    if (recenter) fly3DToNode(id);
    refresh3D();
  }} else if (layout === "ego" && adj.has(id)) {{
    morphToLayout("ego", focusHops || 2);
    flyCameraTo({{x:-680, y:-520, w:1360, h:1040}}, 420);
  }} else if (recenter && adj.has(id)) {{
    const p = targetPos.get(id) || curPos(id);
    const nw = Math.min(view.w, 1300), nh = Math.min(view.h, 960);
    flyCameraTo({{x: p.x - nw / 2, y: p.y - nh / 2, w: nw, h: nh}}, 420);
  }}
  renderTree(); refresh3D(); updateMinimap();
}}

// Shortest Path
function runPath(a, b) {{
  const aId = linkedNodes.find(n => n.id.toLowerCase() === a.toLowerCase())?.id;
  const bId = linkedNodes.find(n => n.id.toLowerCase() === b.toLowerCase())?.id;
  const out = document.getElementById("path-out");
  pathNodes = new Set(); pathEdges = new Set();
  if (!aId || !bId) {{ out.textContent = "Choose two linked character names."; renderTree(); return; }}
  history.replaceState(null, "", `#path=${{encodeURIComponent(aId)}},${{encodeURIComponent(bId)}}`);
  const q = [[aId, []]], seen = new Set([aId]); let found = null;
  while (q.length) {{
    const [cur, path] = q.shift();
    if (cur === bId) {{ found = path; break; }}
    for (const r of (adj.get(cur)||[])) if (!seen.has(r.to)) {{ seen.add(r.to); q.push([r.to, path.concat([r])]); }}
  }}
  if (!found) {{ out.textContent = "No path found between these characters."; renderTree(); return; }}
  pathNodes.add(aId); found.forEach(s => {{ pathNodes.add(s.to); pathEdges.add(`${{s.from}}|${{s.to}}`); }});
  out.innerHTML = `<div><b>${{found.length}} hop(s):</b> ${{[escHtml(aId)].concat(found.map(s => `[${{escHtml(s.label)}}] ${{escHtml(s.to)}}`)).join(" → ")}}</div>` +
    found.filter(s => s.desc).map(s => `<div style="color:var(--muted);font-size:10.5px;margin-top:3px">• ${{escHtml(s.desc)}}</div>`).join("");
  if (layout === "sphere3d" && G3D) {{
    fly3DToNode(aId);
    refresh3D();
  }} else {{
    // Frame bounding box smoothly!
    const pts = [...pathNodes].map(id => curPos(id));
    const minX = Math.min(...pts.map(p => p.x)), maxX = Math.max(...pts.map(p => p.x));
    const minY = Math.min(...pts.map(p => p.y)), maxY = Math.max(...pts.map(p => p.y));
    const pad = 260, w = Math.max(850, maxX - minX + pad * 2), h = Math.max(640, maxY - minY + pad * 2);
    flyCameraTo({{x:(minX+maxX)/2 - w/2, y:(minY+maxY)/2 - h/2, w, h}}, 460);
  }}
  renderTree(); refresh3D(); updateMinimap();
}}

// Directory (ALL 1,931!)
let dirPage = 0; const PAGE_SZ = 48;
function renderDir() {{
  const filtered = DATA.chars.filter(n => matchFilter(n, "dir-"));
  const pages = Math.max(1, Math.ceil(filtered.length / PAGE_SZ));
  dirPage = Math.min(dirPage, pages - 1);
  const slice = filtered.slice(dirPage * PAGE_SZ, (dirPage + 1) * PAGE_SZ);
  document.getElementById("dir-count").textContent = `${{slice.length}} of ${{filtered.length.toLocaleString()}} matching`;
  document.getElementById("page-info").textContent = `Page ${{dirPage + 1}} / ${{pages}}`;
  document.getElementById("dir-grid").innerHTML = slice.map(c => `
    <div class="char-card" onclick="openCharFromDir('${{escHtml(c.id.replace(/'/g,"\\\\'"))}}')">
      <div class="sprite-box">${{renderCharacterSvg(c, {{width:180, height:220}})}}</div>
      <div style="font-family:var(--font-display);font-size:19px;font-weight:700;color:var(--gold-hi);line-height:1.1">${{escHtml(c.id)}}</div>
      ${{c.name_hi ? `<div style="font-size:12px;color:var(--muted);margin-bottom:4px">${{escHtml(c.name_hi)}}</div>` : ""}}
      <div style="margin-top:4px"><span class="chip gold">${{escHtml(c.yuga)}}</span><span class="chip">${{escHtml(c.race)}}</span></div>
      <div style="font-size:10.5px;color:var(--muted)">${{escHtml(c.realm)}} · ${{escHtml(c.app_src.replace("_"," "))}}</div>
    </div>`).join("");
}}
function openCharFromDir(id) {{
  switchTab("tree-pane");
  inspect(id, true);
}}

// Script -> Cast
function analyzeScript() {{
  const title = document.getElementById("sc-title").value || "";
  const text = document.getElementById("sc-text").value || "";
  const style = document.getElementById("sc-style").value;
  const toks = (title + " " + text).match(/[A-Za-z]+|[\\u0900-\\u097f]+/g) || [];
  const cast = [], seen = new Set();
  for (let i = 0; i < toks.length - 1; i++) {{
    const c = nameIdx.get(`${{toks[i].toLowerCase()}} ${{toks[i+1].toLowerCase()}}`);
    if (c && !seen.has(c.id)) {{ cast.push(c); seen.add(c.id); }}
  }}
  for (const t of toks) {{
    const c = nameIdx.get(t.toLowerCase()) || nameIdx.get(t);
    if (c && !seen.has(c.id)) {{ cast.push(c); seen.add(c.id); }}
    if (cast.length >= 6) break;
  }}
  const low = (title + " " + text).toLowerCase();
  const biome = low.includes("lanka") || low.includes("ocean") ? "ocean_shore" : low.includes("kailash") || low.includes("himalaya") ? "himalaya_snow" : low.includes("kurukshetra") || low.includes("battle") ? "battlefield" : low.includes("courtyard") || low.includes("palace") ? "royal_courtyard" : "temple_courtyard";
  const out = document.getElementById("sc-out");
  if (!cast.length) {{ out.innerHTML = '<div class="group-box">No named catalog characters detected — try Rama, Hanuman, Sita, Krishna, Arjuna, Durga, or Devanagari names.</div>'; return; }}
  const cSet = new Set(cast.map(c => c.id));
  const links = DATA.edges.filter(e => cSet.has(e.from) && cSet.has(e.to));
  out.innerHTML = `<div class="group-box" style="margin-bottom:12px"><div><b>Biome hint:</b> <span class="chip gold">${{escHtml(biome)}}</span> <b>Cast:</b> ${{cast.map(c => escHtml(c.id)).join(", ")}}</div>
    ${{links.map(e => `<div class="stat-line">• <b>${{escHtml(e.from)}}</b> [${{escHtml(e.relation_label||e.relation)}}] <b>${{escHtml(e.to)}}</b> — ${{escHtml(e.description)}}</div>`).join("")}}</div>
    <div class="grid">${{cast.map((c, idx) => `<div class="char-card"><div class="sprite-box">${{renderCharacterSvg(c, {{width:180, height:220}})}}</div>
      <div style="font-family:var(--font-display);font-size:19px;font-weight:700;color:var(--gold-hi)">${{escHtml(c.id)}}</div>
      <div style="margin:4px 0"><span class="chip gold">${{escHtml(c.yuga)}}</span><span class="chip">${{escHtml(c.race)}}</span></div>
      <div class="stat-line" style="margin-bottom:8px">${{escHtml(makePrompt(c, style).slice(0,110))}}…</div>
      <button class="btn sec" data-pr="${{idx}}">Copy Prompt</button></div>`).join("")}}</div>`;
  out.querySelectorAll("[data-pr]").forEach(btn => btn.onclick = () => copyText(makePrompt(cast[Number(btn.dataset.pr)], style), btn));
}}

// Command Palette (Cmd+K / /)
const cmdBg = document.getElementById("cmd-backdrop"), cmdInp = document.getElementById("cmd-input"), cmdRes = document.getElementById("cmd-results");
let cmdHits = [], cmdIdx = 0;
function openCmd() {{ cmdBg.classList.add("open"); cmdInp.value = ""; updateCmd(); setTimeout(() => cmdInp.focus(), 20); }}
function closeCmd() {{ cmdBg.classList.remove("open"); }}
function updateCmd() {{
  const q = cmdInp.value.trim().toLowerCase();
  cmdHits = (q ? DATA.chars.filter(c => (c.id+" "+c.name_hi+" "+c.name_iast+" "+c.race+" "+c.yuga+" "+(c.aliases||[]).join(" ")).toLowerCase().includes(q)) : linkedNodes).slice(0, 14);
  cmdIdx = 0;
  cmdRes.innerHTML = cmdHits.map((c, i) => `
    <div class="cmd-item${{i===0?" sel":""}}" data-id="${{escHtml(c.id)}}">
      <div class="cmd-thumb">${{renderCharacterSvg(c, {{width:60, height:80}})}}</div>
      <div style="min-width:0;flex:1">
        <div style="font-family:var(--font-display);font-size:17px;font-weight:700;color:var(--gold-hi)">${{escHtml(c.id)}} ${{c.name_hi ? `<span style="font-size:12px;color:var(--muted)">(${{escHtml(c.name_hi)}})</span>` : ""}}</div>
        <div style="font-size:11px;color:var(--muted)">${{escHtml(c.yuga)}} · ${{escHtml(c.race)}} · ${{escHtml(c.realm)}}${{c.linked ? " · in graph" : ""}}</div>
      </div>
    </div>`).join("") || '<div class="stat-line" style="padding:12px">No matching character.</div>';
  cmdRes.querySelectorAll(".cmd-item").forEach(el => el.onclick = () => {{ closeCmd(); openCharFromDir(el.dataset.id); }});
}}
cmdInp.oninput = updateCmd;
cmdInp.onkeydown = e => {{
  const items = cmdRes.querySelectorAll(".cmd-item");
  if (e.key === "ArrowDown" && items.length) {{ e.preventDefault(); cmdIdx = (cmdIdx + 1) % items.length; items.forEach((x,i)=>x.classList.toggle("sel",i===cmdIdx)); items[cmdIdx].scrollIntoView({{block:"nearest"}}); }}
  if (e.key === "ArrowUp" && items.length) {{ e.preventDefault(); cmdIdx = (cmdIdx - 1 + items.length) % items.length; items.forEach((x,i)=>x.classList.toggle("sel",i===cmdIdx)); items[cmdIdx].scrollIntoView({{block:"nearest"}}); }}
  if (e.key === "Enter" && cmdHits[cmdIdx]) {{ closeCmd(); openCharFromDir(cmdHits[cmdIdx].id); }}
}};
cmdBg.onclick = e => {{ if (e.target === cmdBg) closeCmd(); }};

// Side-by-side Compare modal
const cmpBg = document.getElementById("cmp-backdrop");
function openCompare(aName, bName) {{
  if (aName) document.getElementById("cmp-a").value = aName;
  if (bName) document.getElementById("cmp-b").value = bName;
  cmpBg.classList.add("open");
  runCompare();
}}
function findCharAny(nm) {{ return nameIdx.get(String(nm||"").trim().toLowerCase()) || charMap.get(String(nm||"").trim()) || null; }}
function runCompare() {{
  const ca = findCharAny(document.getElementById("cmp-a").value);
  const cb = findCharAny(document.getElementById("cmp-b").value);
  const grid = document.getElementById("cmp-grid"), pBox = document.getElementById("cmp-path");
  if (!ca || !cb) {{ grid.innerHTML = ""; pBox.textContent = "Choose two valid catalog characters to compare."; return; }}
  // BFS path between ca & cb
  let pathText = "Not directly connected in the relationship graph yet.";
  if (adj.has(ca.id) && adj.has(cb.id)) {{
    const q = [[ca.id, []]], seen = new Set([ca.id]); let found = null;
    while (q.length) {{
      const [cur, path] = q.shift();
      if (cur === cb.id) {{ found = path; break; }}
      for (const r of (adj.get(cur)||[])) if (!seen.has(r.to)) {{ seen.add(r.to); q.push([r.to, path.concat([r])]); }}
    }}
    if (found) pathText = `<b>Connection (${{found.length}} ${{found.length===1?"hop":"hops"}}):</b> ` + [escHtml(ca.id)].concat(found.map(s => `[${{escHtml(s.label)}}] ${{escHtml(s.to)}}`)).join(" → ");
  }}
  pBox.innerHTML = pathText;
  const colHtml = (c, facing) => `
    <div class="cmp-col">
      <div class="sprite-box" style="height:140px">${{renderCharacterSvg(c, {{width:160,height:210,facing}})}}</div>
      <div style="font-family:var(--font-display);font-size:21px;font-weight:700;color:var(--gold-hi)">${{escHtml(c.id)}} ${{c.name_hi ? `<span style="font-size:13px;color:var(--muted)">(${{escHtml(c.name_hi)}})</span>` : ""}}</div>
      <div style="margin:5px 0"><span class="chip gold">${{escHtml(c.tradition)}}</span><span class="chip">${{escHtml(c.yuga)}}</span><span class="chip">${{escHtml(c.race)}}</span><span class="chip">${{escHtml(c.realm)}}</span></div>
      ${{c.bio ? `<p style="margin:5px 0">${{escHtml(c.bio)}}</p>` : ""}}
      <div><b>Mount:</b> ${{escHtml(c.mount || "—")}}</div>
      <div><b>Weapons:</b> ${{escHtml((c.weapons||[]).join(", ") || "—")}}</div>
      <div><b>Festivals:</b> ${{escHtml((c.festivals||[]).join(", ") || "—")}}</div>
      <div><b>Links:</b> ${{(adj.get(c.id)||[]).length}} · <b>Deeds:</b> ${{(c.deeds||[]).length}}</div>
    </div>`;
  grid.innerHTML = colHtml(ca, 1) + colHtml(cb, -1);
}}
document.getElementById("cmp-open-btn").onclick = () => openCompare();
document.getElementById("cmp-close").onclick = () => cmpBg.classList.remove("open");
document.getElementById("cmp-run").onclick = runCompare;
cmpBg.onclick = e => {{ if (e.target === cmpBg) cmpBg.classList.remove("open"); }};

// Tabs & controls
function switchTab(id) {{
  document.querySelectorAll(".tab").forEach(b => b.classList.toggle("active", b.dataset.tab === id));
  document.querySelectorAll(".main-pane").forEach(p => p.classList.toggle("active", p.id === id));
  if (id === "dir-pane") renderDir();
  if (id === "script-pane") analyzeScript();
  if (id === "scene-pane") renderSceneComposer();
}}
document.querySelectorAll(".tab").forEach(b => b.onclick = () => switchTab(b.dataset.tab));
document.querySelectorAll("[data-layout]").forEach(b => b.onclick = () => {{
  morphToLayout(b.dataset.layout);
  if (b.dataset.layout === "yuga") flyCameraTo({{x:-1580, y:-920, w:3160, h:2080}}, 500);
  else if (b.dataset.layout === "ego") flyCameraTo({{x:-680, y:-520, w:1360, h:1040}}, 500);
  else if (b.dataset.layout === "tradition") flyCameraTo({{x:-1350, y:-1000, w:2700, h:2000}}, 500);
}});
document.getElementById("spin-btn").onclick = e => {{
  if (!G3D) return;
  const c = G3D.controls();
  c.autoRotate = !c.autoRotate;
  e.target.classList.toggle("active", c.autoRotate);
}};
document.querySelectorAll("[data-hops]").forEach(b => b.onclick = () => {{
  focusHops = Number(b.dataset.hops);
  document.querySelectorAll("[data-hops]").forEach(x => x.classList.toggle("active", x === b));
  renderTree(); refresh3D();
}});
document.getElementById("cmd-open-btn").onclick = openCmd;
document.getElementById("theme-btn").onclick = e => {{
  const isLight = document.body.classList.toggle("light");
  e.currentTarget.setAttribute("aria-pressed", String(isLight));
  renderTree(); refresh3D();
}};
const rail = document.getElementById("left-rail");
document.getElementById("rail-toggle").onclick = () => rail.classList.toggle("collapsed");
document.getElementById("rail-close").onclick = () => rail.classList.add("collapsed");
document.getElementById("mobile-toggle").onclick = () => rail.classList.toggle("collapsed");
document.getElementById("zoom-in").onclick = () => {{
  if (layout === "sphere3d" && G3D) {{ const p = G3D.cameraPosition(); G3D.cameraPosition({{x:p.x*0.76, y:p.y*0.76, z:p.z*0.76}}, null, 280); }}
  else flyCameraTo({{x:view.x+view.w*0.14, y:view.y+view.h*0.14, w:view.w*0.72, h:view.h*0.72}}, 240);
}};
document.getElementById("zoom-out").onclick = () => {{
  if (layout === "sphere3d" && G3D) {{ const p = G3D.cameraPosition(); G3D.cameraPosition({{x:p.x*1.3, y:p.y*1.3, z:p.z*1.3}}, null, 280); }}
  else flyCameraTo({{x:view.x-view.w*0.19, y:view.y-view.h*0.19, w:view.w*1.38, h:view.h*1.38}}, 240);
}};
document.getElementById("zoom-fit").onclick = () => {{
  if (layout === "sphere3d" && G3D) G3D.zoomToFit(500, 60);
  else flyCameraTo({{x:-1350, y:-1000, w:2700, h:2000}}, 380);
}};
function resetAll() {{
  selected = null; pathNodes = new Set(); pathEdges = new Set(); focusHops = 0;
  document.getElementById("inspector").classList.remove("open");
  document.body.classList.remove("inspector-open");
  document.getElementById("search").value = "";
  ["trad","yuga-sel","race-sel","realm-sel","verified-sel"].forEach(id => document.getElementById(id).value = "");
  yugaBar.querySelectorAll(".ypill").forEach(p => p.classList.toggle("active", p.dataset.yuga === ""));
  if (typeof renderLegend === "function") renderLegend();
  document.getElementById("path-out").textContent = "";
  history.replaceState(null, "", window.location.pathname);
  if (layout === "sphere3d" && G3D) {{ refresh3D(); G3D.zoomToFit(500, 60); }}
  else {{ morphToLayout("tradition", 0); flyCameraTo({{x:-1350, y:-1000, w:2700, h:2000}}, 420); }}
}}
document.getElementById("reset-btn").onclick = resetAll;
document.getElementById("brand-home").onclick = () => {{ switchTab("tree-pane"); resetAll(); }};
document.getElementById("find-btn").onclick = () => runPath(document.getElementById("from-inp").value.trim(), document.getElementById("to-inp").value.trim());
document.getElementById("sc-run-btn").onclick = analyzeScript;
document.getElementById("prev-page").onclick = () => {{ if (dirPage > 0) {{ dirPage--; renderDir(); }} }};
document.getElementById("next-page").onclick = () => {{ dirPage++; renderDir(); }};
document.getElementById("export-svg-btn").onclick = () => {{
  const blob = new Blob([new XMLSerializer().serializeToString(svg)], {{type:"image/svg+xml;charset=utf-8"}});
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "mythopedia-atlas.svg"; a.click();
}};
document.getElementById("export-png-btn").onclick = () => {{
  const xml = new XMLSerializer().serializeToString(svg), img = new Image();
  img.onload = () => {{
    const c = document.createElement("canvas"); c.width = 1800; c.height = 1200;
    const ctx = c.getContext("2d");
    ctx.fillStyle = document.body.classList.contains("light") ? "#f3ead6" : "#0e0b0a";
    ctx.fillRect(0, 0, c.width, c.height);
    ctx.drawImage(img, 0, 0, c.width, c.height);
    const a = document.createElement("a"); a.href = c.toDataURL("image/png"); a.download = "mythopedia-atlas.png"; a.click();
  }};
  img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(xml);
}};

["search","trad","yuga-sel","race-sel","realm-sel","verified-sel"].forEach(id => {{
  const node = document.getElementById(id);
  node.oninput = () => {{
    if (id === "yuga-sel") yugaBar.querySelectorAll(".ypill").forEach(p => p.classList.toggle("active", p.dataset.yuga === node.value));
    if (id === "trad" && typeof renderLegend === "function") renderLegend();
    renderTree(); refresh3D();
  }};
  node.onchange = node.oninput;
}});
["dir-search","dir-trad","dir-yuga","dir-race","dir-ver"].forEach(id => {{
  const node = document.getElementById(id); node.oninput = () => {{ dirPage = 0; renderDir(); }}; node.onchange = node.oninput;
}});
window.addEventListener("keydown", e => {{
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {{ e.preventDefault(); openCmd(); }}
  else if (e.key === "/" && !["INPUT","TEXTAREA"].includes(document.activeElement.tagName)) {{ e.preventDefault(); openCmd(); }}
  else if (e.key === "Escape") {{
    if (cmdBg.classList.contains("open")) closeCmd();
    else if (cmpBg.classList.contains("open")) cmpBg.classList.remove("open");
    else resetAll();
  }}
}});

// Smooth pan & wheel zoom
let dragging = false, sx = 0, sy = 0;
svg.addEventListener("click", () => {{ if (selected) {{ selected = null; document.getElementById("inspector").classList.remove("open"); document.body.classList.remove("inspector-open"); renderTree(); updateMinimap(); }} }});
svg.addEventListener("pointerdown", e => {{ if (e.target.closest(".node-g")) return; dragging = true; sx = e.clientX; sy = e.clientY; if (camRaf) cancelAnimationFrame(camRaf); }});
window.addEventListener("pointerup", () => dragging = false);
window.addEventListener("pointermove", e => {{
  if (!dragging) return;
  const r = svg.getBoundingClientRect();
  view.x -= (e.clientX - sx) * (view.w / r.width); view.y -= (e.clientY - sy) * (view.h / r.height);
  sx = e.clientX; sy = e.clientY; applyView(); updateMinimap();
}});
svg.addEventListener("wheel", e => {{
  e.preventDefault(); if (camRaf) cancelAnimationFrame(camRaf);
  const r = svg.getBoundingClientRect(), z = e.deltaY > 0 ? 1.12 : 0.89;
  const mx = view.x + ((e.clientX - r.left) / r.width) * view.w;
  const my = view.y + ((e.clientY - r.top) / r.height) * view.h;
  view.w *= z; view.h *= z; view.x = mx - ((e.clientX - r.left) / r.width) * view.w; view.y = my - ((e.clientY - r.top) / r.height) * view.h;
  applyView(); renderTree(); updateMinimap();
}}, {{ passive: false }});

// Restore shareable hash on load AND on same-document hash navigation!
function applyHash() {{
  const hash = decodeURIComponent((location.hash || "").slice(1));
  if (hash.startsWith("path=")) {{
    const [pa, pb] = hash.slice(5).split(",");
    if (pa && pb) {{ document.getElementById("from-inp").value = pa; document.getElementById("to-inp").value = pb; runPath(pa, pb); }}
  }} else if (hash.startsWith("compare=")) {{
    const [ca, cb] = hash.slice(8).split(",");
    if (ca && cb) openCompare(ca.trim(), cb.trim());
  }} else if (hash.startsWith("tab=")) {{
    const rawT = hash.slice(4).trim();
    const mapT = {{ tree: "tree-pane", atlas: "tree-pane", directory: "dir-pane", dir: "dir-pane", script: "script-pane", scene: "scene-pane" }};
    const t = mapT[rawT] || rawT;
    const btn = document.querySelector(`.tab[data-tab="${{t}}"]`);
    if (btn) btn.click();
  }} else if (hash === "theme=light" || hash === "theme=dark") {{
    const wantLight = hash === "theme=light";
    document.body.classList.toggle("light", wantLight);
    document.getElementById("theme-btn").setAttribute("aria-pressed", String(wantLight));
    localStorage.setItem("mp_theme", wantLight ? "light" : "dark");
    apply3DThemeLighting();
    refresh3D();
  }} else if (hash && charMap.has(hash)) {{
    inspect(hash, true);
    if (layout === "sphere3d" && G3D && adj.has(hash)) {{
      setTimeout(() => {{ if (selected === hash) fly3DToNode(hash); }}, 900);
    }}
  }}
}}
window.addEventListener("hashchange", applyHash);
// Multi-Character Scene Composer
const scnState = [
  {{ name: "Rama", facing: 1, pedestal: "none" }},
  {{ name: "Durga", facing: 1, pedestal: "arch" }},
  {{ name: "Hanuman", facing: -1, pedestal: "lotus" }},
  {{ name: "", facing: -1, pedestal: "none" }},
];
function buildComposerSvg() {{
  const isLight = document.body.classList.contains("light");
  const bg = isLight ? "#f3ead6" : "#120d16";
  const items = scnState
    .map(s => ({{ ...s, character: findCharAny(s.name) }}))
    .filter(s => s.character);
  if (!items.length) return "";
  return renderSceneSvg(items, {{ width: 1080, height: 600, background: bg, title: "Mythopedia Scene" }});
}}
function renderSceneComposer() {{
  const slots = document.getElementById("scn-slots");
  const prev = document.getElementById("scn-preview");
  if (!slots || !prev) return;
  slots.innerHTML = scnState.map((s, i) => `
    <div style="display:flex;flex-direction:column;gap:5px;min-width:190px;flex:1;padding:8px;border-radius:10px;border:1px solid var(--line-subtle);background:var(--panel-solid)">
      <div style="font-size:10px;font-weight:700;color:var(--muted);text-transform:uppercase;letter-spacing:0.05em">Slot ${{i + 1}}</div>
      <input data-scn-name="${{i}}" list="all-char-list" value="${{escHtml(s.name)}}" placeholder="Optional character…" />
      <div class="row" style="gap:4px">
        <button class="leg-pill" data-scn-face="${{i}}">Facing: ${{s.facing === 1 ? "R" : "L"}}</button>
        <button class="leg-pill" data-scn-ped="${{i}}">Base: ${{escHtml(s.pedestal)}}</button>
      </div>
    </div>
  `).join("");
  const drawPrev = () => {{
    const svgXml = buildComposerSvg();
    prev.innerHTML = svgXml
      ? svgXml.replace('<svg ', '<svg style="width:100%;max-width:980px;height:auto;border-radius:10px" ')
      : '<div class="insp-empty">Enter at least one character name above to compose a scene.</div>';
  }};
  slots.querySelectorAll("[data-scn-name]").forEach(inp => {{
    inp.oninput = () => {{ scnState[Number(inp.dataset.scnName)].name = inp.value; drawPrev(); }};
  }});
  slots.querySelectorAll("[data-scn-face]").forEach(btn => {{
    btn.onclick = () => {{
      const i = Number(btn.dataset.scnFace);
      scnState[i].facing = scnState[i].facing === 1 ? -1 : 1;
      btn.textContent = "Facing: " + (scnState[i].facing === 1 ? "R" : "L");
      drawPrev();
    }};
  }});
  slots.querySelectorAll("[data-scn-ped]").forEach(btn => {{
    btn.onclick = () => {{
      const i = Number(btn.dataset.scnPed);
      const order = ["none", "lotus", "arch"];
      scnState[i].pedestal = order[(order.indexOf(scnState[i].pedestal) + 1) % order.length];
      btn.textContent = "Base: " + scnState[i].pedestal;
      drawPrev();
    }};
  }});
  document.getElementById("scn-dl-svg").onclick = () => {{
    const xml = buildComposerSvg(); if (!xml) return;
    const blob = new Blob([xml], {{ type: "image/svg+xml;charset=utf-8" }});
    const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "mythopedia-scene.svg"; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1500);
  }};
  document.getElementById("scn-dl-png").onclick = () => {{
    const xml = buildComposerSvg(); if (!xml) return;
    const img = new Image();
    img.onload = () => {{
      const cv = document.createElement("canvas"); cv.width = 1080; cv.height = 600;
      cv.getContext("2d").drawImage(img, 0, 0);
      const a = document.createElement("a"); a.href = cv.toDataURL("image/png"); a.download = "mythopedia-scene.png"; a.click();
    }};
    img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(xml);
  }};
  drawPrev();
}}

// Start left rail collapsed on initial arrival so 3D Sphere / Constellation owns 100% of the canvas
rail.classList.add("collapsed");
document.querySelectorAll("[data-layout]").forEach(b => b.classList.toggle("active", b.dataset.layout === layout));
syncModeClass();
if (layout === "sphere3d" && G3D && !REDUCED) document.getElementById("spin-btn").classList.add("active");
renderTree(); updateMinimap();
applyHash();
</script>
</body>
</html>
"""
    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding="utf-8")
    return target
