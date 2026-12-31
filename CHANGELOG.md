# Changelog

## 1.2.0 — 2026-12-31
- **Catalog deduplication, entity separation & curation (`1,850` characters, `545` relations):**
  - Tagged `entity_type` (`character | place | vahana_beast`) so place stubs (`Vaikuntha`) and mounts (`Nandi`, `Garuda`, `Airavata`, `Mushika`) are cleanly separated from `resolve_cast()`/`resolveCast()` by default, while restoring major story characters (`Matsya`, `Kurma`, `Jatayu`, `Sampati`, `Maricha`, `Gajendra`, `Kamadhenu`).
  - Merged `65` alias-as-primary duplicates, `20` phonetic/spelling duplicates, and `3` same-species beast duplicates losslessly (`scripts/dedup_catalog.py`), removed `3` symmetric reverse-duplicate edges, and added Puranic nuance notes on `Brahma -> Saraswati`.
  - Filled all **100** remaining empty bios (now **0** empty bios across all 1,850 entries), enriched **29** high-degree `race_fallback` hubs with `name_hi`, `name_iast`, and concise bios, and replaced **19** boilerplate relation descriptions with narrative context.
  - Added strict CI gates in `scripts/validate_catalog.py` for header counts, alias-as-primary collisions, symmetric duplicates, and untagged places.
- **Security, supply-chain & browser-native ESM hardening:**
  - Added Subresource Integrity (`integrity="sha384-..."`, `crossorigin="anonymous"`) on the `three@0.147.0` and `3d-force-graph@1.73.4` CDN `<script>` tags in `html_tree.py`.
  - Applied `escHtml()` across all remaining `innerHTML` sinks in `html_tree.py` (Inspector header/overview/lore/deeds/source with `https?://` link guard, Directory cards, Script → Cast, Compare modal, Command Palette, Scene Composer, Yuga/Legend pills, Shortest Path) and inlined the 5 Lucide SVG icons as a fallback so live GitHub Pages renders icons without `npm ci`.
  - Pinned all GitHub Actions across `.github/workflows/{ci.yml,pages.yml,release.yml,auto-discover.yml}` to full 40-character commit SHAs and added `permissions: contents: read` + CLI smoke tests in `ci.yml`.
  - Added `scripts/build_esm.mjs` emitting browser-native `js/svg.mjs` (`mythopedia/svg-esm`) and updated `js/element.mjs` (`<mythopedia-sprite>`) to work directly in browsers via `catalog-url`, `data-character`, or `.character` with no bundler required.
- **Packaging & API polish:**
  - Dynamic `__version__` in `src/mythology_library/__init__.py`, `version` export in JS (`index.cjs`, `index.mjs`, `index.d.ts`), `py.typed` included in `pyproject.toml` `package-data`, expanded CSV columns in `catalog.py`, and `_mermaid_escape()` in `graph.py`.
  - Added `.agents/` and `skills-lock.json` to `.gitignore`.

## 1.1.0 — 2026-12-30
- **Upgraded SVG & Pillow character renderers (`js/svg.cjs`, `src/mythology_library/archetypes.py`):**
  - Unique per-sprite `<defs>` gradients (`skin`, `robe`, `trim`, `gold`, `aura`, `shadow`), curved anatomical limbs & feet, full parity across all 13 archetypes (fixing `Matsya` aquatic fish vs quadruped), all 15 headgears (including `Krishna` peacock feather, `Ravana` flanking heads + 7-spired crown, `Narasimha` roaring face inside mane, `Gandhari` blindfold, `Hayagriva`, `Varaha`), 6 `hair_style`s, 7 `facial` traits, 8 `expression`s, and 5-hooded `serpent_naga`.
  - Added 4 props (`vajra`, `parashu`, `ankusha`, `kamandalu`), data-driven back-arm weapon selection from `rec.weapons`, multi-armed `6`/`8`/`10`-arm silhouettes, optional `pedestal` (`"none" | "lotus" | "arch"`), `facing` (`1 | -1 | "left" | "right"`), and semantic `<g data-part="...">` rig groups.
  - Added parchment-light contrast fixes (`Nandi` horn ink outline, `Matsya` water ripples) and synced `Matsya`/`Nandi` details in `archetypes.py`.
