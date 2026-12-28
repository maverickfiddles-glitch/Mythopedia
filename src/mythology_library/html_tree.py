"""Zero-backend single-file interactive Encyclopedia & Relationship Tree (`mythology_library.html_tree`).

v0.8.0 "Living Encyclopedia" features:
  - 3 tabs: Relationship Tree | Directory (ALL 1,931 characters) | Script -> Cast & Prompts
  - Live inline SVG sprite previews (reusing `js/svg.cjs` as single source of truth!)
  - Copy Image Prompt, Download Character SVG, Export Graph SVG & Export Graph PNG
  - Directional arrowheads (`marker-end`) and hover tooltips (`<title>`) on graph edges
  - Tradition Clusters vs Yuga Timeline layout, 1/2-hop Focus mode, Tradition/Yuga/Race/Realm filters
  - Storytelling fields (`weapons`, `boons`, `curses`, `festivals`, `symbolism`) & clickable `reference_url`
  - Dark / Light parchment theme toggle, keyboard shortcuts (`/` search, `Esc` reset), mobile drawer
  - Shareable URL hashes (`#Krishna`, `#path=Abhimanyu,Krishna`)
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from mythology_library.catalog import _data_path

_SVG_JS_PATH = Path(__file__).resolve().parents[2] / "js" / "svg.cjs"


def _inline_svg_renderer_js() -> str:
    """Reuse `js/svg.cjs` directly so web & npm share the exact same SVG sprite renderer."""
    if _SVG_JS_PATH.is_file():
        code = _SVG_JS_PATH.read_text(encoding="utf-8")
        code = code.replace('"use strict";', "")
        code = re.sub(r"module\.exports\s*=\s*\{[^}]*\};?", "", code)
        return code
    return "function renderCharacterSvg(){return '';}"


def build_tree_html(out_path: str | Path = "tree.html") -> Path:
    """Write the self-contained 3-tab interactive `tree.html` encyclopedia & tree explorer."""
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
            "fallback": app.get("fallback_description", ""),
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

    # Ensure every edge node exists in all_chars for lookup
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

    payload = json.dumps({"chars": all_chars, "edges": rels}, ensure_ascii=False)
    svg_js = _inline_svg_renderer_js()

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Mythopedia — Hindu Mythology Encyclopedia &amp; Relationship Tree</title>
<style>
  :root {{
    --bg: #120d0c; --bg2: #261b16; --panel: #1c1513; --card: #140f0e; --ink: #f7ecd4; --muted: #b8a58b;
    --gold: #e0ae3e; --gold-hi: #ffe894; --accent: #a62632; --line: #3b2d26; --edge: #4e3b32;
  }}
  body.light {{
    --bg: #f4ebd8; --bg2: #e7d8ba; --panel: #fbf5e8; --card: #ffffff; --ink: #241914; --muted: #665143;
    --gold: #a67216; --gold-hi: #7a1c26; --accent: #9e2430; --line: #d4c09c; --edge: #bba47e;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: Georgia, serif; background: var(--bg); color: var(--ink); display: flex; flex-direction: column; height: 100vh; overflow: hidden; }}
  header {{ display: flex; align-items: center; gap: 10px; padding: 8px 14px; background: var(--panel); border-bottom: 1px solid var(--line); z-index: 20; }}
  header h1 {{ font-size: 16px; margin: 0; color: var(--gold-hi); white-space: nowrap; }}
  .tabs {{ display: flex; gap: 4px; margin-left: 8px; flex-wrap: nowrap; overflow-x: auto; }}
  .tab {{ padding: 6px 12px; border-radius: 6px; border: 1px solid transparent; background: transparent; color: var(--muted); cursor: pointer; font-family: system-ui, sans-serif; font-size: 12px; font-weight: 600; white-space: nowrap; }}
  .tab.active {{ background: var(--accent); border-color: var(--gold); color: #fff6de; }}
  .spacer {{ flex: 1; }}
  .icon-btn {{ width: auto; padding: 6px 10px; border-radius: 6px; border: 1px solid var(--line); background: var(--card); color: var(--ink); cursor: pointer; font-size: 12px; font-family: system-ui, sans-serif; white-space: nowrap; }}
  #mobile-toggle {{ display: none; }}
  #app {{ flex: 1; display: flex; overflow: hidden; position: relative; }}
  #sidebar {{ width: 365px; min-width: 320px; background: var(--panel); border-right: 1px solid var(--line); padding: 12px; display: flex; flex-direction: column; gap: 8px; overflow-y: auto; z-index: 15; }}
  .sub {{ font-size: 11.5px; color: var(--muted); font-family: system-ui, sans-serif; }}
  input, select, button, textarea {{ width: 100%; padding: 7px 9px; border-radius: 6px; border: 1px solid var(--line); background: var(--card); color: var(--ink); font-family: system-ui, sans-serif; font-size: 12px; }}
  button {{ background: var(--accent); border-color: var(--gold); cursor: pointer; font-weight: 600; color: #fff6de; }}
  button.sec {{ background: var(--bg2); border-color: var(--line); color: var(--ink); }}
  button:hover {{ filter: brightness(1.1); }}
  .row {{ display: flex; gap: 6px; }}
  .card {{ background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: 10px; font-family: system-ui, sans-serif; font-size: 12px; line-height: 1.45; }}
  .badge {{ display: inline-block; font-size: 10.5px; padding: 2px 7px; border-radius: 99px; border: 1px solid var(--gold); color: var(--gold-hi); margin: 0 4px 4px 0; }}
  .deed {{ margin: 4px 0 0 16px; padding: 0; }}
  .rel-item {{ padding: 5px 6px; border-bottom: 1px solid var(--line); cursor: pointer; border-radius: 4px; }}
  .rel-item:hover {{ background: var(--bg2); }}
  .main-pane {{ flex: 1; position: relative; overflow: hidden; display: none; }}
  .main-pane.active {{ display: flex; flex-direction: column; }}
  #tree-pane {{ background: radial-gradient(circle at 50% 45%, var(--bg2) 0%, var(--bg) 72%); }}
  svg#svg {{ width: 100%; height: 100%; cursor: grab; }}
  svg#svg:active {{ cursor: grabbing; }}
  .hint {{ position: absolute; bottom: 10px; right: 14px; font-family: system-ui, sans-serif; font-size: 11px; color: var(--muted); background: var(--panel); padding: 5px 9px; border-radius: 6px; border: 1px solid var(--line); opacity: 0.92; }}
  #dir-pane, #script-pane {{ padding: 16px; overflow-y: auto; gap: 12px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(195px, 1fr)); gap: 12px; margin-top: 10px; }}
  .char-card {{ background: var(--panel); border: 1px solid var(--line); border-radius: 10px; padding: 10px; cursor: pointer; transition: border-color .15s, transform .15s; font-family: system-ui, sans-serif; }}
  .char-card:hover {{ border-color: var(--gold); transform: translateY(-2px); }}
  .sprite-box {{ height: 155px; display: flex; align-items: center; justify-content: center; background: var(--bg2); border-radius: 8px; margin-bottom: 8px; overflow: hidden; }}
  .sprite-box svg {{ max-width: 100%; max-height: 150px; width: auto; height: 150px; }}
  .sprite-lg {{ display: flex; align-items: center; justify-content: center; background: var(--bg2); border-radius: 8px; padding: 8px; margin: 6px 0; }}
  .sprite-lg svg {{ width: 140px; height: 186px; }}
  #path-out {{ font-size: 11.5px; color: var(--gold-hi); line-height: 1.45; }}
  .pager {{ display: flex; gap: 8px; align-items: center; margin-top: 12px; justify-content: center; font-family: system-ui, sans-serif; font-size: 12px; }}
  .pager button {{ width: auto; padding: 6px 14px; }}
  @media (max-width: 820px) {{
    #mobile-toggle {{ display: inline-block; }}
    #sidebar {{ position: absolute; left: 0; top: 0; bottom: 0; width: 90vw; max-width: 360px; transform: translateX(-105%); transition: transform .2s ease; box-shadow: 0 0 30px rgba(0,0,0,0.5); }}
    #sidebar.open {{ transform: translateX(0); }}
    .hint {{ display: none; }}
  }}
</style>
</head>
<body>
<header>
  <button class="icon-btn" id="mobile-toggle">☰</button>
  <h1>Mythopedia</h1>
  <nav class="tabs">
    <button class="tab active" data-tab="tree-pane">Tree</button>
    <button class="tab" data-tab="dir-pane" id="dir-tab-btn">Directory</button>
    <button class="tab" data-tab="script-pane">Script → Cast</button>
  </nav>
  <div class="spacer"></div>
  <button class="icon-btn" id="theme-btn" title="Toggle Dark / Parchment Light Theme">☀ Theme</button>
</header>
<div id="app">
  <aside id="sidebar">
    <div class="sub" id="counts"></div>
    <input id="search" placeholder="/ Search name, IAST, alias, Devanagari..." />
    <div class="row">
      <select id="trad"><option value="">All traditions</option></select>
      <select id="realm-sel"><option value="">All realms</option></select>
    </div>
    <div class="row">
      <select id="yuga-sel"><option value="">All yugas</option></select>
      <select id="race-sel"><option value="">All races</option></select>
    </div>
    <div class="row">
      <select id="verified-sel">
        <option value="">All statuses</option>
        <option value="scripture_verified">Scripture verified</option>
        <option value="race_fallback">Race fallback</option>
      </select>
      <select id="layout-sel">
        <option value="tradition">Tradition Clusters</option>
        <option value="yuga">Yuga Timeline</option>
      </select>
    </div>
    <div class="row">
      <select id="focus-sel">
        <option value="0">Graph: All Nodes</option>
        <option value="1">Focus: 1 Hop</option>
        <option value="2">Focus: 2 Hops</option>
      </select>
      <button class="sec" id="reset-btn">Reset (Esc)</button>
    </div>
    <div class="row">
      <button class="sec" id="export-svg-btn">Export SVG</button>
      <button class="sec" id="export-png-btn">Export PNG</button>
    </div>
    <div class="card">
      <div style="color:var(--gold-hi);font-weight:600;margin-bottom:5px">Find Connection (Shortest Path)</div>
      <div class="row">
        <input id="from-inp" placeholder="From (Abhimanyu)" list="node-list" />
        <input id="to-inp" placeholder="To (Krishna)" list="node-list" />
      </div>
      <button id="find-btn" style="margin-top:6px">Highlight Path</button>
      <div id="path-out" style="margin-top:6px"></div>
      <datalist id="node-list"></datalist>
    </div>
    <div class="card" id="inspector">Click any character node or directory card to view live SVG sprite, appearance, weapons, boons, curses, festivals, source &amp; relationships.</div>
  </aside>

  <main class="main-pane active" id="tree-pane">
    <svg id="svg" xmlns="http://www.w3.org/2000/svg"></svg>
    <div class="hint">Drag to pan · Scroll to zoom · Hover edge for explanation · / search · Esc reset</div>
  </main>

  <main class="main-pane" id="dir-pane">
    <div class="sub" id="dir-count"></div>
    <div class="grid" id="dir-grid"></div>
    <div class="pager">
      <button class="sec" id="prev-page">← Prev</button>
      <span id="page-info"></span>
      <button class="sec" id="next-page">Next →</button>
    </div>
  </main>

  <main class="main-pane" id="script-pane">
    <div class="card">
      <div style="font-size:15px;color:var(--gold-hi);font-family:Georgia,serif;margin-bottom:6px">Script → Cast, Sprites &amp; Reel Prompts</div>
      <div class="sub" style="margin-bottom:8px">Paste any English or Hindi mythology script to detect cast, render their SVG sprites, find tree links, infer the biome/realm hint, and copy image prompts.</div>
      <input id="sc-title" placeholder="Story title (e.g. Hanuman & Ravana in Lanka)" style="margin-bottom:6px" />
      <textarea id="sc-text" rows="5" placeholder="Paste story text here...">Hanuman leapt across the ocean to Lanka, met Sita, and faced Ravana's warriors to serve Rama.</textarea>
      <div class="row" style="margin-top:8px">
        <select id="sc-style" style="max-width:190px">
          <option value="scroll">Style: Scroll Cinema</option>
          <option value="miniature">Style: Pahari Miniature</option>
          <option value="cinematic">Style: Cinematic</option>
          <option value="3d">Style: Stylized 3D</option>
        </select>
        <button id="sc-run-btn" style="max-width:200px">Analyze Script</button>
      </div>
    </div>
    <div id="sc-out" style="margin-top:12px"></div>
  </main>
</div>
<script>
{svg_js}
const DATA = {payload};
const COLORS = {{
  Mahabharata:"#4a82c9", Ramayana:"#e09a38", Vishnu:"#5696e8", Shiva:"#93b0d4",
  Devi:"#d9506a", Puranas:"#d4a64a", Upanishads:"#b994d6", Vedas:"#e8b44c",
  Asura:"#b55d52", Naga:"#4ba67f", Celestial:"#e5c578", Beast:"#9ec46a", Core:"#e0ae3e"
}};
const STYLE_PREFIX = {{
  miniature:"Ornate Indian Pahari/Rajasthani miniature painting, warm antique parchment grain, gold leaf trim, respectful traditional iconography",
  cinematic:"Dramatic cinematic lighting, volumetric sunbeams, atmospheric chiaroscuro, painterly epic realism, respectful depiction",
  scroll:"Shadow-puppet illuminated scroll cinema, backlit silhouettes, carved prabhamandala halo, floating serif aesthetic",
  "3d":"Stylized 3D animated character turnaround, clean studio rim lighting, faithful traditional jewelry and attire"
}};
const YUGA_ORDER = ["Timeless","Satya Yuga","Treta Yuga","Dvapara Yuga","Kali Yuga","Multiple Yugas"];
const SYM = new Set(["spouse_of","sibling_of","ally_of","rival_of","friend_of"]);
const INV = {{parent_of:"child_of",guru_of:"disciple_of",avatar_of:"has_avatar",mount_of:"rides",created_by:"created"}};
const INV_LBL = {{parent_of:"Child of",guru_of:"Disciple of",avatar_of:"Has avatar / form",mount_of:"Rides (Vahana)",created_by:"Created"}};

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
  adj.get(e.from)?.push({{from:e.from, to:e.to, rel:e.relation, label:lbl, desc:e.description||"", yuga:e.yuga||"", source:e.source}});
  const rr = SYM.has(e.relation) ? e.relation : (INV[e.relation] || e.relation);
  const rlbl = SYM.has(e.relation) ? lbl : (INV_LBL[e.relation] || rr.replace(/_/g," "));
  adj.get(e.to)?.push({{from:e.to, to:e.from, rel:rr, label:rlbl, desc:e.description||"", yuga:e.yuga||"", source:e.source}});
}});

// Layouts
const tradPos = new Map(), yugaPos = new Map();
const groups = {{}};
linkedNodes.forEach(n => (groups[n.tradition] ||= []).push(n));
const gNames = Object.keys(groups).sort();
gNames.forEach((g, gi) => {{
  const baseA = (gi / gNames.length) * Math.PI * 2;
  const cx = Math.cos(baseA) * 860, cy = Math.sin(baseA) * 700;
  groups[g].forEach((n, i) => {{
    const r = 70 + Math.sqrt(i) * 48, a = i * 2.39996;
    tradPos.set(n.id, {{x: cx + Math.cos(a) * r, y: cy + Math.sin(a) * r}});
  }});
}});
const yGroups = {{}};
linkedNodes.forEach(n => (yGroups[n.yuga || "Multiple Yugas"] ||= []).push(n));
YUGA_ORDER.forEach((yg, ci) => {{
  const arr = yGroups[yg] || [];
  const xBase = (ci - 2.5) * 420;
  arr.forEach((n, i) => {{
    yugaPos.set(n.id, {{x: xBase + ((i % 3) - 1) * 110, y: -700 + Math.floor(i / 3) * 56}});
  }});
}});
function getPos(id) {{ return (document.getElementById("layout-sel").value === "yuga" ? yugaPos : tradPos).get(id) || {{x:0,y:0}}; }}

// Init UI
document.getElementById("counts").textContent = `${{DATA.chars.length}} total characters · ${{linkedNodes.length}} in graph · ${{DATA.edges.length}} edges`;
document.getElementById("dir-tab-btn").textContent = `Directory (${{DATA.chars.length}})`;
const fill = (id, vals) => {{ const s = document.getElementById(id); vals.forEach(v => {{ const o = document.createElement("option"); o.value = v; o.textContent = v; s.appendChild(o); }}); }};
fill("trad", [...new Set(DATA.chars.map(c => c.tradition).filter(Boolean))].sort());
fill("yuga-sel", [...new Set(DATA.chars.map(c => c.yuga).filter(Boolean))].sort());
fill("race-sel", [...new Set(DATA.chars.map(c => c.race).filter(Boolean))].sort());
fill("realm-sel", [...new Set(DATA.chars.map(c => c.realm).filter(Boolean))].sort());
const dl = document.getElementById("node-list");
linkedNodes.forEach(n => {{ const o = document.createElement("option"); o.value = n.id; dl.appendChild(o); }});

function makePrompt(c, style = "scroll") {{
  const vis = (c.app_src === "race_fallback" || !c.attire) && c.fallback ? c.fallback : [c.features, c.attire].filter(Boolean).join("; ");
  const parts = [STYLE_PREFIX[style] || STYLE_PREFIX.scroll, `${{c.id}}${{c.race !== "Manava" ? "; " + c.race : ""}}${{vis ? "; " + vis : ""}}`, "vertical 9:16 portrait composition, no text, no watermarks"];
  return parts.filter(Boolean).join(". ") + ".";
}}
function copyText(txt, btn) {{
  navigator.clipboard?.writeText(txt).then(() => {{
    if (btn) {{ const old = btn.textContent; btn.textContent = "Copied!"; setTimeout(() => btn.textContent = old, 1200); }}
  }});
}}
function downloadSvgChar(id) {{
  const c = charMap.get(id); if (!c) return;
  const blob = new Blob([renderCharacterSvg(c, {{width: 360, height: 480}})], {{type:"image/svg+xml;charset=utf-8"}});
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = `${{id.toLowerCase().replace(/\\s+/g,"-")}}.svg`; a.click();
}}

function matchFilter(n) {{
  const q = document.getElementById("search").value.trim().toLowerCase();
  const tf = document.getElementById("trad").value;
  const yf = document.getElementById("yuga-sel").value;
  const rf = document.getElementById("race-sel").value;
  const lf = document.getElementById("realm-sel").value;
  const vf = document.getElementById("verified-sel").value;
  if (tf && n.tradition !== tf) return false;
  if (yf && n.yuga !== yf) return false;
  if (rf && n.race !== rf) return false;
  if (lf && n.realm !== lf) return false;
  if (vf && n.app_src !== vf && n.verified !== vf) return false;
  if (!q) return true;
  return (n.id + " " + n.name_hi + " " + n.name_iast + " " + n.race + " " + n.yuga + " " + n.realm + " " + (n.aliases||[]).join(" ") + " " + (n.bio||"")).toLowerCase().includes(q);
}}

// Tree rendering
let view = {{x:-1250, y:-960, w:2500, h:1920}}, selected = null, pathNodes = new Set(), pathEdges = new Set();
const svg = document.getElementById("svg"), ns = "http://www.w3.org/2000/svg";
function el(tag, attrs, parent) {{ const node = document.createElementNS(ns, tag); for (const [k,v] of Object.entries(attrs)) node.setAttribute(k, v); if (parent) parent.appendChild(node); return node; }}
function applyView() {{ svg.setAttribute("viewBox", `${{view.x}} ${{view.y}} ${{view.w}} ${{view.h}}`); }}
function egoSet(root, maxHops) {{
  const s = new Set([root]); let fr = [root];
  for (let h = 0; h < maxHops; h++) {{ const nx = []; for (const u of fr) for (const r of (adj.get(u)||[])) if (!s.has(r.to)) {{ s.add(r.to); nx.push(r.to); }} fr = nx; }}
  return s;
}}
function renderTree() {{
  svg.innerHTML = "";
  const defs = el("defs", {{}}, svg);
  [["arrow-gold","#e0ae3e"],["arrow-hi","#ffe894"]].forEach(([id,col]) => {{
    const m = el("marker", {{id, viewBox:"0 0 10 10", refX:"18", refY:"5", markerWidth:"6", markerHeight:"6", orient:"auto-start-reverse"}}, defs);
    el("path", {{d:"M 0 0 L 10 5 L 0 10 z", fill:col}}, m);
  }});
  const focusHops = Number(document.getElementById("focus-sel").value);
  const ego = (focusHops > 0 && selected && adj.has(selected)) ? egoSet(selected, focusHops) : null;
  if (document.getElementById("layout-sel").value === "yuga") {{
    const hL = el("g", {{}}, svg);
    YUGA_ORDER.forEach((yg, ci) => {{
      const t = el("text", {{x:(ci-2.5)*420, y:-760, "text-anchor":"middle", fill:"#e0ae3e", "font-size":22, "font-family":"Georgia, serif"}}, hL);
      t.textContent = yg;
    }});
  }}
  const vis = new Set(linkedNodes.filter(n => (!ego || ego.has(n.id) || pathNodes.has(n.id)) && matchFilter(n)).map(n => n.id));
  const eL = el("g", {{}}, svg);
  DATA.edges.forEach(e => {{
    if (!vis.has(e.from) || !vis.has(e.to)) return;
    const p1 = getPos(e.from), p2 = getPos(e.to);
    const isP = pathEdges.has(`${{e.from}}|${{e.to}}`) || pathEdges.has(`${{e.to}}|${{e.from}}`);
    const isSel = selected && (e.from === selected || e.to === selected);
    const ln = el("line", {{
      x1:p1.x, y1:p1.y, x2:p2.x, y2:p2.y,
      stroke: isP ? "#ffe894" : (isSel ? "#e0ae3e" : (document.body.classList.contains("light") ? "#bba47e" : "#44342c")),
      "stroke-width": isP ? 4.5 : (isSel ? 2.5 : 1),
      opacity: pathNodes.size && !isP ? 0.14 : (isSel || isP ? 1 : 0.45),
      ...(isP ? {{"marker-end":"url(#arrow-hi)"}} : (isSel ? {{"marker-end":"url(#arrow-gold)"}} : {{}}))
    }}, eL);
    const tt = el("title", {{}}, ln);
    tt.textContent = `${{e.from}} → [${{e.relation_label || e.relation}}] → ${{e.to}}${{e.yuga ? " ("+e.yuga+")" : ""}}${{e.description ? "\\n"+e.description : ""}}`;
  }});
  const nL = el("g", {{}}, svg);
  linkedNodes.forEach(n => {{
    if (!vis.has(n.id)) return;
    const p = getPos(n.id), isP = pathNodes.has(n.id), isSel = selected === n.id;
    const r = Math.min(24, 9 + Math.sqrt((adj.get(n.id)||[]).length) * 2.5);
    const g = el("g", {{style:"cursor:pointer", opacity: pathNodes.size && !isP ? 0.22 : 1}}, nL);
    g.onclick = () => inspect(n.id);
    el("circle", {{cx:p.x, cy:p.y, r: isSel || isP ? r+4 : r, fill: COLORS[n.tradition] || "#e0ae3e", stroke: isSel || isP ? "#ffe894" : "#120d0c", "stroke-width": isSel || isP ? 4 : 2}}, g);
    const lbl = el("text", {{x:p.x, y:p.y+r+14, "text-anchor":"middle", fill: document.body.classList.contains("light") ? "#241914" : "#f7ecd4", "font-size": isSel || isP ? 15 : 11, "font-family":"Georgia, serif"}}, g);
    lbl.textContent = n.id;
  }});
  applyView();
}}

// Directory rendering (ALL 1,931!)
let dirPage = 0; const PAGE_SZ = 48;
function renderDir() {{
  const filtered = DATA.chars.filter(matchFilter);
  const pages = Math.max(1, Math.ceil(filtered.length / PAGE_SZ));
  dirPage = Math.min(dirPage, pages - 1);
  const slice = filtered.slice(dirPage * PAGE_SZ, (dirPage + 1) * PAGE_SZ);
  document.getElementById("dir-count").textContent = `Showing ${{slice.length}} of ${{filtered.length}} matching characters (total catalog: ${{DATA.chars.length}})`;
  document.getElementById("page-info").textContent = `Page ${{dirPage + 1}} / ${{pages}}`;
  const grid = document.getElementById("dir-grid");
  grid.innerHTML = slice.map(c => `
    <div class="char-card" onclick="inspect('${{c.id.replace(/'/g,"\\\\'")}}', false)">
      <div class="sprite-box">${{renderCharacterSvg(c, {{width: 180, height: 220}})}}</div>
      <div style="font-weight:700;color:var(--gold-hi);font-family:Georgia,serif">${{c.id}} ${{c.name_hi ? `<span style="font-size:12px;color:var(--muted)">(${{c.name_hi}})</span>` : ""}}</div>
      <div style="margin-top:4px"><span class="badge">${{c.yuga}}</span><span class="badge">${{c.race}}</span></div>
      <div style="font-size:10.5px;color:var(--muted)">${{c.realm}} · ${{c.app_src}}</div>
    </div>`).join("");
}}

// Inspector
function inspect(id, recenter = true) {{
  selected = id;
  const n = charMap.get(id); if (!n) return;
  history.replaceState(null, "", "#" + encodeURIComponent(id));
  document.getElementById("sidebar").classList.add("open");
  const rels = adj.get(id) || [];
  const box = document.getElementById("inspector");
  const visDesc = (n.app_src === "race_fallback" || !n.attire) && n.fallback ? n.fallback : n.attire;
  const meta = [n.name_iast, n.pron ? `/${{n.pron}}/` : "", (n.aliases||[]).length ? `aka ${{n.aliases.join(", ")}}` : ""].filter(Boolean).join(" · ");
  const listHtml = (lbl, arr) => arr && arr.length ? `<div style="margin-top:4px"><b>${{lbl}}:</b> ${{arr.join(", ")}}</div>` : "";
  const deeds = (n.deeds||[]).map(d => `<li>${{d}}</li>`).join("");
  const relHtml = rels.map(r => `<div class="rel-item" onclick="inspect('${{r.to.replace(/'/g,"\\\\'")}}')"><b>${{r.label}}</b> → ${{r.to}} <span style="color:var(--muted);font-size:10px">(${{r.yuga}})</span>${{r.desc ? `<div style="color:var(--muted);font-size:10.5px;margin-top:2px">${{r.desc}}</div>` : ""}}</div>`).join("");
  const promptText = makePrompt(n, "scroll");
  box.innerHTML = `
    <div style="font-size:17px;color:var(--gold-hi);font-family:Georgia,serif">${{n.id}} ${{n.name_hi ? `<span style="font-size:14px;color:var(--muted)">(${{n.name_hi}})</span>` : ""}}</div>
    ${{meta ? `<div style="color:var(--muted);font-size:11px;margin:2px 0 6px">${{meta}}</div>` : ""}}
    <div class="sprite-lg">${{renderCharacterSvg(n, {{width: 240, height: 320}})}}</div>
    <div class="row" style="margin-bottom:6px">
      <button class="sec" id="copy-pr-btn">Copy Prompt</button>
      <button class="sec" id="dl-svg-btn">Download SVG</button>
    </div>
    <div style="margin:4px 0"><span class="badge">${{n.tradition}}</span><span class="badge">${{n.yuga}}</span><span class="badge">${{n.race}}</span><span class="badge">${{n.realm}}</span><span class="badge">${{n.app_src}}</span></div>
    ${{n.bio ? `<p style="margin:5px 0">${{n.bio}}</p>` : ""}}
    ${{n.symbolism ? `<div style="color:var(--muted)"><b>Symbolism:</b> ${{n.symbolism}}</div>` : ""}}
    ${{visDesc ? `<div style="color:var(--muted);margin-top:4px"><b>Appearance (${{n.app_src}}):</b> ${{visDesc}}</div>` : ""}}
    ${{n.mount ? `<div style="color:var(--muted)"><b>Mount:</b> ${{n.mount}}</div>` : ""}}
    ${{listHtml("Weapons", n.weapons)}}
    ${{listHtml("Boons", n.boons)}}
    ${{listHtml("Curses", n.curses)}}
    ${{listHtml("Festivals", n.festivals)}}
    ${{n.source ? `<div style="color:var(--muted);margin-top:4px"><b>Source:</b> ${{n.ref_url ? `<a href="${{n.ref_url}}" target="_blank" rel="noopener" style="color:var(--gold-hi)">${{n.source}}</a>` : n.source}}</div>` : ""}}
    ${{deeds ? `<div style="margin-top:6px"><b>Deeds:</b><ul class="deed">${{deeds}}</ul></div>` : ""}}
    <div style="margin-top:8px"><b>Relationships (${{rels.length}}):</b>${{relHtml || '<div class="sub">No attested edges yet.</div>'}}</div>`;
  document.getElementById("copy-pr-btn").onclick = e => copyText(promptText, e.target);
  document.getElementById("dl-svg-btn").onclick = () => downloadSvgChar(id);
  if (recenter && adj.has(id)) {{ const p = getPos(id); view.x = p.x - view.w / 2; view.y = p.y - view.h / 2; }}
  renderTree();
}}

// Shortest Path
function runPath(a, b) {{
  const aId = linkedNodes.find(n => n.id.toLowerCase() === a.toLowerCase())?.id;
  const bId = linkedNodes.find(n => n.id.toLowerCase() === b.toLowerCase())?.id;
  const out = document.getElementById("path-out");
  pathNodes = new Set(); pathEdges = new Set();
  if (!aId || !bId) {{ out.textContent = "Enter two valid linked character names."; renderTree(); return; }}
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
  renderTree();
}}

// Script -> Cast analyzer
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
  if (!cast.length) {{ out.innerHTML = '<div class="card">No named catalog characters detected — try mentioning Rama, Hanuman, Sita, Krishna, Arjuna, Durga, or Devanagari names.</div>'; return; }}
  const cSet = new Set(cast.map(c => c.id));
  const links = DATA.edges.filter(e => cSet.has(e.from) && cSet.has(e.to));
  out.innerHTML = `<div class="card" style="margin-bottom:10px"><b>Biome hint:</b> <span class="badge">${{biome}}</span> · <b>Detected cast:</b> ${{cast.map(c => c.id).join(", ")}}
    ${{links.length ? `<div style="margin-top:6px"><b>Relationships inside cast:</b>${{links.map(e => `<div class="sub">• <b>${{e.from}}</b> [${{e.relation_label||e.relation}}] <b>${{e.to}}</b> — ${{e.description}}</div>`).join("")}}</div>` : ""}}</div>
    <div class="grid">${{cast.map((c, idx) => {{
      const p = makePrompt(c, style);
      return `<div class="char-card"><div class="sprite-box">${{renderCharacterSvg(c, {{width:180,height:220}})}}</div>
        <div style="font-weight:700;color:var(--gold-hi);font-family:Georgia,serif">${{c.id}}</div>
        <div style="margin:4px 0"><span class="badge">${{c.yuga}}</span><span class="badge">${{c.race}}</span></div>
        <div class="sub" style="margin-bottom:6px">${{p.slice(0,120)}}...</div>
        <button class="sec" data-pr="${{idx}}">Copy Prompt</button></div>`;
    }}).join("")}}</div>`;
  out.querySelectorAll("[data-pr]").forEach(btn => btn.onclick = () => copyText(makePrompt(cast[Number(btn.dataset.pr)], style), btn));
}}

// Tabs, theme, shortcuts, exports
document.querySelectorAll(".tab").forEach(btn => btn.onclick = () => {{
  document.querySelectorAll(".tab").forEach(b => b.classList.remove("active"));
  document.querySelectorAll(".main-pane").forEach(p => p.classList.remove("active"));
  btn.classList.add("active");
  document.getElementById(btn.dataset.tab).classList.add("active");
  if (btn.dataset.tab === "dir-pane") renderDir();
  if (btn.dataset.tab === "script-pane") analyzeScript();
}});
document.getElementById("theme-btn").onclick = e => {{
  document.body.classList.toggle("light");
  e.target.textContent = document.body.classList.contains("light") ? "☾ Dark" : "☀ Theme";
  renderTree();
}};
document.getElementById("mobile-toggle").onclick = () => document.getElementById("sidebar").classList.toggle("open");
document.getElementById("find-btn").onclick = () => runPath(document.getElementById("from-inp").value.trim(), document.getElementById("to-inp").value.trim());
document.getElementById("sc-run-btn").onclick = analyzeScript;
document.getElementById("prev-page").onclick = () => {{ if (dirPage > 0) {{ dirPage--; renderDir(); }} }};
document.getElementById("next-page").onclick = () => {{ dirPage++; renderDir(); }};
document.getElementById("reset-btn").onclick = () => {{
  selected = null; pathNodes = new Set(); pathEdges = new Set();
  view = {{x:-1250, y:-960, w:2500, h:1920}};
  document.getElementById("focus-sel").value = "0";
  document.getElementById("search").value = "";
  ["trad","yuga-sel","race-sel","realm-sel","verified-sel"].forEach(id => document.getElementById(id).value = "");
  document.getElementById("path-out").textContent = "";
  history.replaceState(null, "", window.location.pathname);
  renderTree(); renderDir();
}};
document.getElementById("export-svg-btn").onclick = () => {{
  const blob = new Blob([new XMLSerializer().serializeToString(svg)], {{type:"image/svg+xml;charset=utf-8"}});
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "mythopedia-tree.svg"; a.click();
}};
document.getElementById("export-png-btn").onclick = () => {{
  const xml = new XMLSerializer().serializeToString(svg);
  const img = new Image();
  img.onload = () => {{
    const c = document.createElement("canvas"); c.width = 1800; c.height = 1200;
    const ctx = c.getContext("2d");
    ctx.fillStyle = document.body.classList.contains("light") ? "#f4ebd8" : "#120d0c";
    ctx.fillRect(0, 0, c.width, c.height);
    ctx.drawImage(img, 0, 0, c.width, c.height);
    const a = document.createElement("a"); a.href = c.toDataURL("image/png"); a.download = "mythopedia-tree.png"; a.click();
  }};
  img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(xml);
}};

["search","trad","yuga-sel","race-sel","realm-sel","verified-sel","layout-sel","focus-sel"].forEach(id => {{
  const node = document.getElementById(id);
  node.oninput = () => {{ dirPage = 0; renderTree(); if (document.getElementById("dir-pane").classList.contains("active")) renderDir(); }};
  node.onchange = node.oninput;
}});
window.addEventListener("keydown", e => {{
  if (e.key === "/" && !["INPUT","TEXTAREA"].includes(document.activeElement.tagName)) {{ e.preventDefault(); document.getElementById("search").focus(); }}
  if (e.key === "Escape") document.getElementById("reset-btn").click();
}});

// Pan & zoom
let dragging = false, sx = 0, sy = 0;
svg.onmousedown = e => {{ dragging = true; sx = e.clientX; sy = e.clientY; }};
window.onmouseup = () => dragging = false;
window.onmousemove = e => {{
  if (!dragging) return;
  const r = svg.getBoundingClientRect();
  view.x -= (e.clientX - sx) * (view.w / r.width); view.y -= (e.clientY - sy) * (view.h / r.height);
  sx = e.clientX; sy = e.clientY; applyView();
}};
svg.onwheel = e => {{
  e.preventDefault(); const z = e.deltaY > 0 ? 1.12 : 0.89;
  const cx = view.x + view.w/2, cy = view.y + view.h/2;
  view.w *= z; view.h *= z; view.x = cx - view.w/2; view.y = cy - view.h/2; applyView();
}};

// Restore URL hash
const hash = decodeURIComponent((location.hash || "").slice(1));
if (hash.startsWith("path=")) {{
  const [pa, pb] = hash.slice(5).split(",");
  if (pa && pb) {{ document.getElementById("from-inp").value = pa; document.getElementById("to-inp").value = pb; runPath(pa, pb); }}
  else renderTree();
}} else if (hash && charMap.has(hash)) {{
  inspect(hash);
}} else {{
  renderTree();
}}
</script>
</body>
</html>
"""
    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding="utf-8")
    return target
