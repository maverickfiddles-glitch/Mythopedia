# `hindu-mythology-characters` (`mythology_library` / `mythopedia`) — v0.6.0

Standalone Python package, **npm (JS/TS) package** (`mythopedia`), CLI (`mythlib`), dataset, **descriptive relationship graph**, **interactive HTML explorer** (filter by tradition, **yuga**, **race**, **realm**), **race-based visual fallback descriptions**, and **multi-source weekly discovery** for **1,931+ attested Indian mythological characters and creatures**.

- **Zero mandatory runtime dependencies** for querying, filtering by `yuga`/`race`/`realm`, alias/Devanagari lookup, explained relationship tree traversal, shortest-path narratives, Mermaid/HTML export, reel prompt/bundle helpers, and JSON/JSONL/CSV export.
- **Standalone transparent sprite renderer** (`pip install -e ".[render]"`, Pillow only — lazily imported so bare Python stays zero-dep!).
- **Interactive Tree Explorer:** Open **[tree.html](tree.html)** in any browser (zero-backend search, **Yuga & Race filters**, node inspector with **race-fallback appearances**, explained relationship edges, and shortest-path narrative highlighter across `457` linked characters).
- **Visual Lineage Diagrams:** See **[TREE.md](TREE.md)** for rendered Mermaid family/lineage trees.

> **Honest Status (`v0.6.0`):**
> - `1,931` unique attested characters & creatures across `12` traditions, **`6` yuga tags**, **`19` Puranic/Vedic races**, **`15` realms**, and `13` structural archetypes.
> - Appearance transparency (`appearance_source`): `146` `"scripture_verified"`, `129` `"tradition_default"`, and `1,656` clean `"race_fallback"` descriptions (never faking scripture citations!).
> - `120` curated attested `bio` + `deeds` and `260` Devanagari (`name_hi`) entries.
> - `498` attested relationship edges linking `457` characters — **every edge includes `relation_label`, plain-English `description`, `yuga`, and `source`**.
> - Weekly automated **multi-source discovery** (`Wikidata SPARQL` + `Wikipedia Categories`) opens PRs for human review (`scripts/discover_new_characters.py`).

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
    build_tree_html,
    tree_stats,
    get_prompt,
    get_episode_bundle,
    render_character_png,
)

# Inspect scripture-verified appearance, Devanagari name, aliases, bio, deeds & mount
h = get_character("Hayagriva")
print(h.name_hi, h.pronunciation, h.aliases)
print(h.visual_description)
print(h.bio, h.deeds, h.mount, h.source)

# Alias & Devanagari lookup works automatically
assert get_character("घोषा").name == "Ghosha"
assert get_character("Parshuram").name == "Parashurama"

# Search & filter
elephants = search_characters("elephant", verified_only=True)
devi_list = list_characters(tradition="Devi", archetype="deity_cosmic", limit=10)

# Resolve cast from English or Devanagari script
cast = resolve_cast("Mahabali & Vamana", "King Mahabali welcomed Vamana.")

# Reel-builder helpers: image prompt + complete episode bundle
print(get_prompt("Hayagriva", style="cinematic", action="rescuing the sacred Vedas"))
bundle = get_episode_bundle("Mahabali & Vamana", "King Mahabali welcomed Vamana in the royal courtyard.")

# Traverse the character relationship tree, shortest paths & interactive HTML explorer
print(tree_stats())
print(get_relations("Arjuna"))
print(get_family_tree("Shiva", depth=2))
print(find_connection("Abhimanyu", "Krishna"))  # 2 hops: Abhimanyu -> Subhadra -> Krishna
print(export_tree_mermaid("Shiva", depth=1))
build_tree_html("tree.html")

# Standalone transparent RGBA sprite export (requires `pip install -e ".[render]"`)
render_character_png("Hayagriva", "hayagriva.png", width=360, height=480)

# Export dataset
export_catalog("characters.csv", fmt="csv")
export_catalog("verified.jsonl", fmt="jsonl", verified_only=True)
```

## CLI Usage

```bash
mythlib stats
mythlib get Hayagriva
mythlib get घोषा
mythlib search "peacock" --limit 10
mythlib relations Shiva
mythlib tree Arjuna --depth 2 --mermaid
mythlib path Abhimanyu Krishna
mythlib prompt Varaha --style scroll
mythlib bundle "Mahabali & Vamana" "King Mahabali welcomed Vamana."
mythlib build-tree-html -o tree.html
mythlib export --format csv -o characters.csv
```

## Run Tests

```bash
# Python
pytest -q

# Node.js / npm
npm test
```

## JavaScript / TypeScript (npm)

Works directly in Node.js (18+), Bun, Deno, and bundlers with **zero runtime dependencies**, dual **ESM + CommonJS**, and bundled TypeScript `.d.ts` definitions sharing the same `mythology_characters.json`:

```bash
# Install directly from GitHub
npm install github:maverickfiddles-glitch/Mythopedia
```

```js
import {
  getCharacter,
  searchCharacters,
  resolveCast,
  getFamilyTree,
  findConnection,
  exportTreeMermaid,
  getPrompt,
  getEpisodeBundle,
} from "mythopedia";

const h = getCharacter("Hayagriva"); // also accepts aliases & Devanagari: getCharacter("घोषा")
console.log(h.visual_description, h.name_hi, h.pronunciation);

const conn = findConnection("Abhimanyu", "Krishna"); // 2 hops
const prompt = getPrompt("Varaha", { style: "cinematic", action: "lifting the Earth" });
const bundle = getEpisodeBundle("Mahabali & Vamana", "King Mahabali welcomed Vamana.");
```

```bash
# CLI via npm/npx
npx mythlib stats
npx mythlib prompt Varaha --style scroll
```

*(Note: transparent PNG sprite rendering via Pillow is Python-only. To publish to the public npm registry, run `npm login && npm publish`.)*

## Notes on Sprite Rendering

`render_character_png(...)` uses the optional `Pillow` extra (`pip install -e ".[render]"`) and runs **100% standalone** via `mythology_library.archetypes` — no Quixie repo or external renderer required. All catalog, alias/Devanagari lookup, bio, deeds, export, tree, path, Mermaid, HTML explorer, and reel-helper features work with zero dependencies.

See **[CHANGELOG.md](CHANGELOG.md)** for release history and **[CONTRIBUTING.md](CONTRIBUTING.md)** for guidelines on adding verified entries, sources, or relations.

## License

Code & packaging: MIT (see [LICENSE](LICENSE)). Traditional mythological names, genealogies, and scriptural references are public cultural heritage.
