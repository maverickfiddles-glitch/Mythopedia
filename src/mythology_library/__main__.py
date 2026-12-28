"""CLI entry point for `mythology_library` (`python -m mythology_library` or `mythlib`)."""

from __future__ import annotations

import argparse
import json
import sys

from mythology_library.catalog import (
    export_catalog,
    get_character,
    list_characters,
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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="mythlib", description="Hindu Mythology Characters Library CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("stats", help="Show catalog statistics")

    p_get = sub.add_parser("get", help="Get full JSON profile for a character")
    p_get.add_argument("name")

    p_srch = sub.add_parser("search", help="Search characters by name, feature, deed, or scripture")
    p_srch.add_argument("query")
    p_srch.add_argument("--verified-only", action="store_true")
    p_srch.add_argument("--limit", type=int, default=15)

    p_lst = sub.add_parser("list", help="Filter characters by yuga, race, realm, tradition, or archetype")
    p_lst.add_argument("--tradition")
    p_lst.add_argument("--yuga")
    p_lst.add_argument("--race")
    p_lst.add_argument("--realm")
    p_lst.add_argument("--archetype")
    p_lst.add_argument("--verified-only", action="store_true")
    p_lst.add_argument("--limit", type=int, default=25)

    p_exp = sub.add_parser("export", help="Export catalog to json, jsonl, or csv")
    p_exp.add_argument("--format", dest="fmt", choices=("json", "jsonl", "csv"), default="json")
    p_exp.add_argument("--verified-only", action="store_true")
    p_exp.add_argument("-o", "--output", required=True)

    p_ren = sub.add_parser("render", help="Render a transparent RGBA PNG sprite")
    p_ren.add_argument("name")
    p_ren.add_argument("-o", "--output", required=True)
    p_ren.add_argument("--width", type=int, default=540)
    p_ren.add_argument("--height", type=int, default=720)

    p_rel = sub.add_parser("relations", help="List direct verified relationships for a character")
    p_rel.add_argument("name")

    p_tree = sub.add_parser("tree", help="Build relationship lineage tree around a character")
    p_tree.add_argument("name")
    p_tree.add_argument("--depth", type=int, default=2)
    p_tree.add_argument("--mermaid", action="store_true")

    p_path = sub.add_parser("path", help="Find shortest lineage path between two characters")
    p_path.add_argument("source")
    p_path.add_argument("target")

    p_pr = sub.add_parser("prompt", help="Generate a visual image/video prompt for a character")
    p_pr.add_argument("name")
    p_pr.add_argument("--style", default="miniature", choices=("miniature", "cinematic", "scroll", "3d"))
    p_pr.add_argument("--action", default="")

    p_bd = sub.add_parser("bundle", help="Build a one-call animated reel episode bundle")
    p_bd.add_argument("--title", required=True)
    p_bd.add_argument("--script", required=True)
    p_bd.add_argument("--style", default="scroll", choices=("miniature", "cinematic", "scroll", "3d"))

    p_html = sub.add_parser("build-tree-html", help="Export interactive single-file HTML relationship tree")
    p_html.add_argument("-o", "--output", default="tree.html")

    args = parser.parse_args(argv)
    if args.cmd == "stats":
        print(json.dumps(stats(), indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "get":
        rec = get_character(args.name)
        if rec is None:
            print(f"Character not found: {args.name}", file=sys.stderr)
            return 1
        print(json.dumps(rec.to_dict(), indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "search":
        hits = search_characters(args.query, verified_only=args.verified_only, limit=args.limit)
        print(json.dumps([r.to_dict() for r in hits], indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "list":
        hits = list_characters(
            tradition=args.tradition, yuga=args.yuga, race=args.race, realm=args.realm,
            archetype=args.archetype, verified_only=args.verified_only, limit=args.limit,
        )
        print(json.dumps([r.to_dict() for r in hits], indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "export":
        out = export_catalog(args.output, fmt=args.fmt, verified_only=args.verified_only)
        print(f"Exported to {out}")
        return 0
    if args.cmd == "render":
        out = render_character_png(args.name, args.output, width=args.width, height=args.height)
        print(f"Rendered sprite to {out}")
        return 0
    if args.cmd == "relations":
        print(json.dumps(get_relations(args.name), indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "tree":
        if args.mermaid:
            print(export_tree_mermaid(args.name, depth=args.depth))
        else:
            print(json.dumps(get_family_tree(args.name, depth=args.depth), indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "path":
        print(json.dumps(find_connection(args.source, args.target), indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "prompt":
        print(get_prompt(args.name, style=args.style, action=args.action))
        return 0
    if args.cmd == "bundle":
        print(json.dumps(get_episode_bundle(args.title, args.script, style=args.style), indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "build-tree-html":
        out = build_tree_html(args.output)
        print(f"Wrote interactive tree to {out}")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
