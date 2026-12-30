#!/usr/bin/env node
import lib from "./index.mjs";

const [, , cmd, ...args] = process.argv;

function getFlag(name, fallback) {
  const idx = args.indexOf(name);
  if (idx >= 0 && idx + 1 < args.length) return args[idx + 1];
  return fallback;
}

function hasFlag(name) {
  return args.includes(name);
}

function printJson(value) {
  process.stdout.write(JSON.stringify(value, null, 2) + "\n");
}

switch (cmd) {
  case "stats":
    printJson({ ...lib.stats(), tree: lib.treeStats() });
    break;
  case "get": {
    const rec = lib.getCharacter(args[0] || "");
    if (!rec) {
      process.stderr.write(`Not found: ${args[0] || ""}\n`);
      process.exit(1);
    }
    printJson(rec);
    break;
  }
  case "search":
    printJson(
      lib.searchCharacters(args[0] || "", {
        verifiedOnly: hasFlag("--verified-only"),
        limit: Number(getFlag("--limit", "10")),
      }),
    );
    break;
  case "list":
    printJson(
      lib.listCharacters({
        tradition: getFlag("--tradition"),
        yuga: getFlag("--yuga"),
        race: getFlag("--race"),
        realm: getFlag("--realm"),
        archetype: getFlag("--archetype"),
        verifiedOnly: hasFlag("--verified-only"),
        limit: Number(getFlag("--limit", "25")),
      }),
    );
    break;
  case "relations":
    printJson(lib.getRelations(args[0] || "", { relation: getFlag("--relation") }));
    break;
  case "tree": {
    const depth = Number(getFlag("--depth", "2"));
    if (hasFlag("--mermaid")) {
      process.stdout.write(lib.exportTreeMermaid(args[0] || "", { depth }) + "\n");
    } else {
      printJson(lib.getFamilyTree(args[0] || "", { depth }));
    }
    break;
  }
  case "path":
    printJson(lib.findConnection(args[0] || "", args[1] || ""));
    break;
  case "prompt":
    process.stdout.write(
      lib.getPrompt(args[0] || "", {
        style: getFlag("--style", "miniature"),
        action: getFlag("--action", ""),
      }) + "\n",
    );
    break;
  case "bundle":
    printJson(
      lib.getEpisodeBundle(args[0] || "", args[1] || "", {
        style: getFlag("--style", "scroll"),
      }),
    );
    break;
  case "svg":
    process.stdout.write(
      lib.renderCharacterSvg(args[0] || "", {
        width: Number(getFlag("--width", "360")),
        height: Number(getFlag("--height", "480")),
        background: getFlag("--bg", "transparent"),
        facing: getFlag("--facing", "1") === "-1" || getFlag("--facing", "1") === "left" ? -1 : 1,
        pedestal: getFlag("--pedestal", "none"),
      }) + "\n",
    );
    break;
  default:
    process.stdout.write(
      [
        "Usage: mythlib <command> [args]",
        "",
        "Commands:",
        "  stats",
        "  get <name>",
        "  search <query> [--limit N] [--verified-only]",
        "  list [--tradition T] [--yuga Y] [--race R] [--realm L] [--limit N]",
        "  relations <name> [--relation TYPE]",
        "  tree <name> [--depth N] [--mermaid]",
        "  path <from> <to>",
        "  prompt <name> [--style miniature|cinematic|scroll|3d] [--action TEXT]",
        "  bundle <title> <script> [--style STYLE]",
        "  svg <name> [--width N] [--height N] [--bg COLOR] [--facing left|right] [--pedestal none|lotus|arch]",
      ].join("\n") + "\n",
    );
    process.exit(cmd ? 1 : 0);
}
