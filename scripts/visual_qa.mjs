#!/usr/bin/env node
/**
 * Automated SVG visual QA contact-sheet generator for Mythopedia.
 * Renders key characters covering all 13 archetypes, 15 headgears, 15 props,
 * and dark/light themes using @resvg/resvg-js, plus SVGO compression stats.
 */

import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const { Resvg } = require("@resvg/resvg-js");
const { optimize } = require("svgo");
const myth = require("../js/index.cjs");

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const OUT_DIR = path.join(ROOT, "tmp");
fs.mkdirSync(OUT_DIR, { recursive: true });

const SAMPLE = [
  { name: "Krishna", facing: 1 },
  { name: "Shiva", facing: 1 },
  { name: "Durga", facing: 1 },
  { name: "Saraswati", facing: 1 },
  { name: "Gajanana", facing: 1 },
  { name: "Hayagriva", facing: 1 },
  { name: "Varaha", facing: 1 },
  { name: "Narasimha", facing: 1 },
  { name: "Ravana", facing: 1 },
  { name: "Hanuman", facing: 1 },
  { name: "Gandhari", facing: 1 },
  { name: "Rama", facing: -1 },
  { name: "Vasuki", facing: 1 },
  { name: "Garuda", facing: 1 },
  { name: "Nandi", facing: 1 },
  { name: "Matsya", facing: 1 },
];

function renderSheet(theme) {
  const isLight = theme === "light";
  const bg = isLight ? "#f3ead6" : "#1b1412";
  const border = isLight ? "#c8b693" : "#3a2a24";
  const label = isLight ? "#2c1e16" : "#f0d9b5";

  const cols = 4;
  const rows = Math.ceil(SAMPLE.length / cols);
  const w = 220;
  const h = 300;
  let cells = "";
  let rawBytes = 0;
  let optBytes = 0;

  SAMPLE.forEach((item, i) => {
    const col = i % cols;
    const row = Math.floor(i / cols);
    const svg = myth.renderCharacterSvg(item.name, {
      width: w,
      height: h - 24,
      background: bg,
      facing: item.facing,
    });
    rawBytes += Buffer.byteLength(svg, "utf8");
    const opt = optimize(svg, { multipass: true, plugins: [{ name: "preset-default", params: { overrides: { cleanupIds: false } } }] });
    optBytes += Buffer.byteLength(opt.data, "utf8");
    const inner = svg.replace(/^<svg[^>]*>/, "").replace(/<\/svg>$/, "");
    const caption = item.facing === -1 ? `${item.name} (L)` : item.name;
    cells += `<g transform="translate(${col * w},${row * h})">
      <rect width="${w}" height="${h}" fill="${bg}" stroke="${border}"/>
      ${inner}
      <text x="${w / 2}" y="${h - 7}" text-anchor="middle" fill="${label}" font-family="sans-serif" font-size="13">${caption}</text>
    </g>`;
  });

  const sheetSvg = `<svg xmlns="http://www.w3.org/2000/svg" width="${cols * w}" height="${rows * h}" viewBox="0 0 ${cols * w} ${rows * h}">${cells}</svg>`;
  const png = new Resvg(sheetSvg).render().asPng();
  const outPath = path.join(OUT_DIR, `visual_qa_${theme}.png`);
  fs.writeFileSync(outPath, png);
  return { outPath, rawBytes, optBytes };
}

const dark = renderSheet("dark");
const light = renderSheet("light");
const durga8 = { ...myth.getCharacter("Durga"), arms: 8 };
const sceneSvg = myth.renderSceneSvg(
  [
    { character: "Rama", facing: 1 },
    { character: durga8, facing: 1, pedestal: "arch" },
    { character: "Hanuman", facing: -1, pedestal: "lotus" },
  ],
  { width: 960, height: 520, background: "#1b1412", title: "Mythopedia Multi-Character Scene" },
);
const sceneOut = path.join(OUT_DIR, "visual_qa_scene.png");
fs.writeFileSync(sceneOut, new Resvg(sceneSvg).render().asPng());
console.log(`Wrote ${dark.outPath}`);
console.log(`Wrote ${light.outPath}`);
console.log(`Wrote ${sceneOut}`);
console.log(`SVGO summary (${SAMPLE.length} sprites): ${dark.rawBytes}B raw -> ${dark.optBytes}B optimized (${((1 - dark.optBytes / dark.rawBytes) * 100).toFixed(1)}% smaller)`);
