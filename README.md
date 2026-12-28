# `hindu-mythology-characters` (`mythology_library`)

Standalone Python package, CLI (`mythlib`), dataset, and **relationship tree** of **1,728 attested Indian mythological characters and creatures** from the Mahabharata, Ramayana, Vedas, Upanishads, Puranas, Devi traditions, Periya Puranam, and classical fables — designed for **animated reel generators, story tools, and educational apps**.

- **Zero mandatory runtime dependencies** for querying, searching, traversing relationship trees, finding shortest paths, exporting Mermaid diagrams, and exporting JSON/JSONL/CSV.
- **Visual Lineage Diagrams:** See **[TREE.md](TREE.md)** for rendered Mermaid family/lineage trees across Trimurti & Avatars, Shiva Family, Solar Dynasty/Ramayana, Lunar Dynasty/Mahabharata, Yadava/Krishna, Daitya/Prahlada → Mahabali, and Nagas/Birds.

> **Honest Status:**
> - `1,728` unique attested characters & creatures across `12` traditions and `13` structural archetypes.
> - `72` marked `"scripture_verified"` (hand-audited iconography, attire, mounts & sources) and `59` with curated attested `bio` + `deeds`.
> - `1,656` marked `"tradition_default"` (`deeds: []` rather than invented text).
> - `264` attested relationship edges linking `214` key characters in the relationship tree.

## Install

```bash
# Editable local install (zero required deps)
pip install -e .

# With optional Pillow support for transparent RGBA sprite export
pip install -e ".[render]"
```

## Python Usage

```python
from mythology_library import (
    get_character,
    list_characters,
    search_characters,
    resolve_cast,
    export_catalog,
    stats,
    get_relations,
    get_family_tree,
    find_connection,
    export_tree_mermaid,
    tree_stats,
)

# Inspect scripture-verified appearance, bio, deeds & mount
h = get_character("Hayagriva")
print(h.visual_description)
print(h.bio, h.deeds, h.mount, h.source)

# Search & filter
elephants = search_characters("elephant", verified_only=True)
devi_list = list_characters(tradition="Devi", archetype="deity_cosmic", limit=10)

# Resolve cast from any script
cast = resolve_cast("Mahabali & Vamana", "King Mahabali welcomed Vamana.")

# Traverse the character relationship tree & shortest paths
print(tree_stats())
print(get_relations("Arjuna"))
print(get_family_tree("Shiva", depth=2))
print(find_connection("Abhimanyu", "Krishna"))  # 2 hops: Abhimanyu -> Subhadra -> Krishna
print(export_tree_mermaid("Shiva", depth=1))

# Export dataset
export_catalog("characters.csv", fmt="csv")
export_catalog("verified.jsonl", fmt="jsonl", verified_only=True)
```

## CLI Usage

```bash
mythlib stats
mythlib get Hayagriva
mythlib search "peacock" --limit 10
mythlib relations Shiva
mythlib tree Arjuna --depth 2 --mermaid
mythlib path Abhimanyu Krishna
mythlib export --format csv -o characters.csv
```

## Run Tests

```bash
pytest -q
```

## Notes on Sprite Rendering

`render_character_png(...)` uses the optional `Pillow` extra and renders transparent RGBA sprites when paired with Quixie's `pipeline` renderer on `PYTHONPATH` (or via Quixie's HTTP endpoint `GET /api/characters/{name}/sprite.png`). All catalog, bio, deeds, export, tree, path, and Mermaid features work 100% standalone.

## License

Code & packaging: MIT (see [LICENSE](LICENSE)). Traditional mythological names, genealogies, and scriptural references are public cultural heritage.
