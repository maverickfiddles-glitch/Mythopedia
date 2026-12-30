"use strict";

/**
 * Pure zero-dependency factory for `hindu-mythology-characters` (`Mythopedia`).
 * Shared by both CJS (`./index.cjs`) and ESM (`./index.mjs`) entrypoints.
 */

const SYMMETRIC_RELATIONS = new Set([
  "spouse_of",
  "sibling_of",
  "ally_of",
  "rival_of",
  "friend_of",
]);

const INVERSE_LABELS = {
  parent_of: "child_of",
  guru_of: "disciple_of",
  avatar_of: "has_avatar",
  mount_of: "rides",
  created_by: "created",
};

const INVERSE_DISPLAY = {
  parent_of: "Child of",
  guru_of: "Disciple of",
  avatar_of: "Has avatar / form",
  mount_of: "Rides (Vahana)",
  created_by: "Created",
};

const STYLE_PREFIXES = {
  miniature:
    "Ornate Indian Pahari/Rajasthani miniature painting, warm antique parchment grain, gold leaf trim, respectful traditional iconography",
  cinematic:
    "Dramatic cinematic lighting, volumetric sunbeams, atmospheric chiaroscuro, painterly epic realism, respectful depiction",
  scroll:
    "Shadow-puppet illuminated scroll cinema, backlit silhouettes, carved prabhamandala halo, floating serif aesthetic",
  "3d":
    "Stylized 3D animated character turnaround, clean studio rim lighting, faithful traditional jewelry and attire",
};

const BIOME_RULES = [
  ["himalaya_snow", ["himalaya", "kailash", "snow", "mountain", "peak"]],
  ["ocean_shore", ["ocean", "sea", "lanka", "waves", "shore", "bridge"]],
  ["river_ghat", ["river", "ganga", "yamuna", "ghat", "lotus pond"]],
  ["battlefield", ["battlefield", "kurukshetra", "war", "battle", "duel"]],
  ["camp_night", ["camp", "tent", "midnight", "owl"]],
  ["celestial_heaven", ["heaven", "swarga", "vaikuntha", "celestial"]],
  ["forest_gurukul", ["gurukul", "archery", "wooden bird", "arrow"]],
  ["ashram_sacred", ["ashram", "forest", "hermitage", "sage", "tree"]],
  ["royal_courtyard", ["courtyard", "scale", "dove", "palace", "throne"]],
];

function buildVisualDescription(c) {
  const parts = [c.name];
  if (c.race && c.race !== "Manava") parts.push(c.race);
  if (c.is_female) parts.push("female");
  if (c.arms >= 4) parts.push(`${c.arms}-armed`);
  if (c.species !== "human") parts.push(c.species);
  if (c.appearance_source === "race_fallback" && c.fallback_description) {
    parts.push(c.fallback_description);
  } else {
    if (c.distinctive_features) parts.push(c.distinctive_features);
    if (c.attire_desc) parts.push(c.attire_desc);
    if (!c.distinctive_features && !c.attire_desc && c.fallback_description) {
      parts.push(c.fallback_description);
    }
  }
  if (c.mount) parts.push(`mount: ${c.mount}`);
  return parts.filter(Boolean).join("; ");
}

