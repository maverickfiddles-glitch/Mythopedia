import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { createRequire } from "node:module";
import test from "node:test";
import { fileURLToPath } from "node:url";

import * as esm from "./index.mjs";

const require = createRequire(import.meta.url);
const cjs = require("./index.cjs");

test("ESM and CJS expose identical stats and exact sources", () => {
  const st = esm.stats();
  assert.ok(st.total >= 1850);
  assert.ok(st.scripture_verified >= 165);
  assert.ok(st.with_deeds >= 145);
  assert.ok(st.with_devanagari >= 280);
  assert.equal(Object.keys(st.archetypes).length, 13);
  assert.equal(Object.keys(st.traditions).length, 12);
  assert.deepEqual(cjs.stats(), st);
  assert.equal(esm.getCharacter("Vasiṣṭha").name, "Vasishtha");

  for (const nm of ["Krishna", "Rama", "Shiva", "Mahadev", "Vishnu", "Sita", "Hanuman", "Durga", "Gaja Lakshmi", "Tripura Sundari", "Adi Shankara", "Venkateswara", "Meenakshi", "Annapurna", "Mushika", "Panasa", "Kevat"]) {
    assert.ok(esm.getCharacter(nm), `Missing core figure: ${nm}`);
  }
  assert.ok(Object.keys(st.yugas).length >= 5);
  assert.ok(Object.keys(st.races).length >= 15);
  assert.ok(esm.listCharacters({ yuga: "Treta Yuga", race: "Vanara" }).length >= 15);
  const vikarna = esm.getCharacter("Vikarna");
  assert.equal(vikarna.yuga, "Dvapara Yuga");
  assert.equal(vikarna.appearance_source, "race_fallback");
  assert.doesNotMatch(vikarna.visual_description.toLowerCase(), /headgear,/);
  const pindaraka = esm.getCharacter("Pindaraka");
  assert.equal(pindaraka.race, "Naga");
  assert.match(pindaraka.visual_description.toLowerCase(), /serpent/);

  assert.match(esm.getCharacter("Thirumoolar").source, /Periya Puranam/);
  assert.match(esm.getCharacter("Vikarna").source, /Sambhava Parva/);
  assert.match(esm.getCharacter("Abhramu").source, /Matanga Lila/);
});

test("alias and Devanagari lookup plus resolveCast", () => {
  assert.equal(esm.getCharacter("Ghosa").name, "Ghosha");
  assert.equal(esm.getCharacter("घोषा").name, "Ghosha");
  assert.equal(esm.getCharacter("Parshuram").name, "Parashurama");

  const cast = esm.resolveCast("हयग्रीव और वराह", "हयग्रीव ने वेदों को बचाया।");
  assert.deepEqual(
    cast.map((c) => c.name),
    ["Hayagriva", "Varaha"],
  );

  // Place stubs (Vaikuntha) and vahana beasts (Nandi) are filtered out by default
  assert.deepEqual(esm.resolveCast("Vishnu in Vaikuntha", "Vishnu rests in Vaikuntha.").map((c) => c.name), ["Vishnu"]);
  assert.deepEqual(esm.resolveCast("Shiva and Nandi", "Shiva rode with Nandi.").map((c) => c.name), ["Shiva"]);
  assert.deepEqual(esm.resolveCast("Shiva and Nandi", "Shiva rode with Nandi.", "", { includeMounts: true }).map((c) => c.name), ["Shiva", "Nandi"]);
  assert.equal(esm.getCharacter("Vaikuntha").entity_type, "place");
  assert.equal(esm.getCharacter("Nandi").entity_type, "vahana_beast");
  assert.equal(esm.getCharacter("Matsya").entity_type, "character");
  assert.equal(esm.getCharacter("Mushika").species, "mouse");
  assert.equal(esm.getCharacter("Sarama Dog").species, "dog");
  assert.equal(esm.getCharacter("Sarama").species, "human");
  assert.equal(esm.getCharacter("Meghnad").name, "Indrajit");
  assert.equal(esm.getCharacter("Kaushalya").name, "Kausalya");
  assert.equal(esm.getCharacter("Tulsi").name, "Tulasi");
  assert.equal(esm.getCharacter("Bhumi").name, "Bhudevi");
  assert.equal(esm.getCharacter("Maya").name, "Mayasura");
  assert.equal(esm.getCharacter("Sheshanaga").name, "Shesha");
  assert.equal(esm.version, require("../package.json").version);
  assert.equal(cjs.version, require("../package.json").version);
  assert.equal(esm.getCharacter("Ganesha").name, "Gajanana");
  assert.equal(esm.getCharacter("Ushanas").name, "Shukracharya");
});

test("relationship tree, shortest paths, and Mermaid export", () => {
  const ts = esm.treeStats();
  assert.ok(ts.total_edges >= 540);
  assert.ok(ts.linked_characters >= 500);

  const conn = esm.findConnection("Abhimanyu", "Krishna");
  assert.equal(conn.hops, 2);
  assert.match(conn.narrative, /Abhimanyu/);
  assert.ok(conn.path[0].description && conn.path[0].relation_label);
  const hanRels = esm.getRelations("Hanuman").filter((r) => r.to === "Rama");
  assert.ok(hanRels.length > 0 && /Sanjivani/.test(hanRels[0].description));
  assert.equal(esm.findConnection("Mahabali", "Kashyapa").hops, 2);
  assert.equal(esm.findConnection("Jalasandha", "Gandhari").hops, 2);
  assert.equal(esm.findConnection("Abhramu", "Indra").hops, 2);

  const mermaid = esm.exportTreeMermaid("Shiva", { depth: 1 });
  assert.match(mermaid, /^flowchart TD/);
  assert.match(mermaid, /Shiva/);
});

