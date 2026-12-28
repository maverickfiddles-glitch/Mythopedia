"use strict";

const data = require("../src/mythology_library/data/mythology_characters.json");
const { createMythologyLibrary } = require("./core.cjs");
const { renderCharacterSvg: _renderSvg } = require("./svg.cjs");

const lib = createMythologyLibrary(data);

function renderCharacterSvg(character, opts = {}) {
  const rec = typeof character === "string" ? lib.getCharacter(character) : character;
  if (!rec) throw new Error(`Character not found: ${JSON.stringify(character)}`);
  return _renderSvg(rec, opts);
}

module.exports = {
  ...lib,
  renderCharacterSvg,
  createMythologyLibrary,
  rawCatalog: data,
};
