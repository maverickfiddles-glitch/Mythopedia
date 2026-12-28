"""Zero-backend single-file interactive HTML Relationship Tree explorer (`mythology_library.html_tree`)."""

from __future__ import annotations

import json
from pathlib import Path

from mythology_library.catalog import _data_path


def build_tree_html(out_path: str | Path = "tree.html") -> Path:
    """Write a self-contained interactive `tree.html` with pan/zoom, search, inspector & BFS path finder."""
    raw = json.loads(_data_path().read_text(encoding="utf-8"))
    chars_by_name = {c["name"].lower(): c for c in raw.get("characters", [])}
    rels = raw.get("relations", [])
    node_names = sorted({r["from"] for r in rels} | {r["to"] for r in rels})

    slim_nodes = []
    for nm in node_names:
        c = chars_by_name.get(nm.lower(), {})
        app = c.get("appearance") or {}
        slim_nodes.append({
            "id": nm,
            "name_hi": c.get("name_hi", ""),
            "tradition": c.get("tradition", "Core"),
            "yuga": c.get("yuga", "Multiple Yugas"),
            "race": c.get("race", "Manava"),
            "realm": c.get("realm", "Martyaloka"),
            "archetype": c.get("archetype", ""),
            "species": c.get("species", "human"),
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
        })

    payload = json.dumps({"nodes": slim_nodes, "edges": rels}, ensure_ascii=False)
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Hindu Mythology Character Relationship Tree</title>
<style>
  :root {{
    --bg: #120d0c; --panel: #1c1513; --ink: #f7ecd4; --muted: #b8a58b;
    --gold: #e0ae3e; --gold-hi: #ffe894; --accent: #a62632; --line: #3b2d26;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: Georgia, serif; background: var(--bg); color: var(--ink); display: flex; height: 100vh; overflow: hidden; }}
  #sidebar {{ width: 350px; background: var(--panel); border-right: 1px solid var(--line); padding: 16px; display: flex; flex-direction: column; gap: 12px; overflow-y: auto; }}
  h1 {{ font-size: 18px; margin: 0; color: var(--gold-hi); letter-spacing: 0.02em; }}
  .sub {{ font-size: 12px; color: var(--muted); font-family: system-ui, sans-serif; }}
  input, select, button {{ width: 100%; padding: 8px 10px; border-radius: 6px; border: 1px solid var(--line); background: #140f0e; color: var(--ink); font-family: system-ui, sans-serif; font-size: 13px; }}
  button {{ background: var(--accent); border-color: var(--gold); cursor: pointer; font-weight: 600; color: var(--gold-hi); }}
  button:hover {{ filter: brightness(1.1); }}
  .row {{ display: flex; gap: 8px; }}
  .card {{ background: #140f0e; border: 1px solid var(--line); border-radius: 8px; padding: 12px; font-family: system-ui, sans-serif; font-size: 13px; line-height: 1.45; }}
  .badge {{ display: inline-block; font-size: 11px; padding: 2px 7px; border-radius: 99px; border: 1px solid var(--gold); color: var(--gold-hi); margin-right: 4px; margin-bottom: 4px; }}
  .deed {{ margin: 4px 0 0 16px; padding: 0; color: var(--ink); }}
  .rel-item {{ padding: 4px 6px; border-bottom: 1px solid #261c18; cursor: pointer; }}
  .rel-item:hover {{ background: #261c18; }}
  #canvas-wrap {{ flex: 1; position: relative; overflow: hidden; background: radial-gradient(circle at 50% 45%, #261b16 0%, #120d0c 72%); }}
  svg {{ width: 100%; height: 100%; cursor: grab; }}
  svg:active {{ cursor: grabbing; }}
  .hint {{ position: absolute; bottom: 12px; right: 16px; font-family: system-ui, sans-serif; font-size: 11px; color: var(--muted); background: rgba(18,13,12,0.8); padding: 6px 10px; border-radius: 6px; border: 1px solid var(--line); }}
  #path-out {{ font-size: 12px; color: var(--gold-hi); line-height: 1.5; }}
</style>
</head>
<body>
<aside id="sidebar">
  <div>
    <h1>Hindu Mythology Tree</h1>
    <div class="sub" id="counts"></div>
  </div>
  <input id="search" placeholder="Search character, alias, or Devanagari..." />
  <select id="trad"><option value="">All traditions</option></select>
  <div class="row">
    <select id="yuga-sel"><option value="">All yugas</option></select>
    <select id="race-sel"><option value="">All races</option></select>
  </div>
  <div class="card">
    <div style="color:var(--gold-hi);font-weight:600;margin-bottom:6px">Find Connection (Shortest Path)</div>
    <div class="row">
      <input id="from-inp" placeholder="From (e.g. Abhimanyu)" list="node-list" />
      <input id="to-inp" placeholder="To (e.g. Krishna)" list="node-list" />
    </div>
    <button id="find-btn" style="margin-top:8px">Highlight Path</button>
    <div id="path-out" style="margin-top:8px"></div>
    <datalist id="node-list"></datalist>
  </div>
  <div class="card" id="inspector">Click any character node in the tree to view appearance, bio, deeds, source &amp; links.</div>
</aside>
<main id="canvas-wrap">
  <svg id="svg"></svg>
  <div class="hint">Drag to pan · Scroll to zoom · Click node to inspect</div>
</main>
<script>
const DATA = {payload};
const COLORS = {{
  Mahabharata: "#4a82c9", Ramayana: "#e09a38", Vishnu: "#5696e8", Shiva: "#93b0d4",
  Devi: "#d9506a", Puranas: "#d4a64a", Upanishads: "#b994d6", Vedas: "#e8b44c",
  Asura: "#b55d52", Naga: "#4ba67f", Celestial: "#e5c578", Beast: "#9ec46a", Core: "#e0ae3e"
}};
const SYM = new Set(["spouse_of","sibling_of","ally_of","rival_of","friend_of"]);
const INV = {{parent_of:"child_of",guru_of:"disciple_of",avatar_of:"has_avatar",mount_of:"rides",created_by:"created"}};
const INV_LBL = {{parent_of:"Child of",guru_of:"Disciple of",avatar_of:"Has avatar / form",mount_of:"Rides (Vahana)",created_by:"Created"}};
const nodeMap = new Map(DATA.nodes.map(n => [n.id, n]));
const adj = new Map();
DATA.nodes.forEach(n => adj.set(n.id, []));
DATA.edges.forEach(e => {{
  const lbl = e.relation_label || e.relation.replace(/_/g," ");
  adj.get(e.from)?.push({{from:e.from, to:e.to, rel:e.relation, label:lbl, desc:e.description||"", yuga:e.yuga||"", source:e.source}});
  const rr = SYM.has(e.relation) ? e.relation : (INV[e.relation] || e.relation);
  const rlbl = SYM.has(e.relation) ? lbl : (INV_LBL[e.relation] || rr.replace(/_/g," "));
  adj.get(e.to)?.push({{from:e.to, to:e.from, rel:rr, label:rlbl, desc:e.description||"", yuga:e.yuga||"", source:e.source}});
}});

// Deterministic radial cluster layout by tradition (instant load, zero jitter)
const groups = {{}};
DATA.nodes.forEach(n => (groups[n.tradition] ||= []).push(n));
const gNames = Object.keys(groups).sort();
const pos = new Map();
gNames.forEach((g, gi) => {{
  const baseA = (gi / gNames.length) * Math.PI * 2;
  const cx = Math.cos(baseA) * 760, cy = Math.sin(baseA) * 620;
  const arr = groups[g];
  arr.forEach((n, i) => {{
    const r = 65 + Math.sqrt(i) * 46;
    const a = i * 2.39996;
    pos.set(n.id, {{x: cx + Math.cos(a) * r, y: cy + Math.sin(a) * r}});
  }});
}});

document.getElementById("counts").textContent = `${{DATA.nodes.length}} linked characters · ${{DATA.edges.length}} attested edges`;
const tradSel = document.getElementById("trad");
gNames.forEach(g => {{ const o = document.createElement("option"); o.value = g; o.textContent = g; tradSel.appendChild(o); }});
const yugaSel = document.getElementById("yuga-sel");
[...new Set(DATA.nodes.map(n => n.yuga).filter(Boolean))].sort().forEach(y => {{ const o = document.createElement("option"); o.value = y; o.textContent = y; yugaSel.appendChild(o); }});
const raceSel = document.getElementById("race-sel");
[...new Set(DATA.nodes.map(n => n.race).filter(Boolean))].sort().forEach(r => {{ const o = document.createElement("option"); o.value = r; o.textContent = r; raceSel.appendChild(o); }});
const dl = document.getElementById("node-list");
DATA.nodes.forEach(n => {{ const o = document.createElement("option"); o.value = n.id; dl.appendChild(o); }});

let view = {{x: -1150, y: -900, w: 2300, h: 1800}};
let selected = null, pathNodes = new Set(), pathEdges = new Set();
const svg = document.getElementById("svg");
const ns = "http://www.w3.org/2000/svg";
function el(tag, attrs, parent) {{
  const node = document.createElementNS(ns, tag);
  for (const [k,v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (parent) parent.appendChild(node);
  return node;
}}
function applyView() {{ svg.setAttribute("viewBox", `${{view.x}} ${{view.y}} ${{view.w}} ${{view.h}}`); }}

function render() {{
  svg.innerHTML = "";
  const q = document.getElementById("search").value.trim().toLowerCase();
  const tf = tradSel.value, yf = yugaSel.value, rf = raceSel.value;
  const match = n => {{
    if (tf && n.tradition !== tf) return false;
    if (yf && n.yuga !== yf) return false;
    if (rf && n.race !== rf) return false;
    if (!q) return true;
    return (n.id + " " + n.name_hi + " " + (n.race||"") + " " + (n.yuga||"") + " " + (n.realm||"") + " " + (n.aliases||[]).join(" ")).toLowerCase().includes(q);
  }};
  const vis = new Set(DATA.nodes.filter(match).map(n => n.id));
  const eLayer = el("g", {{}}, svg);
  DATA.edges.forEach(e => {{
    if (!vis.has(e.from) || !vis.has(e.to)) return;
    const p1 = pos.get(e.from), p2 = pos.get(e.to);
    const ek = `${{e.from}}|${{e.to}}`;
    const isP = pathEdges.has(ek) || pathEdges.has(`${{e.to}}|${{e.from}}`);
    const isSel = selected && (e.from === selected || e.to === selected);
    el("line", {{
      x1: p1.x, y1: p1.y, x2: p2.x, y2: p2.y,
      stroke: isP ? "#ffe894" : (isSel ? "#e0ae3e" : "#44342c"),
      "stroke-width": isP ? 5 : (isSel ? 2.5 : 1),
      opacity: pathNodes.size && !isP ? 0.16 : (isSel || isP ? 1 : 0.45)
    }}, eLayer);
  }});
  const nLayer = el("g", {{}}, svg);
  DATA.nodes.forEach(n => {{
    if (!vis.has(n.id)) return;
    const p = pos.get(n.id);
    const isP = pathNodes.has(n.id);
    const isSel = selected === n.id;
    const deg = (adj.get(n.id) || []).length;
    const r = Math.min(24, 9 + Math.sqrt(deg) * 2.6);
    const g = el("g", {{style:"cursor:pointer", opacity: pathNodes.size && !isP ? 0.25 : 1}}, nLayer);
    g.onclick = () => inspect(n.id);
    el("circle", {{cx:p.x, cy:p.y, r: isSel || isP ? r+4 : r, fill: COLORS[n.tradition] || "#e0ae3e", stroke: isSel || isP ? "#ffe894" : "#120d0c", "stroke-width": isSel || isP ? 4 : 2}}, g);
    const lbl = el("text", {{x:p.x, y:p.y+r+14, "text-anchor":"middle", fill:"#f7ecd4", "font-size": isSel || isP ? 15 : 11, "font-family":"Georgia, serif"}}, g);
    lbl.textContent = n.id;
  }});
  applyView();
}}

function inspect(id) {{
  selected = id;
  const n = nodeMap.get(id); if (!n) return;
  const rels = adj.get(id) || [];
  const box = document.getElementById("inspector");
  const deeds = (n.deeds||[]).map(d => `<li>${{d}}</li>`).join("");
  const relHtml = rels.map(r => `<div class="rel-item" onclick="inspect('${{r.to.replace(/'/g,"\\\\'")}}')"><b>${{r.label}}</b> → ${{r.to}}${{r.yuga ? ` <span style="color:var(--muted);font-size:11px">(${{r.yuga}})</span>` : ""}}${{r.desc ? `<div style="color:var(--muted);font-size:11px;margin-top:2px">${{r.desc}}</div>` : ""}}</div>`).join("");
  const visDesc = (n.app_src === "race_fallback" || !n.attire) && n.fallback ? n.fallback : n.attire;
  box.innerHTML = `
    <div style="font-size:17px;color:var(--gold-hi);font-family:Georgia,serif">${{n.id}} ${{n.name_hi ? `<span style="font-size:14px;color:var(--muted)">(${{n.name_hi}})</span>` : ""}}</div>
    <div style="margin:6px 0"><span class="badge">${{n.tradition}}</span><span class="badge">${{n.yuga}}</span><span class="badge">${{n.race}}</span><span class="badge">${{n.realm}}</span>${{n.verified==="scripture_verified"?'<span class="badge">verified</span>':`<span class="badge">${{n.app_src}}</span>`}}</div>
    ${{n.bio ? `<p style="margin:6px 0">${{n.bio}}</p>` : ""}}
    ${{visDesc ? `<div style="color:var(--muted);margin-top:4px"><b>Appearance (${{n.app_src}}):</b> ${{visDesc}}</div>` : ""}}
    ${{n.mount ? `<div style="color:var(--muted)"><b>Mount:</b> ${{n.mount}}</div>` : ""}}
    ${{n.source ? `<div style="color:var(--muted)"><b>Source:</b> ${{n.source}}</div>` : ""}}
    ${{deeds ? `<div style="margin-top:6px"><b>Deeds:</b><ul class="deed">${{deeds}}</ul></div>` : ""}}
    <div style="margin-top:8px"><b>Relationships (${{rels.length}}):</b>${{relHtml}}</div>`;
  const p = pos.get(id);
  view.x = p.x - view.w / 2; view.y = p.y - view.h / 2;
  render();
}}

document.getElementById("find-btn").onclick = () => {{
  const a = document.getElementById("from-inp").value.trim();
  const b = document.getElementById("to-inp").value.trim();
  const aId = DATA.nodes.find(n => n.id.toLowerCase() === a.toLowerCase())?.id;
  const bId = DATA.nodes.find(n => n.id.toLowerCase() === b.toLowerCase())?.id;
  const out = document.getElementById("path-out");
  pathNodes = new Set(); pathEdges = new Set();
  if (!aId || !bId) {{ out.textContent = "Enter two valid linked character names."; render(); return; }}
  const q = [[aId, []]], seen = new Set([aId]);
  let found = null;
  while (q.length) {{
    const [cur, path] = q.shift();
    if (cur === bId) {{ found = path; break; }}
    for (const r of (adj.get(cur) || [])) {{
      if (!seen.has(r.to)) {{ seen.add(r.to); q.push([r.to, path.concat([r])]); }}
    }}
  }}
  if (!found) {{ out.textContent = "No path found between these characters."; render(); return; }}
  pathNodes.add(aId);
  found.forEach(s => {{ pathNodes.add(s.to); pathEdges.add(`${{s.from}}|${{s.to}}`); }});
  out.innerHTML = `<div><b>${{found.length}} hop(s):</b> ${{[aId].concat(found.map(s => `[${{s.label}}] ${{s.to}}`)).join(" → ")}}</div>` +
    found.filter(s => s.desc).map(s => `<div style="color:var(--muted);font-size:11px;margin-top:3px">• ${{s.desc}}</div>`).join("");
  render();
}};

document.getElementById("search").oninput = render;
tradSel.onchange = render;
yugaSel.onchange = render;
raceSel.onchange = render;

// Pan & zoom controls
let dragging = false, sx = 0, sy = 0;
svg.onmousedown = e => {{ dragging = true; sx = e.clientX; sy = e.clientY; }};
window.onmouseup = () => dragging = false;
window.onmousemove = e => {{
  if (!dragging) return;
  const rect = svg.getBoundingClientRect();
  view.x -= (e.clientX - sx) * (view.w / rect.width);
  view.y -= (e.clientY - sy) * (view.h / rect.height);
  sx = e.clientX; sy = e.clientY;
  applyView();
}};
svg.onwheel = e => {{
  e.preventDefault();
  const z = e.deltaY > 0 ? 1.12 : 0.89;
  const cx = view.x + view.w / 2, cy = view.y + view.h / 2;
  view.w *= z; view.h *= z;
  view.x = cx - view.w / 2; view.y = cy - view.h / 2;
  applyView();
}};
render();
</script>
</body>
</html>
"""
    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding="utf-8")
    return target