- **Scene composer, Web Component & subpath exports:**
  - Added `renderSceneSvg(items, opts)` for multi-character scenes (facing, scale, pedestal) in JS/TS (`ESM`/`CJS`/`.d.ts`).
  - Added zero-dep `<mythopedia-sprite>` Web Component (`mythopedia/element`), subpath exports (`mythopedia/svg`, `mythopedia/core`, `mythopedia/schema`), and PEP 561 `py.typed`.
- **Encyclopedia UX & bugfixes (`html_tree.py`, `tree.html`):**
  - Fixed idle `beaconRaf` loop leak, cached Three.js `SpriteMaterial`s (`labelMatCache`, `coronaMats`), synced `beadMat` on theme switch, and synced tradition legend pills with `#trad`.
  - Added Inspector **Facing (`R`/`L`)** & **Pedestal (`none`/`lotus`/`arch`)** toggles, **Copy SVG**, **PNG download**, **9:16 Card exporter**, reduced-motion-safe idle CSS animations, **facing-each-other Compare sprites**, and shareable `#compare=`, `#tab=`, `#theme=` URL hashes.
- **CLI, QA & CI (`js/cli.mjs`, `scripts/`, `.github/workflows/`):**
  - Added `--facing` and `--pedestal` flags to `mythlib svg`, `npm run typecheck`, `npm run visual-qa` (SVGO + `@resvg/resvg-js` dark/light contact sheets), `npm run check`, `scripts/validate_catalog.py` (`jsonschema` + `catalog.schema.json`), `ruff` checks in CI, and npm provenance in `release.yml`.

## 1.0.0 — 2026-12-28
- **Zero dangling relation endpoints (`1,938` exact characters everywhere):** Added the `7` missing attested entries referenced in `relations[]` (`Anjana Elephant`, `Ayu`, `Markandeya`, `Supratika Elephant`, `Thirumangai`, `Urvashi`, `Vamana Elephant` — with `Markandeya` & `Urvashi` promoted to `scripture_verified`, bringing verified profiles to **`178`**), fixed stale `"Kansa"` prose → `"Kamsa"`, and added a **strict dangling-edge CI gate** in `.github/workflows/ci.yml`.
- **Huge payload compression (`-42.6%` JSON):** Deduplicated repeated `fallback_description` strings into the single top-level `race_visual_fallbacks` map (resolved at runtime in Python `catalog.py`, JS `js/core.cjs`, and `tree.html`).
- **Compare mode & Bookmarks (`localStorage`):** Side-by-side **Compare Characters** modal showing both SVG sprites, metadata, weapons, festivals, deeds, AND automatic shortest lineage path between them, plus **`★` Saved bookmarks** in Inspector & Directory.
- **3D Starfield & 2D Collision Polish:** Added subtle golden celestial starfield in the 3D sphere (when Three.js is exposed), staggered Radial Focus arc labels, and wider Yuga Timeline row spacing.
- **Synced `v1.0.0` JSON back into Quixie.**

## 0.9.0 — 2026-12-28
- **3D Celestial Sphere Graph (`3d-force-graph@1.73.4`):** Default interactive **3D Sphere** view pulling all `506` linked characters onto a rotating radius-`320` sphere (`#0b0a1f` cosmic dark / `#f3ead6` parchment light), with smooth orbit camera fly-to, rich node/link hover tooltips, live directional light particles streaming along selected & traced shortest-path edges, live filter/legend reactivity, auto-rotate `Spin` toggle, and graceful offline fallback to the 2D SVG Constellation.
- **Complete 2D Graph Atlas UX Revamp:**
  - **3 smoothly animated layouts** (`requestAnimationFrame` + exponential ease-out morphing): **Constellation Clusters** (tradition rings with hub-weighted sizing), **Yuga Timeline** columns, and **Radial Focus Mandala** (centered character with orbiting hops & arc labels).
  - **Curved Bezier lineage arcs** color- and dash-encoded by relationship type (`Parent`, `Spouse`, `Sibling`, `Guru`, `Avatar`, `Mount`, `Ally`, `Rival`, `Friend`, `Created`) + **animated golden flow dashes** and arrowheads along traced paths.
  - **Floating hover spotlight & mini-sprite preview card**, **right-hand slide-in Inspector** with glowing animated halo ring, **smooth camera fly-to**, **clickable Minimap**, **interactive Relationship Legend** (toggle edge types live), **Command Palette (`⌘K` / `/`)** across all `1,931` characters with SVG thumbnails, and **cursor-anchored wheel zoom**.
  - **Typography & themes:** `Cormorant Garamond` + `Plus Jakarta Sans` + `Noto Serif Devanagari` (with full offline fallbacks), Night-Manuscript Dark & Parchment Light themes, themed scrollbars/selection/focus rings, and full `prefers-reduced-motion` support.

