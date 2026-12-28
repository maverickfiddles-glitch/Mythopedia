"use strict";

const data = require("../src/mythology_library/data/mythology_characters.json");
const { createMythologyLibrary } = require("./core.cjs");

const lib = createMythologyLibrary(data);

module.exports = {
  ...lib,
  createMythologyLibrary,
  rawCatalog: data,
};
