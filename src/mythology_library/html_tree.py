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
                "headgear": "none", "prop": "none", "expression": "serene", "has_cape": False,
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

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Mythopedia — Illuminated Hindu Mythology Atlas</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Noto+Serif+Devanagari:wght@400;600&display=swap" rel="stylesheet" />
<script src="https://cdn.jsdelivr.net/npm/three@0.147.0/build/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/3d-force-graph@1.73.4"></script>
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

  /* Floating Right Inspector Sheet */
  #inspector {{
    position: absolute; top: 12px; right: 12px; bottom: 16px; width: 344px;
    padding: 16px; border-radius: 16px; background: var(--panel); backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px); border: 1px solid var(--line); box-shadow: var(--shadow);
    overflow-y: auto; z-index: 24;
    transform: translateX(calc(100% + 24px)); opacity: 0; pointer-events: none;
    transition: transform 340ms var(--ease), opacity 240ms var(--ease);
  }}
  #inspector.open {{ transform: translateX(0); opacity: 1; pointer-events: auto; }}
  .insp-head {{ display: flex; align-items: flex-start; justify-content: space-between; gap: 8px; }}
  .insp-name {{ font-family: var(--font-display); font-size: 28px; font-weight: 600; color: var(--gold-hi); line-height: 1.04; letter-spacing: -0.015em; }}
  .insp-hi {{ font-family: "Noto Serif Devanagari", serif; font-size: 14px; color: var(--muted); margin-top: 3px; }}
  .insp-meta {{ font-size: 11px; color: var(--muted); margin: 4px 0 10px; line-height: 1.4; }}
  .sprite-stage {{
    position: relative; display: flex; align-items: center; justify-content: center;
    height: 204px; border-radius: 12px; margin: 10px 0 12px;
    background:
      radial-gradient(circle at 50% 48%, rgba(220, 166, 60, 0.14) 0%, rgba(220, 166, 60, 0.03) 44%, transparent 66%),
      repeating-radial-gradient(circle at 50% 48%, transparent 0 42px, rgba(220, 166, 60, 0.07) 42px 43px),
      var(--card);
    border: 1px solid var(--line-subtle); overflow: hidden;
  }}
  .sprite-stage svg {{ width: 148px; height: 186px; animation: spriteReveal 380ms var(--ease); }}
  @keyframes spriteReveal {{ from {{ opacity: 0; transform: scale(0.92) translateY(8px); }} to {{ opacity: 1; transform: scale(1) translateY(0); }} }}
  .chip {{
    display: inline-flex; align-items: center; font-size: 10.5px; font-weight: 600;
    padding: 2.5px 8px; border-radius: 99px; border: 1px solid var(--line);
    background: var(--card); color: var(--ink); margin: 0 4px 4px 0;
  }}
  .chip.gold {{ border-color: var(--gold); color: var(--gold-hi); }}
  .rel-row {{
    padding: 7px 8px; border-radius: 8px; border: 1px solid transparent; cursor: pointer;
    margin-bottom: 4px; background: var(--card); transition: border-color 160ms var(--ease), background 160ms var(--ease), transform 140ms var(--ease);
  }}
  .rel-row:hover {{ border-color: var(--gold); background: var(--card-hover); transform: translateX(2px); }}
  .rel-dot {{ display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 6px; vertical-align: middle; }}
  .sec-h {{ font-size: 11.5px; font-weight: 700; color: var(--gold-hi); margin: 10px 0 5px; }}
  .deed-list {{ margin: 4px 0 0 16px; padding: 0; font-size: 12px; line-height: 1.45; }}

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
const REDUCED = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const TRAD_COLORS = {{
  Mahabharata:"#4f86d6", Ramayana:"#e49b3a", Vishnu:"#5ca0f2", Shiva:"#8faec9",
  Devi:"#dc526e", Puranas:"#d9a949", Upanishads:"#b994d6", Vedas:"#e8b44c",
  Asura:"#c25d52", Naga:"#45a882", Celestial:"#e4c778", Beast:"#9bc46a", Core:"#dfa93b"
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
let opaqueSphereGeo = null, selRingGeo = null, studioMatcapTex = null;
let armillaryGroup = null;
const opaqueNodeMats = new Map();
const labelTexCache = new Map();
function getStudioMatcapTex() {{
  if (studioMatcapTex) return studioMatcapTex;
  const T = window.THREE, sz = 256, c = document.createElement("canvas");
  c.width = sz; c.height = sz;
  const ctx = c.getContext("2d");
  // Neutral grayscale studio-lit sphere matcap: bright key light top-left, rich shadow bottom-right, subtle rim
  ctx.fillStyle = "#141418";
  ctx.fillRect(0, 0, sz, sz);
  const base = ctx.createRadialGradient(sz * 0.34, sz * 0.30, sz * 0.04, sz * 0.50, sz * 0.50, sz * 0.50);
  base.addColorStop(0.0, "#ffffff");
  base.addColorStop(0.22, "#f0f0f0");
  base.addColorStop(0.55, "#b8b8c0");
  base.addColorStop(0.84, "#4b4b55");
  base.addColorStop(0.95, "#787886");
  base.addColorStop(1.0, "#3a3a44");
  ctx.fillStyle = base;
  ctx.beginPath(); ctx.arc(sz / 2, sz / 2, sz / 2, 0, Math.PI * 2); ctx.fill();
  const spec = ctx.createRadialGradient(sz * 0.33, sz * 0.28, 2, sz * 0.33, sz * 0.28, sz * 0.20);
  spec.addColorStop(0, "rgba(255,255,255,0.72)");
  spec.addColorStop(1, "rgba(255,255,255,0)");
  ctx.fillStyle = spec;
  ctx.beginPath(); ctx.arc(sz / 2, sz / 2, sz / 2, 0, Math.PI * 2); ctx.fill();
  studioMatcapTex = new T.CanvasTexture(c);
  studioMatcapTex.needsUpdate = true;
  return studioMatcapTex;
}}
function getNameBadgeSprite(text, colorHex) {{
  const T = window.THREE, key = text + "|" + colorHex;
  let tex = labelTexCache.get(key);
  if (!tex) {{
    const c = document.createElement("canvas"), ctx = c.getContext("2d");
    ctx.font = "600 30px 'Plus Jakarta Sans', system-ui, sans-serif";
    const tw = Math.ceil(ctx.measureText(text).width);
    c.width = Math.max(128, tw + 44);
    c.height = 56;
    ctx.fillStyle = "rgba(12, 10, 22, 0.92)";
    const rr = 26;
    ctx.beginPath();
    ctx.moveTo(rr, 3); ctx.lineTo(c.width - rr, 3); ctx.quadraticCurveTo(c.width - 3, 3, c.width - 3, rr);
    ctx.lineTo(c.width - 3, c.height - rr); ctx.quadraticCurveTo(c.width - 3, c.height - 3, c.width - rr, c.height - 3);
    ctx.lineTo(rr, c.height - 3); ctx.quadraticCurveTo(3, c.height - 3, 3, c.height - rr);
    ctx.lineTo(3, rr); ctx.quadraticCurveTo(3, 3, rr, 3); ctx.closePath();
    ctx.fill();
    ctx.lineWidth = 3.5; ctx.strokeStyle = colorHex; ctx.stroke();
    ctx.font = "600 30px 'Plus Jakarta Sans', system-ui, sans-serif";
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillStyle = "#ffe6a1";
    ctx.fillText(text, c.width / 2, c.height / 2 + 1);
    tex = new T.CanvasTexture(c);
    tex.minFilter = T.LinearFilter;
    tex.needsUpdate = true;
    labelTexCache.set(key, tex);
  }}
  const sp = new T.Sprite(new T.SpriteMaterial({{ map: tex, transparent: true, depthTest: false, depthWrite: false }}));
  const aspect = tex.image.width / tex.image.height;
  sp.scale.set(9.5 * aspect, 9.5, 1);
  sp.renderOrder = 20;
  return sp;
}}
function getOpaqueNodeObj(n) {{
  if (!window.THREE) return false;
  const T = window.THREE;
  if (!opaqueSphereGeo) opaqueSphereGeo = new T.SphereGeometry(1, 28, 28);
  const isSel = selected === n.id;
  const isPath = pathNodes.has(n.id);
  const isLight = document.body.classList.contains("light");
  const isNbr = !isSel && !isPath && selected && (adj.get(selected) || []).some(e => e.to === n.id);
  const isDim = Boolean(selected) && !isSel && !isPath && !isNbr;
  const hex = isSel ? "#ffe89a" : isPath ? "#ffd466" : isDim ? (isLight ? "#bfb4a1" : "#343952") : (TRAD_COLORS[n.tradition] || "#dca63c");
  const state = isSel ? "sel" : isPath ? "path" : isDim ? "dim" : "std";
  const key = hex + "|" + state;
  let mat = opaqueNodeMats.get(key);
  if (!mat) {{
    if (isSel || isPath) {{
      mat = new T.MeshBasicMaterial({{
        color: new T.Color(hex),
        transparent: false,
        opacity: 1,
        depthWrite: true,
        depthTest: true,
      }});
    }} else {{
      mat = T.MeshMatcapMaterial
        ? new T.MeshMatcapMaterial({{
            color: new T.Color(hex),
            matcap: getStudioMatcapTex(),
            transparent: false,
            opacity: 1,
            depthWrite: true,
            depthTest: true,
          }})
        : new T.MeshBasicMaterial({{
            color: new T.Color(hex),
            transparent: false,
            opacity: 1,
            depthWrite: true,
            depthTest: true,
          }});
    }}
    opaqueNodeMats.set(key, mat);
  }}
  const mesh = new T.Mesh(opaqueSphereGeo, mat);
  const deg = (adj.get(n.id) || []).length;
  const baseRad = Math.cbrt(1 + deg / 4) * 3.8;
  const rad = isSel ? baseRad * 1.48 : isPath ? baseRad * 1.25 : isNbr ? baseRad * 1.12 : isDim ? baseRad * 0.8 : baseRad;
  mesh.scale.set(rad, rad, rad);
  mesh.renderOrder = 0;

  if (isSel || isPath) {{
    if (!selRingGeo) selRingGeo = new T.TorusGeometry(1.52, 0.11, 10, 48);
    const grp = new T.Group();
    grp.add(mesh);
    const ringMat = new T.MeshBasicMaterial({{ color: isSel ? 0xffe89a : 0xffd466, transparent: true, opacity: isSel ? 0.96 : 0.72 }});
    const r1 = new T.Mesh(selRingGeo, ringMat);
    r1.scale.set(rad, rad, rad);
    r1.rotation.x = Math.PI * 0.38;
    grp.add(r1);
    if (isSel) {{
      const r2 = new T.Mesh(selRingGeo, ringMat);
      r2.scale.set(rad * 1.18, rad * 1.18, rad * 1.18);
      r2.rotation.y = Math.PI * 0.42;
      r2.rotation.x = -0.3;
      grp.add(r2);
      const badge = getNameBadgeSprite(n.id, "#ffe89a");
      badge.position.set(0, rad * 1.65 + 7.5, 0);
      grp.add(badge);
    }}
    return grp;
  }}
  return mesh;
}}
function apply3DThemeLighting() {{
  if (!G3D || !window.THREE) return;
  const isLight = document.body.classList.contains("light");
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
  b.innerHTML = `${{lbl}}<span>${{cnt}}</span>`;
  b.onclick = () => setYugaFilter(val);
  yugaBar.appendChild(b);
}});

const legendEl = document.getElementById("legend");
Object.entries(REL_STYLE).forEach(([rel, st]) => {{
  const b = document.createElement("button");
  b.className = "leg-pill";
  b.innerHTML = `<span class="leg-sw" style="background:${{st.color}}"></span>${{st.label}}`;
  b.onclick = () => {{
    if (activeRelTypes.has(rel)) {{ activeRelTypes.delete(rel); b.classList.add("off"); }}
    else {{ activeRelTypes.add(rel); b.classList.remove("off"); }}
    renderTree(); refresh3D();
  }};
  legendEl.appendChild(b);
}});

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
// Inspector
function inspect(id, recenter = true) {{
  selected = id;
  const n = charMap.get(id); if (!n) return;
  history.replaceState(null, "", "#" + encodeURIComponent(id));
  const box = document.getElementById("inspector");
  const rels = (adj.get(id) || []).filter(r => activeRelTypes.has(r.rawRel));
  const fb = getFallback(n);
  const visDesc = (n.app_src === "race_fallback" || !n.attire) && fb ? fb : n.attire;
  const meta = [n.name_iast, n.pron ? `/${{n.pron}}/` : "", (n.aliases||[]).length ? `aka ${{n.aliases.join(", ")}}` : ""].filter(Boolean).join(" · ");
  const kv = (l, arr) => arr && arr.length ? `<div style="margin-top:5px;font-size:12px"><b>${{l}}:</b> ${{arr.join(", ")}}</div>` : "";
  const isBm = bookmarks.has(id);
  const promptText = makePrompt(n, "scroll");
  box.innerHTML = `
    <div class="insp-head">
      <div>
        <div class="insp-name">${{n.id}}</div>
        ${{n.name_hi ? `<div class="insp-hi">${{n.name_hi}}</div>` : ""}}
      </div>
      <div style="display:flex;gap:6px">
        <button class="icon-btn" id="bm-btn" style="height:30px;padding:0 8px" title="Bookmark character" aria-label="Bookmark">${{isBm ? STAR_SVG_ON : STAR_SVG_OFF}}</button>
        <button class="icon-btn" id="insp-close" style="height:30px;padding:0 8px" aria-label="Close inspector">${{CLOSE_SVG}}</button>
      </div>
    </div>
    ${{meta ? `<div class="insp-meta">${{meta}}</div>` : ""}}
    <div class="sprite-stage">${{renderCharacterSvg(n, {{width:260, height:340}})}}</div>
    <div class="row" style="margin-bottom:8px">
      <button class="btn sec" id="copy-pr-btn" style="white-space:nowrap">Prompt</button>
      <button class="btn sec" id="dl-svg-btn">SVG</button>
      <button class="btn sec" id="insp-cmp-btn">Compare</button>
    </div>
    <div>
      <span class="chip gold">${{n.tradition}}</span><span class="chip">${{n.yuga}}</span>
      <span class="chip">${{n.race}}</span><span class="chip">${{n.realm}}</span>
      <span class="chip">${{n.app_src.replace("_"," ")}}</span>
    </div>
    ${{n.bio ? `<p style="font-size:12.5px;line-height:1.5;margin:8px 0">${{n.bio}}</p>` : ""}}
    ${{n.symbolism ? `<div style="font-size:12px;color:var(--muted)"><b>Symbolism:</b> ${{n.symbolism}}</div>` : ""}}
    ${{visDesc ? `<div style="font-size:12px;color:var(--muted);margin-top:6px"><b>Appearance:</b> ${{visDesc}}</div>` : ""}}
    ${{n.mount ? `<div style="font-size:12px;color:var(--muted);margin-top:4px"><b>Mount:</b> ${{n.mount}}</div>` : ""}}
    ${{kv("Weapons", n.weapons)}}${{kv("Boons", n.boons)}}${{kv("Curses", n.curses)}}${{kv("Festivals", n.festivals)}}
    ${{n.source ? `<div style="font-size:11.5px;color:var(--muted);margin-top:6px"><b>Source:</b> ${{n.ref_url ? `<a href="${{n.ref_url}}" target="_blank" rel="noopener" style="color:var(--gold-hi)">${{n.source}}</a>` : n.source}}</div>` : ""}}
    ${{(n.deeds||[]).length ? `<div class="sec-h">Key Deeds</div><ul class="deed-list">${{n.deeds.map(d => `<li>${{d}}</li>`).join("")}}</ul>` : ""}}
    <div class="sec-h">Relationships (${{rels.length}})</div>
    ${{rels.map(r => {{
      const st = REL_STYLE[r.rawRel] || {{color:"#dfa93b"}};
      return `<div class="rel-row" onclick="inspect('${{r.to.replace(/'/g,"\\\\'")}}', true)">
        <div style="font-size:12px"><span class="rel-dot" style="background:${{st.color}}"></span><b>${{r.label}}</b> → ${{r.to}} <span style="color:var(--muted);font-size:10.5px">${{r.yuga}}</span></div>
        ${{r.desc ? `<div style="font-size:11px;color:var(--muted);margin-top:2px">${{r.desc}}</div>` : ""}}
      </div>`;
    }}).join("") || '<div class="stat-line">No attested links in graph yet.</div>'}}
  `;
  box.classList.add("open");
  document.body.classList.add("inspector-open");
  document.getElementById("bm-btn").onclick = e => {{
    const btn = e.currentTarget;
    if (bookmarks.has(id)) {{ bookmarks.delete(id); btn.innerHTML = STAR_SVG_OFF; }}
    else {{ bookmarks.add(id); btn.innerHTML = STAR_SVG_ON; }}
    saveBookmarks();
  }};
  document.getElementById("insp-cmp-btn").onclick = () => openCompare(id, selected === "Krishna" ? "Arjuna" : "Krishna");
  document.getElementById("insp-close").onclick = () => {{ box.classList.remove("open"); document.body.classList.remove("inspector-open"); selected = null; renderTree(); refresh3D(); }};
  document.getElementById("copy-pr-btn").onclick = e => copyText(promptText, e.target);
  document.getElementById("dl-svg-btn").onclick = () => downloadSvgChar(id);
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
  out.innerHTML = `<div><b>${{found.length}} hop(s):</b> ${{[aId].concat(found.map(s => `[${{s.label}}] ${{s.to}}`)).join(" → ")}}</div>` +
    found.filter(s => s.desc).map(s => `<div style="color:var(--muted);font-size:10.5px;margin-top:3px">• ${{s.desc}}</div>`).join("");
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
    <div class="char-card" onclick="openCharFromDir('${{c.id.replace(/'/g,"\\\\'")}}')">
      <div class="sprite-box">${{renderCharacterSvg(c, {{width:180, height:220}})}}</div>
      <div style="font-family:var(--font-display);font-size:19px;font-weight:700;color:var(--gold-hi);line-height:1.1">${{c.id}}</div>
      ${{c.name_hi ? `<div style="font-size:12px;color:var(--muted);margin-bottom:4px">${{c.name_hi}}</div>` : ""}}
      <div style="margin-top:4px"><span class="chip gold">${{c.yuga}}</span><span class="chip">${{c.race}}</span></div>
      <div style="font-size:10.5px;color:var(--muted)">${{c.realm}} · ${{c.app_src.replace("_"," ")}}</div>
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
  out.innerHTML = `<div class="group-box" style="margin-bottom:12px"><div><b>Biome hint:</b> <span class="chip gold">${{biome}}</span> <b>Cast:</b> ${{cast.map(c => c.id).join(", ")}}</div>
    ${{links.map(e => `<div class="stat-line">• <b>${{e.from}}</b> [${{e.relation_label||e.relation}}] <b>${{e.to}}</b> — ${{e.description}}</div>`).join("")}}</div>
    <div class="grid">${{cast.map((c, idx) => `<div class="char-card"><div class="sprite-box">${{renderCharacterSvg(c, {{width:180, height:220}})}}</div>
      <div style="font-family:var(--font-display);font-size:19px;font-weight:700;color:var(--gold-hi)">${{c.id}}</div>
      <div style="margin:4px 0"><span class="chip gold">${{c.yuga}}</span><span class="chip">${{c.race}}</span></div>
      <div class="stat-line" style="margin-bottom:8px">${{makePrompt(c, style).slice(0,110)}}…</div>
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
    <div class="cmd-item${{i===0?" sel":""}}" data-id="${{c.id.replace(/"/g,"&quot;")}}">
      <div class="cmd-thumb">${{renderCharacterSvg(c, {{width:60, height:80}})}}</div>
      <div style="min-width:0;flex:1">
        <div style="font-family:var(--font-display);font-size:17px;font-weight:700;color:var(--gold-hi)">${{c.id}} ${{c.name_hi ? `<span style="font-size:12px;color:var(--muted)">(${{c.name_hi}})</span>` : ""}}</div>
        <div style="font-size:11px;color:var(--muted)">${{c.yuga}} · ${{c.race}} · ${{c.realm}}${{c.linked ? " · in graph" : ""}}</div>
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
    if (found) pathText = `<b>Connection (${{found.length}} ${{found.length===1?"hop":"hops"}}):</b> ` + [ca.id].concat(found.map(s => `[${{s.label}}] ${{s.to}}`)).join(" → ");
  }}
  pBox.innerHTML = pathText;
  const colHtml = c => `
    <div class="cmp-col">
      <div class="sprite-box" style="height:140px">${{renderCharacterSvg(c, {{width:160,height:210}})}}</div>
      <div style="font-family:var(--font-display);font-size:21px;font-weight:700;color:var(--gold-hi)">${{c.id}} ${{c.name_hi ? `<span style="font-size:13px;color:var(--muted)">(${{c.name_hi}})</span>` : ""}}</div>
      <div style="margin:5px 0"><span class="chip gold">${{c.tradition}}</span><span class="chip">${{c.yuga}}</span><span class="chip">${{c.race}}</span><span class="chip">${{c.realm}}</span></div>
      ${{c.bio ? `<p style="margin:5px 0">${{c.bio}}</p>` : ""}}
      <div><b>Mount:</b> ${{c.mount || "—"}}</div>
      <div><b>Weapons:</b> ${{(c.weapons||[]).join(", ") || "—"}}</div>
      <div><b>Festivals:</b> ${{(c.festivals||[]).join(", ") || "—"}}</div>
      <div><b>Links:</b> ${{(adj.get(c.id)||[]).length}} · <b>Deeds:</b> ${{(c.deeds||[]).length}}</div>
    </div>`;
  grid.innerHTML = colHtml(ca) + colHtml(cb);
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
document.getElementById("theme-btn").onclick = () => {{ document.body.classList.toggle("light"); renderTree(); refresh3D(); }};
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
  else if (e.key === "Escape") {{ if (cmdBg.classList.contains("open")) closeCmd(); else resetAll(); }}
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
  }} else if (hash && charMap.has(hash)) {{
    inspect(hash, true);
    if (layout === "sphere3d" && G3D && adj.has(hash)) {{
      setTimeout(() => {{ if (selected === hash) fly3DToNode(hash); }}, 900);
    }}
  }}
}}
window.addEventListener("hashchange", applyHash);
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