## 0.8.0 — 2026-12-28
- **Storytelling metadata (`scripts/enrich_v080_storytelling.py`):** Added `weapons[]`, `boons[]`, `curses[]`, `festivals[]`, `symbolism`, and verified `reference_url` links for `49` iconic figures (normalized schema across all `1,931` entries in both Python & JS/TS APIs).
- **3-Tab Living Encyclopedia (`tree.html`):**
  - **Tree tab:** Directional arrowheads (`marker-end`), edge hover tooltips (`<title>`), Tradition vs Yuga Timeline, 1/2-hop Focus mode, **Export SVG & Export PNG**.
  - **Directory tab:** Search & filter **ALL `1,931` characters** (not just linked graph nodes) with paginated cards & **live inline SVG sprites**.
  - **Script → Cast tab:** Paste any English or Hindi script to resolve cast, display SVG sprites, show relationships, infer biome hint & copy prompts.
  - **Inspector upgrades:** Live SVG sprite preview, **Copy Prompt**, **Download SVG**, clickable `reference_url`, and storytelling badges (`weapons`, `boons`, `curses`, `festivals`, `symbolism`).
  - **Polish:** Dark / Parchment Light theme toggle, mobile responsive drawer, `/` search & `Esc` reset shortcuts. Reuses `js/svg.cjs` directly (zero duplicate SVG code!).
- **First tagged GitHub Release (`v0.8.0`)** attaching `.whl`, `.tar.gz`, `.tgz`, and `tree.html`.

## 0.7.0 — 2026-12-28
- **Data depth & IAST diacritics (`scripts/enrich_v070_depth_and_graph.py`):** Promoted **`30`** more major figures to `"scripture_verified"` (`146` → **`176`**) covering Ashta-Dikpalas, Navagrahas, Panchakanya, Saptarishis, core Ramayana/Mahabharata kin, and Bhakti acharyas (`147` curated bios/deeds, `284` Devanagari names, `39` `name_iast` diacritics with pronunciation hints & IAST-aware lookup).
- **Deeper relationship graph (`498` → `552` edges, `457` → `508` linked):** Linked the Saptarishis to Brahma, Adityas/Vasus/Rudras to Kashyapa/Agni/Shiva/Indra, Panchakanya & epic kin, all `32` Chausath Yoginis to Durga, and Bhakti guru-shishya lineages — with rich plain-English edge narratives.
- **Zero-dep browser/Node SVG sprite renderer:** Added `js/svg.cjs` exporting `renderCharacterSvg(name, opts)` + CLI `mythlib svg <name>` for web/React/Remotion apps.
- **Python sprite polish:** Added radiant **prabhamandala halos** behind `deity_cosmic` figures (mirrored in both `Mythopedia` and `Quixie`).
- **Interactive `tree.html` upgrade:** Added **Tradition vs Yuga Timeline** layout toggle, **Focus ego-network (1-hop / 2-hop)**, **`Realm` filter dropdown**, **shareable `#Name` & `#path=A,B` URL hashes**, **IAST + pronunciation + aliases** in the inspector, and **Export SVG** download.
- **Stricter multi-source discovery:** Required explicit Hindu/Vedic/Puranic/epic context keywords in descriptions (blocks `Yeti` / `Ketumati` / cryptid / Buddhist noise before Monday PR review).
- **README badges** added for CI, GitHub Pages live explorer, MIT License, character count & relationship count.

