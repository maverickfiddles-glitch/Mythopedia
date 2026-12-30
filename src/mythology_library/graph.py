"""Relationship Graph & Lineage Tree API (`mythology_library.graph`).

Exposes parent/child, spouse, sibling, guru-disciple, avatar, mount, ally,
rival, and friendship trees linking characters across epics & Puranas — plus
shortest-path discovery (`find_connection`) and Mermaid diagram export!
"""

from __future__ import annotations

import json
from collections import deque
from functools import lru_cache
from typing import Any

from mythology_library.catalog import _data_path

SYMMETRIC_RELATIONS = {"spouse_of", "sibling_of", "ally_of", "rival_of", "friend_of"}
INVERSE_LABELS = {
    "parent_of": "child_of",
    "guru_of": "disciple_of",
    "avatar_of": "has_avatar",
    "mount_of": "rides",
    "created_by": "created",
}
INVERSE_DISPLAY = {
    "parent_of": "Child of",
    "guru_of": "Disciple of",
    "avatar_of": "Has avatar / form",
    "mount_of": "Rides (Vahana)",
    "created_by": "Created",
}


@lru_cache(maxsize=1)
def _load_edges() -> tuple[dict[str, str], ...]:
    raw = json.loads(_data_path().read_text(encoding="utf-8"))
    out: list[dict[str, str]] = []
    for e in raw.get("relations", []):
        out.append({
            "from": str(e["from"]),
            "relation": str(e["relation"]),
            "relation_label": str(e.get("relation_label", e["relation"].replace("_", " ").title())),
            "to": str(e["to"]),
            "description": str(e.get("description", "")),
            "yuga": str(e.get("yuga", "")),
            "source": str(e.get("source", "")),
        })
    return tuple(out)


@lru_cache(maxsize=1)
def _adjacency() -> dict[str, list[dict[str, str]]]:
    adj: dict[str, list[dict[str, str]]] = {}
    for e in _load_edges():
        a, rel, b, src = e["from"], e["relation"], e["to"], e["source"]
        lbl, desc, yuga = e["relation_label"], e["description"], e["yuga"]
        adj.setdefault(a.lower(), []).append({
            "from": a, "relation": rel, "relation_label": lbl, "to": b,
            "description": desc, "yuga": yuga, "source": src, "direction": "outgoing",
        })
        rev_rel = rel if rel in SYMMETRIC_RELATIONS else INVERSE_LABELS.get(rel, f"inverse_{rel}")
        rev_lbl = lbl if rel in SYMMETRIC_RELATIONS else INVERSE_DISPLAY.get(rel, rev_rel.replace("_", " ").title())
        adj.setdefault(b.lower(), []).append({
            "from": b, "relation": rev_rel, "relation_label": rev_lbl, "to": a,
            "description": desc, "yuga": yuga, "source": src, "direction": "incoming",
        })
    return adj


def get_relations(
    name: str,
    *,
    relation: str | None = None,
    direction: str = "both",
) -> list[dict[str, str]]:
    """Return direct verified links for `name` (optionally filtered by relation or direction)."""
    if not name:
        return []
    edges = _adjacency().get(name.strip().lower(), [])
    rel_l = relation.lower() if relation else None
    out: list[dict[str, str]] = []
    for e in edges:
        if direction in ("outgoing", "incoming") and e["direction"] != direction:
            continue
        if rel_l and e["relation"].lower() != rel_l:
            continue
        out.append(dict(e))
    return out