function normalizeCharacter(e, fallbacks = {}) {
  const app = e.appearance || {};
  const race = String(e.race || "Manava");
  const rec = {
    name: String(e.name),
    tradition: String(e.tradition || ""),
    archetype: String(e.archetype || "royal_monarch"),
    role: String(e.role || ""),
    species: String(e.species || "human"),
    is_female: Boolean(e.is_female),
    arms: Number(e.arms ?? 2),
    headgear: String(e.headgear || "none"),
    prop: String(e.prop || "none"),
    facial: String(e.facial || "serene"),
    expression: String(e.expression || "serene"),
    hair_style: String(e.hair_style || "short"),
    has_cape: Boolean(e.has_cape),
    pose: String(e.pose || "stand"),
    scale: Number(e.scale ?? 1.0),
    skin: (e.skin || [0, 0, 0]).map(Number),
    robe: (e.robe || [0, 0, 0]).map(Number),
    trim: (e.trim || [0, 0, 0]).map(Number),
    verified_iconography: String(e.verified_iconography || "tradition_default"),
    attire_desc: String(app.attire_desc || ""),
    distinctive_features: String(app.distinctive_features || ""),
    mount: String(app.mount || ""),
    source: String(app.source || ""),
    bio: String(e.bio || ""),
    deeds: Array.isArray(e.deeds) ? e.deeds.map(String) : [],
    name_hi: String(e.name_hi || ""),
    name_iast: String(e.name_iast || ""),
    aliases: Array.isArray(e.aliases) ? e.aliases.map(String) : [],
    pronunciation: String(e.pronunciation || ""),
    yuga: String(e.yuga || "Multiple Yugas"),
    race: String(e.race || "Manava"),
    realm: String(e.realm || "Martyaloka"),
    appearance_source: String(app.appearance_source || "race_fallback"),
    fallback_description: String(app.fallback_description || fallbacks[race] || ""),
    weapons: Array.isArray(e.weapons) ? e.weapons.map(String) : [],
    boons: Array.isArray(e.boons) ? e.boons.map(String) : [],
    curses: Array.isArray(e.curses) ? e.curses.map(String) : [],
    festivals: Array.isArray(e.festivals) ? e.festivals.map(String) : [],
    symbolism: String(e.symbolism || ""),
    reference_url: String(e.reference_url || ""),
    entity_type: String(e.entity_type || "character"),
  };
  rec.visual_description = buildVisualDescription(rec);
  return Object.freeze(rec);
}

function sortObjectKeys(obj) {
  const out = {};
  for (const k of Object.keys(obj).sort()) out[k] = obj[k];
  return out;
}

function inferBiomeHint(text) {
  const low = String(text || "").toLowerCase();
  for (const [biome, terms] of BIOME_RULES) {
    if (terms.some((t) => low.includes(t))) return biome;
  }
  return "temple_courtyard";
}