## 0.6.0 — 2026-12-28
- **Full Yuga, Race & Realm taxonomy (`1,931` characters):** Classified every entry with `yuga` (`Satya Yuga`, `Treta Yuga`, `Dvapara Yuga`, `Kali Yuga`, `Timeless`, `Multiple Yugas`), `race` (`19` authentic classes including `Deva`, `Devi`, `Asura`, `Daitya`, `Danava`, `Rakshasa`, `Vanara`, `Riksha`, `Naga`, `Yaksha`, `Gandharva`, `Apsara`, `Kinnara`, `Vidyadhara`, `Rishi`, `Bhakta / Acharya`, `Manava`, `Divya Pashu`, `Vetala`), and `realm` (`Vaikuntha`, `Kailasa`, `Svarga`, `Patala`, `Lanka`, `Ayodhya`, `Kishkindha`, `Hastinapura`, `Indraprastha`, `Dwaraka`, `Vrindavana`, `Kashi`, `Madurai`, `Tirumala`, `Martyaloka`).
- **Race-based visual fallback system:** Added respectful iconographic fallbacks for all `19` races (`appearance.fallback_description` + honest `appearance_source`: `scripture_verified` | `tradition_default` | `race_fallback`). `visual_description` automatically uses race fallbacks whenever an entry lacks scripture-specific attire text (removing all boilerplate tokens).
- **Detailed, explained relationship graph (`498` edges):** Every edge now carries a human-readable `relation_label`, plain-English `description`, `yuga`, and `source` citation. `find_connection` / `findConnection` now return a readable `narrative` string.
- **Interactive `tree.html` upgrade:** Added **Yuga** and **Race** filter dropdowns, realm/race/yuga/source badges, race-fallback appearance display, and full per-edge explanations in both the node inspector and shortest-path panel.
- **Multi-source weekly discovery:** Upgraded `scripts/discover_new_characters.py` to scan **both Wikidata SPARQL and English Wikipedia Categories** (with REST summaries) and auto-classify candidates with `yuga`, `race`, `realm`, and race-fallback visuals.
- **CLI & API parity:** Added `list` filtering by `--yuga`, `--race`, `--realm` in both Python (`mythlib`) and JS/TS (`mythopedia@0.6.0`).