test("reel helpers: getPrompt and getEpisodeBundle", () => {
  const pr = esm.getPrompt("Hayagriva", {
    style: "cinematic",
    action: "rescuing the sacred Vedas",
  });
  assert.match(pr.toLowerCase(), /horse-headed/);
  assert.match(pr.toLowerCase(), /rescuing the sacred vedas/);
  assert.match(pr, /9:16/);

  const mark = esm.getCharacter("Markandeya");
  assert.ok(mark && mark.verified_iconography === "scripture_verified");
  const urv = esm.getCharacter("Urvashi");
  assert.ok(urv && urv.name_iast === "Urvaśī");
  assert.equal(esm.getCharacter("Pindaraka").fallback_description.toLowerCase().includes("serpent"), true);

  const kr = esm.getCharacter("Krishna");
  assert.ok(kr.weapons.includes("Sudarshana Chakra"));
  assert.ok(kr.festivals.includes("Janmashtami"));
  assert.match(kr.reference_url, /^https:\/\//);

  const bundle = esm.getEpisodeBundle(
    "Mahabali & Vamana",
    "King Mahabali welcomed the short Brahmin boy Vamana inside his courtyard.",
  );
  assert.deepEqual(
    bundle.cast.map((c) => c.name),
    ["Mahabali", "Vamana"],
  );
  assert.equal(bundle.biome_hint, "royal_courtyard");
  assert.ok(bundle.relations_between_cast.length > 0);
  assert.ok(bundle.prompts.Mahabali && bundle.prompts.Vamana);
});

test("CLI runs stats and prompt cleanly", () => {
  const cli = fileURLToPath(new URL("./cli.mjs", import.meta.url));
  const statsOut = JSON.parse(execFileSync(process.execPath, [cli, "stats"], { encoding: "utf8" }));
  assert.ok(statsOut.total >= 1850);
  assert.ok(statsOut.tree.total_edges >= 490);

  const svg = esm.renderCharacterSvg("Vishnu", { width: 320, height: 420 });
  assert.match(svg, /^<svg xmlns=/);
  assert.match(svg, /Vishnu/);
  assert.match(svg, /<linearGradient /);
  const nagaSvg = esm.renderCharacterSvg("Vasuki");
  assert.match(nagaSvg, /<svg /);
  assert.notEqual(svg.match(/id="mp\d+-gold"/)?.[0], nagaSvg.match(/id="mp\d+-gold"/)?.[0]);
  const dogSvg = esm.renderCharacterSvg("Shyama Dog");
  assert.match(dogSvg, /<svg /);
  const matsyaSvg = esm.renderCharacterSvg("Matsya");
  assert.match(matsyaSvg, /data-archetype="aquatic"/);
  assert.match(matsyaSvg, /data-part="rig"/);
  const gandhariSvg = esm.renderCharacterSvg("Gandhari");
  assert.match(gandhariSvg, /data-headgear="blindfold"/);
  assert.match(gandhariSvg, /data-part="face"/);
  const narasimhaSvg = esm.renderCharacterSvg("Narasimha");
  assert.match(narasimhaSvg, /data-headgear="lion_mane"/);
  assert.match(narasimhaSvg, /data-part="head"/);
  const ramaLeft = esm.renderCharacterSvg("Rama", { facing: -1 });
  assert.match(ramaLeft, /data-facing="-1"/);
  assert.match(ramaLeft, /scale\(-1 1\)/);
  const durgaPed = esm.renderCharacterSvg("Durga", { pedestal: "arch" });
  assert.match(durgaPed, /data-part="pedestal"/);

  const svgCli = execFileSync(process.execPath, [cli, "svg", "Rama", "--facing", "left", "--pedestal", "lotus"], { encoding: "utf8" });
  assert.match(svgCli, /^<svg /);
  assert.match(svgCli, /data-facing="-1"/);
  assert.match(svgCli, /data-part="pedestal"/);

  const durga8 = esm.renderCharacterSvg({ ...esm.getCharacter("Durga"), arms: 8 }, { pedestal: "arch" });
  assert.match(durga8, /data-part="arms-back"/);
  assert.match(durga8, /data-part="pedestal"/);
  assert.match(durga8, /data-part="head" data-pivot="/);
  assert.match(durga8, /data-part="arm-right" data-pivot="/);

  const scene = esm.renderSceneSvg(
    [{ character: "Rama", facing: 1 }, { character: "Hanuman", facing: -1, pedestal: "lotus" }],
    { width: 800, height: 500, title: "Rama & Hanuman" },
  );
  assert.match(scene, /^<svg xmlns=/);
  assert.match(scene, /Rama &amp; Hanuman/);
  assert.match(scene, /data-facing="-1"/);

  const promptOut = execFileSync(process.execPath, [cli, "prompt", "Varaha", "--style", "scroll"], {
    encoding: "utf8",
  });
  assert.match(promptOut.toLowerCase(), /boar-headed/);
});