function createMythologyLibrary(raw) {
  const fallbacks = raw.race_visual_fallbacks || {};
  const records = (raw.characters || []).map((e) => normalizeCharacter(e, fallbacks));
  const edges = (raw.relations || []).map((e) => ({
    from: String(e.from),
    relation: String(e.relation),
    relation_label: String(e.relation_label || String(e.relation).replace(/_/g, " ")),
    to: String(e.to),
    description: String(e.description || ""),
    yuga: String(e.yuga || ""),
    source: String(e.source || ""),
  }));

  const index = new Map();
  for (const r of records) {
    index.set(r.name.toLowerCase(), r);
    if (r.name_hi) index.set(r.name_hi, r);
    if (r.name_iast && !index.has(r.name_iast.toLowerCase())) index.set(r.name_iast.toLowerCase(), r);
    for (const al of r.aliases) {
      const k = al.toLowerCase();
      if (!index.has(k)) index.set(k, r);
    }
  }

  const adj = new Map();
  const pushAdj = (key, entry) => {
    let list = adj.get(key);
    if (!list) {
      list = [];
      adj.set(key, list);
    }
    list.push(entry);
  };
  for (const e of edges) {
    pushAdj(e.from.toLowerCase(), {
      from: e.from,
      relation: e.relation,
      relation_label: e.relation_label,
      to: e.to,
      description: e.description,
      yuga: e.yuga,
      source: e.source,
      direction: "outgoing",
    });
    const revRel = SYMMETRIC_RELATIONS.has(e.relation)
      ? e.relation
      : INVERSE_LABELS[e.relation] || `inverse_${e.relation}`;
    const revLbl = SYMMETRIC_RELATIONS.has(e.relation)
      ? e.relation_label
      : INVERSE_DISPLAY[e.relation] || revRel.replace(/_/g, " ");
    pushAdj(e.to.toLowerCase(), {
      from: e.to,
      relation: revRel,
      relation_label: revLbl,
      to: e.from,
      description: e.description,
      yuga: e.yuga,
      source: e.source,
      direction: "incoming",
    });
  }

  function getCharacter(name) {
    if (!name) return null;
    const key = String(name).trim();
    return index.get(key.toLowerCase()) || index.get(key) || null;
  }

  function listCharacters(opts = {}) {
    const {
      tradition,
      yuga,
      race,
      realm,
      archetype,
      species,
      is_female,
      verifiedOnly = false,
      limit,
      offset = 0,
    } = opts;
    const tradL = tradition ? String(tradition).toLowerCase() : null;
    const yugaL = yuga ? String(yuga).toLowerCase() : null;
    const raceL = race ? String(race).toLowerCase() : null;
    const realmL = realm ? String(realm).toLowerCase() : null;
    const archL = archetype ? String(archetype).toLowerCase() : null;
    const spL = species ? String(species).toLowerCase() : null;
    let out = records.filter((r) => {
      if (tradL && r.tradition.toLowerCase() !== tradL) return false;
      if (yugaL && r.yuga.toLowerCase() !== yugaL) return false;
      if (raceL && r.race.toLowerCase() !== raceL) return false;
      if (realmL && r.realm.toLowerCase() !== realmL) return false;
      if (archL && r.archetype.toLowerCase() !== archL) return false;
      if (spL && r.species.toLowerCase() !== spL) return false;
      if (typeof is_female === "boolean" && r.is_female !== is_female) return false;
      if (verifiedOnly && r.verified_iconography !== "scripture_verified") return false;
      return true;
    });
    if (offset) out = out.slice(offset);
    if (typeof limit === "number") out = out.slice(0, Math.max(0, limit));
    return out;
  }

  function searchCharacters(query, opts = {}) {
    const { verifiedOnly = false, limit = 25 } = opts;
    const q = String(query || "").trim().toLowerCase();
    if (!q) return listCharacters({ verifiedOnly, limit });
    const hits = [];
    for (const r of records) {
      if (verifiedOnly && r.verified_iconography !== "scripture_verified") continue;
      const nameL = r.name.toLowerCase();
      const hay = [
        nameL,
        r.name_hi,
        r.name_iast,
        r.aliases.join(" "),
        r.tradition,
        r.yuga,
        r.race,
        r.realm,
        r.archetype,
        r.role,
        r.species,
        r.attire_desc,
        r.distinctive_features,
        r.fallback_description,
        r.mount,
        r.source,
        r.bio,
        r.deeds.join(" "),
      ]
        .join(" ")
        .toLowerCase();
      if (hay.includes(q)) {
        const score = nameL === q ? 0 : nameL.startsWith(q) ? 1 : nameL.includes(q) ? 2 : 3;
        hits.push([score, r]);
      }
    }
    hits.sort((a, b) => a[0] - b[0] || a[1].name.localeCompare(b[1].name));
    return hits.slice(0, Math.max(0, limit)).map(([, r]) => r);
  }

  function resolveCast(storyTitle, script, sceneText = "", opts = {}) {
    const includePlaces = Boolean(opts && opts.includePlaces);
    const includeMounts = Boolean(opts && opts.includeMounts);
    const scene = sceneText || script;
    const hits = [];
    const seen = new Set();
    const skip = new Set(["haha", "huhu", "lava", "havan"]);
    const tokenRe = /[A-Za-z]+|[\u0900-\u097f]+/g;
    const allowed = (rec) => {
      const et = rec.entity_type || "character";
      if (!includePlaces && et === "place") return false;
      if (!includeMounts && et === "vahana_beast") return false;
      return true;
    };

    const scan = (text) => {
      const toks = String(text || "").match(tokenRe) || [];
      const found = [];
      for (let i = 0; i < toks.length - 1; i++) {
        const bg = `${toks[i].toLowerCase()} ${toks[i + 1].toLowerCase()}`;
        const rec = index.get(bg);
        if (rec && !seen.has(rec.name) && allowed(rec)) {
          found.push(rec);
          seen.add(rec.name);
        }
      }
      for (const rawT of toks) {
        const t = rawT.toLowerCase();
        const ch = rawT[0];
        const isAsciiLower = ch >= "a" && ch <= "z";
        if (skip.has(t) && isAsciiLower) continue;
        const rec = index.get(t) || index.get(rawT);
        if (rec && !seen.has(rec.name) && allowed(rec)) {
          found.push(rec);
          seen.add(rec.name);
        }
      }
      return found;
    };

    hits.push(...scan(storyTitle));
    hits.push(...scan(scene));
    if (hits.length === 0) hits.push(...scan(script));
    return hits.slice(0, 2);
  }

  function stats() {
    const traditions = {};
    const yugas = {};
    const races = {};
    const realms = {};
    const appearance_sources = {};
    const archetypes = {};
    const species = {};
    let verified = 0;
    let withDeeds = 0;
    let withDevanagari = 0;
    for (const r of records) {
      traditions[r.tradition] = (traditions[r.tradition] || 0) + 1;
      yugas[r.yuga] = (yugas[r.yuga] || 0) + 1;
      races[r.race] = (races[r.race] || 0) + 1;
      realms[r.realm] = (realms[r.realm] || 0) + 1;
      appearance_sources[r.appearance_source] = (appearance_sources[r.appearance_source] || 0) + 1;
      archetypes[r.archetype] = (archetypes[r.archetype] || 0) + 1;
      species[r.species] = (species[r.species] || 0) + 1;
      if (r.verified_iconography === "scripture_verified") verified += 1;
      if (r.deeds.length > 0) withDeeds += 1;
      if (r.name_hi) withDevanagari += 1;
    }
    return {
      total: records.length,
      scripture_verified: verified,
      tradition_default: records.length - verified,
      with_deeds: withDeeds,
      with_devanagari: withDevanagari,
      traditions: sortObjectKeys(traditions),
      yugas: sortObjectKeys(yugas),
      races: sortObjectKeys(races),
      realms: sortObjectKeys(realms),
      appearance_sources: sortObjectKeys(appearance_sources),
      archetypes: sortObjectKeys(archetypes),
      species: sortObjectKeys(species),
    };
  }

  function getRelations(name, opts = {}) {
    if (!name) return [];
    const { relation, direction = "both" } = opts;
    const list = adj.get(String(name).trim().toLowerCase()) || [];
    const relL = relation ? String(relation).toLowerCase() : null;
    const out = [];
    for (const e of list) {
      if ((direction === "outgoing" || direction === "incoming") && e.direction !== direction) {
        continue;
      }
      if (relL && e.relation.toLowerCase() !== relL) continue;
      out.push({ ...e });
    }
    return out;
  }

  function getFamilyTree(root, opts = {}) {
    const { depth = 2, relations } = opts;
    const rootKey = String(root || "").trim().toLowerCase();
    if (!adj.has(rootKey)) {
      return { root, depth, nodes: [root], edges: [], by_depth: { 0: [root] } };
    }
    const relFilter = relations ? new Set([...relations].map((r) => String(r).toLowerCase())) : null;
    const displayRoot = adj.get(rootKey)[0].from;
    const visited = new Map([[rootKey, 0]]);
    const by_depth = { 0: [displayRoot] };
    const nodes = [displayRoot];
    const treeEdges = [];
    const seenEdges = new Set();
    const q = [[rootKey, 0]];
    const maxD = Math.max(0, depth);

    while (q.length > 0) {
      const [cur, d] = q.shift();
      if (d >= maxD) continue;
      for (const e of adj.get(cur) || []) {
        if (relFilter && !relFilter.has(e.relation.toLowerCase())) continue;
        const fromL = e.from.toLowerCase();
        const nxtL = e.to.toLowerCase();
        const lo = fromL < nxtL ? fromL : nxtL;
        const hi = fromL < nxtL ? nxtL : fromL;
        const canonKey = `${lo}|${e.relation}|${hi}`;
        const invKey = `${lo}|${INVERSE_LABELS[e.relation] || e.relation}|${hi}`;
        if (e.direction === "outgoing") {
          const ek = `${fromL}|${e.relation}|${nxtL}`;
          if (!seenEdges.has(ek)) {
            seenEdges.add(ek);
            treeEdges.push({ from: e.from, relation: e.relation, relation_label: e.relation_label, to: e.to, description: e.description, yuga: e.yuga, source: e.source });
          }
        } else if (!seenEdges.has(canonKey) && !seenEdges.has(invKey)) {
          const ek = `${nxtL}|${e.relation}|${fromL}`;
          if (!seenEdges.has(ek)) {
            seenEdges.add(ek);
            treeEdges.push({ from: e.from, relation: e.relation, relation_label: e.relation_label, to: e.to, description: e.description, yuga: e.yuga, source: e.source });
          }
        }
        if (!visited.has(nxtL)) {
          visited.set(nxtL, d + 1);
          nodes.push(e.to);
          if (!by_depth[d + 1]) by_depth[d + 1] = [];
          by_depth[d + 1].push(e.to);
          q.push([nxtL, d + 1]);
        }
      }
    }

    return { root: displayRoot, depth, nodes, edges: treeEdges, by_depth };
  }

  function findConnection(sourceName, targetName, opts = {}) {
    const { maxDepth = 8 } = opts;
    const sKey = String(sourceName || "").trim().toLowerCase();
    const tKey = String(targetName || "").trim().toLowerCase();
    if (!adj.has(sKey) || !adj.has(tKey)) {
      return { found: false, from: sourceName, to: targetName, hops: 0, path: [] };
    }
    if (sKey === tKey) {
      const name = adj.get(sKey)[0].from;
      return { found: true, from: name, to: name, hops: 0, path: [] };
    }
    const q = [[sKey, []]];
    const visited = new Set([sKey]);
    while (q.length > 0) {
      const [cur, path] = q.shift();
      if (path.length >= maxDepth) continue;
      for (const e of adj.get(cur) || []) {
        const nxt = e.to.toLowerCase();
        if (visited.has(nxt)) continue;
        const step = { from: e.from, relation: e.relation, relation_label: e.relation_label, to: e.to, description: e.description, yuga: e.yuga, source: e.source };
        const newPath = [...path, step];
        if (nxt === tKey) {
          const fromName = adj.get(sKey)[0].from;
          const toName = adj.get(tKey)[0].from;
          const narrative = [fromName, ...newPath.map((s) => `[${s.relation_label}] ${s.to}`)].join(" → ");
          return {
            found: true,
            from: fromName,
            to: toName,
            hops: newPath.length,
            path: newPath,
            narrative,
          };
        }
        visited.add(nxt);
        q.push([nxt, newPath]);
      }
    }
    return { found: false, from: sourceName, to: targetName, hops: 0, path: [] };
  }

  function exportTreeMermaid(root, opts = {}) {
    const tree = getFamilyTree(root, opts);
    const lines = ["flowchart TD"];
    const sanitize = (s) => s.replace(/[^A-Za-z0-9]/g, "_");
    for (const e of tree.edges) {
      const label = e.relation_label || e.relation.replace(/_/g, " ");
      lines.push(`    ${sanitize(e.from)}["${e.from}"] -->|"${label}"| ${sanitize(e.to)}["${e.to}"]`);
    }
    return lines.join("\n");
  }

  function treeStats() {
    const nodes = new Set();
    const byRel = {};
    for (const e of edges) {
      nodes.add(e.from);
      nodes.add(e.to);
      byRel[e.relation] = (byRel[e.relation] || 0) + 1;
    }
    return {
      linked_characters: nodes.size,
      total_edges: edges.length,
      relations: sortObjectKeys(byRel),
    };
  }

  function getPrompt(character, opts = {}) {
    const { style = "miniature", action = "" } = opts;
    const rec = typeof character === "string" ? getCharacter(character) : character;
    if (!rec) throw new Error(`Character not found: ${JSON.stringify(character)}`);
    const prefix = STYLE_PREFIXES[style] || STYLE_PREFIXES.miniature;
    const parts = [prefix, rec.visual_description];
    if (String(action).trim()) parts.push(`action: ${String(action).trim()}`);
    parts.push("vertical 9:16 portrait composition, no text, no watermarks");
    return parts.map((p) => p.replace(/^[. ]+|[. ]+$/g, "")).filter(Boolean).join(". ") + ".";
  }

  function getEpisodeBundle(title, script, opts = {}) {
    const { style = "scroll" } = opts;
    const cast = resolveCast(title, script);
    const namesSet = new Set(cast.map((c) => c.name.toLowerCase()));
    const relBetween = [];
    const seenR = new Set();
    for (const c of cast) {
      for (const r of getRelations(c.name)) {
        if (namesSet.has(r.to.toLowerCase())) {
          const rk = `${r.from.toLowerCase()}|${r.relation}|${r.to.toLowerCase()}`;
          if (!seenR.has(rk)) {
            seenR.add(rk);
            relBetween.push({ from: r.from, relation: r.relation, to: r.to, source: r.source });
          }
        }
      }
    }
    const prompts = {};
    const deeds_context = {};
    for (const c of cast) {
      prompts[c.name] = getPrompt(c, { style });
      if (c.deeds.length > 0) deeds_context[c.name] = [...c.deeds];
    }
    return {
      title,
      biome_hint: inferBiomeHint(`${title} ${script}`),
      cast,
      relations_between_cast: relBetween,
      prompts,
      deeds_context,
    };
  }

  return {
    getCharacter,
    listCharacters,
    searchCharacters,
    resolveCast,
    stats,
    getRelations,
    getFamilyTree,
    findConnection,
    exportTreeMermaid,
    treeStats,
    getPrompt,
    getEpisodeBundle,
  };
}

module.exports = { createMythologyLibrary };