## 0.5.0 — 2026-12-28
- **Grand expansion across all 6 categories (`1,838` → `1,931` characters):** Added `93` unique attested figures via `scripts/add_v050_grand_catalog.py`:
  - **Gods & Deities:** `Dhata`, `Vivasvan`, `Dhara`, `Ahas`, `Anala`, `Ekapada`, `Harana`, `Ishvara`, `Balabhadra`, `Venkateswara`, `Khandoba`, `Nara`.
  - **Goddesses & Chausath (64) Yoginis:** `Meenakshi`, `Vishalakshi`, `Annapurna`, `Santoshi`, `Sheetala`, `Mariamman`, `Niladevi`, and `32` missing Yoginis from the Chausath Yogini roster, plus `8` sacred river goddesses (`Sharayu`, `Tapi`, `Mahi`, `Brahmaputra`, `Alaknanda`, `Bhagirathi`, `Kshipra`, `Sabarmati`).
  - **Asuras & Rakshasa Generals:** `Jambha`, `Arbuda`, `Taraka`, `Mayavi`, `Dundubhi`, `Dantavaktra`, `Vajramushti`, `Akshakumara`, `Vajradamshtra`, `Yajnakopa`, `Suparshva`.
  - **Vanara Sena (Valmiki Ramayana):** `Panasa`, `Satabali`, `Dhumra`, `Gaja`, `Vinata Vanara`, `Sharabha Vanara`, `Kumuda Vanara`, `Rishabha Vanara`, `Pramathi Vanara`, `Vegadarshin`, `Jyotirmukha`, `Krathana Vanara`, `Harivara`, `Gavya`, `Durmukha Vanara`, `Mahabala`, `Supatali`.
  - **Significant Humans:** `Kevat`, `Adhiratha`, `Dasharaja`, `Bhoja`.
  - **Mythical Creatures & Divine Hounds:** `Mushika`, `Shyama Dog` & `Sabala Dog` (Yama's Rigvedic hounds), `Viswavasu`, `Kinnari`, `Vidyadhara`, `Vetala`, `Chakora`, `Chataka`.
- **Updated counts:** `146` `scripture_verified`, `120` with curated `bio` + `deeds`, `260` Devanagari localized entries, `498` attested relationship edges linking `457` characters.
- **Regenerated `TREE.md` and `tree.html`** with Vanara Sena & divine vahanas sections.

## 0.4.0 — 2026-12-28
- **Major catalog expansion (`1,728` → `1,838` characters):** Added `110` missing core and attested figures via `scripts/add_core_and_missing.py`, including the Trimurti (`Brahma`, `Vishnu`, `Shiva`), Tridevi (`Saraswati`, `Lakshmi`, `Parvati`, `Durga`), `Hanuman`, `Rama`, `Sita`, `Krishna`, `Matsya`, `Kurma`, `Narasimha`, `Buddha`, `Indra`, `Yama`, `Vishvakarma`, `Ayyappan`, all **8 Ashtalakshmi**, `Tripura Sundari` & `Bhuvaneshvari` (completing all **10 Mahavidyas**), `Maheshvari` (completing all **8 Ashtamatrikas**), major Mahabharata/Ramayana figures (`Arjuna`, `Bhima`, `Yudhishthira`, `Kunti`, `Bhishma`, `Drona`, `Karna`, `Duryodhana`, `Gandhari`, `Ashwatthama`, `Ekalavya`, `Ravana`, `Kumbhakarna`, `Shabari`, `Jatayu`, `Savitri`, `Shibi`, `Dhruva`, `Sudama`), Upanishadic sages (`Nachiketa`, `Shvetaketu`, `Satyakama Jabala`, `Pravahana Jaivali`, `Upakosala`, `Bhrigu`), Puranic asuras & vahanas (`Hiranyakashipu`, `Prahlada`, `Mahishasura`, `Garuda`, `Nandi`, `Shesha`, `Vasuki`, `Gandaberunda`), and Bhakti acharyas & poets (`Adi Shankara`, `Vallabhacharya`, `Dnyaneshwar`, `Akkamahadevi`, `Basavanna`, `Allama Prabhu`, `Vidyapati`, `Narsinh Mehta`, `Sankardev`, etc.).
- **Counts doubled/tripled:** `138` `scripture_verified` profiles (`+66`), `114` curated bios & deeds (`+55`), `167` Devanagari/localized entries (`+110`), `457` clean directed relationship edges linking `416` characters (reversed duplicate `avatar_of` edges cleaned).
- **Zero-dependency fix:** Made `PIL` / `archetypes` import lazy inside `render_character_png(...)` so bare Python imports `mythology_library` with zero external packages.
- **Regenerated `TREE.md` and `tree.html`** for `v0.4.0`.

## 0.3.0 — 2026-12-28
- **Standalone sprite renderer:** Bundled `mythology_library.archetypes` so `render_character_png(...)` works completely standalone with zero Quixie dependency.
- **Sprite fixes:** Removed duplicate back-right chakra on `Varaha` (now holds lotus + chakra) and suppressed stray human back hair behind `elephant`/`horse`/`boar` heads.
- **Exact scriptural `source` citations** tagged across attested rosters (`Mahabharata, Adi Parva (Sambhava/Astika Parva)`, `Skanda Purana (Kashi Khanda)`, `Periya Puranam`, `Naalayira Divya Prabandham`, `Vishnu Purana 3.3`, `Matanga Lila`, `Panchatantra Book 1`).
- **Devanagari & aliases:** Added `name_hi`, `aliases[]`, and phonetic `pronunciation` hints for 60+ core figures, plus alias- and Devanagari-aware `get_character`, `search_characters`, and `resolve_cast`.
- **Expanded relationship tree:** Added Kaurava siblings, Sarpa Satra Nagas, Ashta-Diggaja mates, Solar/Lunar dynasty links, Nayanar/Alvar links (`400+` total attested edges).
- **Reel builder helpers:** Added `get_prompt(name, style=...)` and `get_episode_bundle(title, script)`.
- **Interactive `tree.html`:** Added zero-backend single-file pan/zoom graph explorer with search, tradition filter, node inspector & shortest-path highlighter (`mythlib build-tree-html`).
- **JavaScript / TypeScript npm package:** Added zero-dependency dual ESM/CJS package (`js/index.mjs`, `js/index.cjs`, `js/core.cjs`, `js/index.d.ts`, `js/cli.mjs`) sharing the single `mythology_characters.json` source of truth, plus Node tests (`npm test`) and CI job (`test-node`).
- **Release readiness:** Added GitHub Actions CI, `CONTRIBUTING.md`, and `CHANGELOG.md`.

## 0.2.0 — 2026-12-28
- Initial standalone package release with `1,728` attested characters, `72` `scripture_verified` profiles, `59` curated bios & deeds, `264` relationship edges, Mermaid `TREE.md`, and CLI (`mythlib`).