def get_family_tree(
    root: str,
    *,
    depth: int = 2,
    relations: set[str] | list[str] | None = None,
) -> dict[str, Any]:
    """Build a BFS character relationship tree centered on `root` up to `depth` hops."""
    root_key = (root or "").strip().lower()
    adj = _adjacency()
    if root_key not in adj:
        return {"root": root, "depth": depth, "nodes": [root], "edges": [], "by_depth": {0: [root]}}

    rel_filter = {r.lower() for r in relations} if relations else None
    # Canonical display name from adjacency
    display_root = adj[root_key][0]["from"]
    visited: dict[str, int] = {root_key: 0}
    by_depth: dict[int, list[str]] = {0: [display_root]}
    nodes: list[str] = [display_root]
    edges: list[dict[str, str]] = []
    seen_edges: set[tuple[str, str, str]] = set()
    q: deque[tuple[str, int]] = deque([(root_key, 0)])

    while q:
        cur, d = q.popleft()
        if d >= max(0, depth):
            continue
        for e in adj.get(cur, []):
            if rel_filter and e["relation"].lower() not in rel_filter:
                continue
            nxt_key = e["to"].lower()
            canon_pair = (min(e["from"].lower(), nxt_key), max(e["from"].lower(), nxt_key), e["relation"])
            inv_pair = (min(e["from"].lower(), nxt_key), max(e["from"].lower(), nxt_key), INVERSE_LABELS.get(e["relation"], e["relation"]))
            if e["direction"] == "outgoing":
                ek = (e["from"].lower(), e["relation"], nxt_key)
                if ek not in seen_edges:
                    seen_edges.add(ek)
                    edges.append({
                        "from": e["from"], "relation": e["relation"], "relation_label": e["relation_label"],
                        "to": e["to"], "description": e["description"], "yuga": e["yuga"], "source": e["source"],
                    })
            elif canon_pair not in seen_edges and inv_pair not in seen_edges:
                ek = (nxt_key, e["relation"], e["from"].lower())
                if ek not in seen_edges:
                    seen_edges.add(ek)
                    edges.append({
                        "from": e["from"], "relation": e["relation"], "relation_label": e["relation_label"],
                        "to": e["to"], "description": e["description"], "yuga": e["yuga"], "source": e["source"],
                    })
            if nxt_key not in visited:
                visited[nxt_key] = d + 1
                nodes.append(e["to"])
                by_depth.setdefault(d + 1, []).append(e["to"])
                q.append((nxt_key, d + 1))

    return {
        "root": display_root,
        "depth": depth,
        "nodes": nodes,
        "edges": edges,
        "by_depth": by_depth,
    }


def find_connection(source_name: str, target_name: str, *, max_depth: int = 8) -> dict[str, Any]:
    """Find the shortest relationship path between ANY two linked characters (BFS)."""
    s_key = (source_name or "").strip().lower()
    t_key = (target_name or "").strip().lower()
    adj = _adjacency()
    if s_key not in adj or t_key not in adj:
        return {"found": False, "from": source_name, "to": target_name, "hops": 0, "path": []}
    if s_key == t_key:
        name = adj[s_key][0]["from"]
        return {"found": True, "from": name, "to": name, "hops": 0, "path": []}

    q: deque[tuple[str, list[dict[str, str]]]] = deque([(s_key, [])])
    visited = {s_key}
    while q:
        cur, path = q.popleft()
        if len(path) >= max_depth:
            continue
        for e in adj.get(cur, []):
            nxt = e["to"].lower()
            if nxt in visited:
                continue
            step = {
                "from": e["from"], "relation": e["relation"], "relation_label": e["relation_label"],
                "to": e["to"], "description": e["description"], "yuga": e["yuga"], "source": e["source"],
            }
            new_path = path + [step]
            if nxt == t_key:
                from_name = adj[s_key][0]["from"]
                to_name = adj[t_key][0]["from"]
                narrative = " → ".join(
                    [from_name] + [f"[{s['relation_label']}] {s['to']}" for s in new_path]
                )
                return {
                    "found": True, "from": from_name, "to": to_name,
                    "hops": len(new_path), "path": new_path, "narrative": narrative,
                }
            visited.add(nxt)
            q.append((nxt, new_path))

    return {"found": False, "from": source_name, "to": target_name, "hops": 0, "path": []}


def _mermaid_escape(text: str) -> str:
    return (
        str(text or "")
        .replace("&", "&amp;")
        .replace('"', "&quot;")
        .replace("[", "&#91;")
        .replace("]", "&#93;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def export_tree_mermaid(root: str, *, depth: int = 2) -> str:
    """Export a character's neighborhood tree as a valid Mermaid `flowchart TD` diagram."""
    tree = get_family_tree(root, depth=depth)
    lines = ["flowchart TD"]
    for e in tree["edges"]:
        a_id = "".join(ch if ch.isalnum() else "_" for ch in e["from"])
        b_id = "".join(ch if ch.isalnum() else "_" for ch in e["to"])
        label = _mermaid_escape(e.get("relation_label") or e["relation"].replace("_", " "))
        from_lbl = _mermaid_escape(e["from"])
        to_lbl = _mermaid_escape(e["to"])
        lines.append(f'    {a_id}["{from_lbl}"] -->|"{label}"| {b_id}["{to_lbl}"]')
    return "\n".join(lines)


def tree_stats() -> dict[str, Any]:
    """Summary metrics for the character relationship graph."""
    edges = _load_edges()
    nodes: set[str] = set()
    by_rel: dict[str, int] = {}
    for e in edges:
        nodes.add(e["from"])
        nodes.add(e["to"])
        by_rel[e["relation"]] = by_rel.get(e["relation"], 0) + 1
    return {
        "linked_characters": len(nodes),
        "total_edges": len(edges),
        "relations": dict(sorted(by_rel.items())),
    }
