"use strict";

const data = require("../src/mythology_library/data/mythology_characters.json");
const pkg = require("../package.json");
const { createMythologyLibrary } = require("./core.cjs");
const { renderCharacterSvg: _renderSvg, renderSceneSvg: _renderScene } = require("./svg.cjs");

const lib = createMythologyLibrary(data);
const version = pkg.version;

function renderCharacterSvg(character, opts = {}) {
  const rec = typeof character === "string" ? lib.getCharacter(character) : character;
  if (!rec) throw new Error(`Character not found: ${JSON.stringify(character)}`);
  return _renderSvg(rec, opts);
}

function renderSceneSvg(items = [], opts = {}) {
  const resolved = items.map((item) => {
    const raw = typeof item === "string" ? { character: item } : item;
    const ch = typeof raw.character === "string" ? lib.getCharacter(raw.character) : (raw.character || raw);
    if (!ch || !ch.name) throw new Error(`Character not found in scene: ${JSON.stringify(item)}`);
    return { ...raw, character: ch };
  });
  return _renderScene(resolved, opts);
}

module.exports = {
  ...lib,
  version,
  renderCharacterSvg,
  renderSceneSvg,
  createMythologyLibrary,
  rawCatalog: data,
};
