# `Mythopedia` (`hindu-mythology-characters` / `mythology_library`) — v1.1.0

[![CI](https://github.com/maverickfiddles-glitch/Mythopedia/actions/workflows/ci.yml/badge.svg)](https://github.com/maverickfiddles-glitch/Mythopedia/actions/workflows/ci.yml)
[![Live Encyclopedia](https://img.shields.io/badge/Live%20Atlas-GitHub%20Pages-e0ae3e)](https://maverickfiddles-glitch.github.io/Mythopedia/)
[![License: MIT](https://img.shields.io/badge/License-MIT-a62632.svg)](LICENSE)
![Characters](https://img.shields.io/badge/characters-1%2C938-4a82c9)
![Edges](https://img.shields.io/badge/relationships-550-4ba67f)
![Dangling](https://img.shields.io/badge/dangling%20edges-0-45a882)

Standalone Python package, **zero-dep npm (JS/TS) package** (`mythopedia`) with **built-in SVG sprite rendering**, CLI (`mythlib`), dataset, **explained relationship graph**, **3-tab interactive Encyclopedia & Tree web app**, **storytelling fields** (`weapons`, `boons`, `curses`, `festivals`, `symbolism`, clickable `reference_url`), **race-based visual fallbacks**, and **multi-source weekly discovery** for **1,931+ attested Indian mythological characters and creatures**.

- **Zero mandatory runtime dependencies** for querying, filtering by `yuga`/`race`/`realm`, alias/IAST/Devanagari lookup, explained relationship tree traversal, shortest-path narratives, Mermaid/HTML export, SVG sprite rendering (JS/TS), reel prompt/bundle helpers, and JSON/JSONL/CSV export.
- **Interactive 3-Tab Encyclopedia:** **[Open live](https://maverickfiddles-glitch.github.io/Mythopedia/)** or open **[tree.html](tree.html)** locally:
  - **Tree:** Tradition vs Yuga Timeline layout, 1/2-hop Focus mode, **directional arrowheads**, edge hover tooltips, shareable `#Name` & `#path=A,B` URLs, **Export SVG & Export PNG**.
  - **Directory (`1,938`):** Browse & filter **every** character with live inline SVG sprites, **★ Saved bookmarks**, Copy Prompt, Download SVG, storytelling metadata & clickable source links.
  - **Script → Cast:** Paste any English/Hindi script to detect cast, render sprites, show tree connections, infer biome hint, and copy reel prompts.
  - **UX:** Dark / Parchment Light theme toggle, mobile responsive drawer, `/` search & `Esc` reset shortcuts.
- **Visual Lineage Diagrams:** See **[TREE.md](TREE.md)** for rendered Mermaid family/lineage trees.

> **Honest Status (`v0.7.0`):**
> - `1,931` unique attested characters & creatures across `12` traditions, **`6` yuga tags**, **`19` Puranic/Vedic races**, **`15` realms**, and `13` structural archetypes.
> - Appearance transparency (`appearance_source`): **`176` `"scripture_verified"`**, **`129` `"tradition_default"`**, and **`1,626` `"race_fallback"`** descriptions.
> - **`147`** curated attested `bio` + `deeds`, **`284`** Devanagari (`name_hi`), and **`39`** IAST (`name_iast`) entries.
> - **`552` explained relationship edges linking `508` characters** (every edge carries `relation_label`, plain-English `description`, `yuga`, and `source`).
> - Weekly automated **multi-source discovery** (`Wikidata SPARQL` + `Wikipedia Categories`) requires explicit Hindu/epic context keywords and opens PRs for human review (`scripts/discover_new_characters.py`).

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

const conn = findConnection("Abhimanyu", "Krishna"); // 2 hops + narrative
const prompt = getPrompt("Varaha", { style: "cinematic", action: "lifting the Earth" });
const bundle = getEpisodeBundle("Mahabali & Vamana", "King Mahabali welcomed Vamana.");
const svg = renderCharacterSvg("Vishnu", { width: 360, height: 480, facing: "right", pedestal: "lotus" }); // zero-dep SVG sprite with data-part/data-pivot rig groups!
const scene = renderSceneSvg([{ character: "Rama", facing: 1 }, { character: "Hanuman", facing: -1, pedestal: "lotus" }]);
// Subpath exports: "mythopedia/svg", "mythopedia/core", "mythopedia/schema", "mythopedia/element" (bundler-ready <mythopedia-sprite> Web Component)
```

```bash
# CLI via npm/npx
npx mythlib stats
npx mythlib list --yuga "Treta Yuga" --race Vanara
npx mythlib svg Vishnu > vishnu.svg
npx mythlib prompt Varaha --style scroll
```

*(Transparent PNG sprite rendering via Pillow is Python-only; scalable **SVG** sprite rendering works natively in JS/TS & browsers via `renderCharacterSvg`. To publish to the public npm registry, run `npm login && npm publish`.)*

## Notes on Sprite Rendering

`render_character_png(...)` uses the optional `Pillow` extra (`pip install -e ".[render]"`) and runs **100% standalone** via `mythology_library.archetypes` — no Quixie repo or external renderer required. All catalog, alias/Devanagari lookup, bio, deeds, export, tree, path, Mermaid, HTML explorer, and reel-helper features work with zero dependencies.

See **[CHANGELOG.md](CHANGELOG.md)** for release history and **[CONTRIBUTING.md](CONTRIBUTING.md)** for guidelines on adding verified entries, sources, or relations.

## License

Code & packaging: MIT (see [LICENSE](LICENSE)). Traditional mythological names, genealogies, and scriptural references are public cultural heritage.
