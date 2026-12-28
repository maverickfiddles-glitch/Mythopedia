"use strict";

/**
 * Zero-dependency scalable SVG character sprite renderer for Node.js & browsers.
 * Mirrors Mythopedia's 13 structural archetypes with prabhamandala halos,
 * distinct crowns/animal heads, weapons, Vanara tails, Naga hoods & Rakshasa tusks.
 */

function rgb(arr) {
  if (!Array.isArray(arr) || arr.length < 3) return "#c8966a";
  return `rgb(${arr[0]},${arr[1]},${arr[2]})`;
}

function shade(arr, factor) {
  if (!Array.isArray(arr) || arr.length < 3) return "#99704e";
  const c = (v) => Math.max(0, Math.min(255, Math.round(v * factor)));
  return `rgb(${c(arr[0])},${c(arr[1])},${c(arr[2])})`;
}

function escapeXml(s) {
  return String(s || "").replace(/[&<>"']/g, (m) => (
    { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&apos;" }[m]
  ));
}

function drawPropSvg(prop, hx, hy, s) {
  switch (prop) {
    case "trishul":
      return `<g stroke="#e0ae3e" stroke-width="${3.2 * s}" fill="none" stroke-linecap="round">
        <line x1="${hx}" y1="${hy + 90 * s}" x2="${hx}" y2="${hy - 85 * s}" />
        <path d="M ${hx - 16 * s} ${hy - 58 * s} Q ${hx} ${hy - 34 * s} ${hx + 16 * s} ${hy - 58 * s}" />
        <line x1="${hx - 16 * s}" y1="${hy - 58 * s}" x2="${hx - 16 * s}" y2="${hy - 78 * s}" />
        <line x1="${hx + 16 * s}" y1="${hy - 58 * s}" x2="${hx + 16 * s}" y2="${hy - 78 * s}" />
      </g>`;
    case "bow":
      return `<g fill="none" stroke-linecap="round">
        <path d="M ${hx + 10 * s} ${hy - 95 * s} Q ${hx + 52 * s} ${hy} ${hx + 10 * s} ${hy + 95 * s}" stroke="#140d0c" stroke-width="${6 * s}"/>
        <path d="M ${hx + 10 * s} ${hy - 95 * s} Q ${hx + 52 * s} ${hy} ${hx + 10 * s} ${hy + 95 * s}" stroke="#ffe894" stroke-width="${3 * s}"/>
        <line x1="${hx + 10 * s}" y1="${hy - 95 * s}" x2="${hx + 10 * s}" y2="${hy + 95 * s}" stroke="#faf0d6" stroke-width="${1.5 * s}"/>
      </g>`;
    case "mace":
      return `<g>
        <line x1="${hx}" y1="${hy + 42 * s}" x2="${hx}" y2="${hy - 48 * s}" stroke="#a87624" stroke-width="${5 * s}"/>
        <circle cx="${hx}" cy="${hy - 58 * s}" r="${18 * s}" fill="#ffe894" stroke="#140d0c" stroke-width="${2.2 * s}"/>
      </g>`;
    case "sword":
      return `<g>
        <path d="M ${hx} ${hy + 6 * s} Q ${hx + 22 * s} ${hy - 42 * s} ${hx + 16 * s} ${hy - 86 * s}" fill="none" stroke="#140d0c" stroke-width="${7 * s}" stroke-linecap="round"/>
        <path d="M ${hx} ${hy + 6 * s} Q ${hx + 22 * s} ${hy - 42 * s} ${hx + 16 * s} ${hy - 86 * s}" fill="none" stroke="#e4ecf4" stroke-width="${4 * s}" stroke-linecap="round"/>
        <rect x="${hx - 14 * s}" y="${hy + 2 * s}" width="${28 * s}" height="${7 * s}" fill="#e0ae3e" stroke="#140d0c" stroke-width="1.5"/>
      </g>`;
    case "flute":
      return `<line x1="${hx - 62 * s}" y1="${hy - 18 * s}" x2="${hx + 26 * s}" y2="${hy - 10 * s}" stroke="#ffe894" stroke-width="${5 * s}" stroke-linecap="round"/>`;
    case "lotus":
      return `<g>
        <ellipse cx="${hx}" cy="${hy - 8 * s}" rx="${16 * s}" ry="${9 * s}" fill="#ee8098" stroke="#140d0c" stroke-width="1.6"/>
        <polygon points="${hx - 11 * s},${hy - 10 * s} ${hx},${hy - 30 * s} ${hx + 11 * s},${hy - 10 * s}" fill="#fcc2d0" stroke="#140d0c" stroke-width="1.6"/>
      </g>`;
    case "chakra":
      return `<g>
        <circle cx="${hx}" cy="${hy - 26 * s}" r="${26 * s}" fill="rgba(255,224,118,0.28)"/>
        <circle cx="${hx}" cy="${hy - 26 * s}" r="${17 * s}" fill="#ffe894" stroke="#140d0c" stroke-width="2" stroke-dasharray="6 4"/>
      </g>`;
    case "conch":
      return `<g>
        <ellipse cx="${hx}" cy="${hy - 10 * s}" rx="${12 * s}" ry="${15 * s}" fill="#faf0d6" stroke="#140d0c" stroke-width="1.8"/>
        <polygon points="${hx - 5 * s},${hy - 22 * s} ${hx},${hy - 38 * s} ${hx + 5 * s},${hy - 22 * s}" fill="#faf0d6" stroke="#140d0c" stroke-width="1.4"/>
      </g>`;
    case "veena":
      return `<g>
        <line x1="${hx - 24 * s}" y1="${hy + 28 * s}" x2="${hx + 24 * s}" y2="${hy - 48 * s}" stroke="#a87624" stroke-width="${5 * s}"/>
        <circle cx="${hx - 26 * s}" cy="${hy + 30 * s}" r="${14 * s}" fill="#9e4826" stroke="#e0ae3e" stroke-width="2"/>
      </g>`;
    case "scroll":
      return `<rect x="${hx - 14 * s}" y="${hy - 32 * s}" width="${28 * s}" height="${36 * s}" rx="4" fill="#faf0d6" stroke="#140d0c" stroke-width="1.8"/>`;
    case "pot":
      return `<g>
        <circle cx="${hx}" cy="${hy - 8 * s}" r="${15 * s}" fill="#b05630" stroke="#140d0c" stroke-width="1.8"/>
        <rect x="${hx - 7 * s}" y="${hy - 26 * s}" width="${14 * s}" height="${7 * s}" fill="#e0ae3e" stroke="#140d0c" stroke-width="1.4"/>
      </g>`;
    case "staff":
      return `<g>
        <line x1="${hx}" y1="${hy + 90 * s}" x2="${hx}" y2="${hy - 66 * s}" stroke="#7a522a" stroke-width="${4.5 * s}"/>
        <circle cx="${hx}" cy="${hy - 72 * s}" r="${6 * s}" fill="#e0ae3e" stroke="#140d0c" stroke-width="1.4"/>
      </g>`;
    default:
      return "";
  }
}

function renderCharacterSvg(rec, opts = {}) {
  const width = Number(opts.width || 360);
  const height = Number(opts.height || 480);
  const background = opts.background || "transparent";
  const showHalo = opts.halo !== undefined ? Boolean(opts.halo) : (rec.archetype === "deity_cosmic" || rec.race === "Deva" || rec.race === "Devi");

  const skin = rgb(rec.skin);
  const skinSh = shade(rec.skin, 0.82);
  const robe = rgb(rec.robe);
  const robeSh = shade(rec.robe, 0.78);
  const trim = rgb(rec.trim);
  const s = (height / 480) * Math.min(1.15, Math.max(0.82, rec.scale || 1));
  const cx = width / 2;
  const floorY = height - 42 * (height / 480);
  const title = escapeXml(`${rec.name}${rec.name_hi ? ` (${rec.name_hi})` : ""}`);

  const bgRect = background !== "transparent"
    ? `<rect width="${width}" height="${height}" fill="${escapeXml(background)}"/>`
    : "";

  // Non-human specialized SVG silhouettes
  if (rec.archetype === "serpent_naga" || rec.species === "serpent") {
    const body = `<g>
      <ellipse cx="${cx}" cy="${floorY}" rx="${86 * s}" ry="${16 * s}" fill="rgba(12,8,8,0.45)"/>
      <path d="M ${cx - 56 * s} ${floorY - 8 * s} C ${cx - 88 * s} ${floorY - 98 * s}, ${cx + 88 * s} ${floorY - 122 * s}, ${cx + 46 * s} ${floorY - 196 * s} C ${cx + 12 * s} ${floorY - 256 * s}, ${cx - 32 * s} ${floorY - 242 * s}, ${cx} ${floorY - 296 * s}" fill="none" stroke="#140d0c" stroke-width="${38 * s}" stroke-linecap="round"/>
      <path d="M ${cx - 56 * s} ${floorY - 8 * s} C ${cx - 88 * s} ${floorY - 98 * s}, ${cx + 88 * s} ${floorY - 122 * s}, ${cx + 46 * s} ${floorY - 196 * s} C ${cx + 12 * s} ${floorY - 256 * s}, ${cx - 32 * s} ${floorY - 242 * s}, ${cx} ${floorY - 296 * s}" fill="none" stroke="${robe}" stroke-width="${28 * s}" stroke-linecap="round"/>
      <ellipse cx="${cx}" cy="${floorY - 296 * s}" rx="${52 * s}" ry="${42 * s}" fill="${robe}" stroke="#140d0c" stroke-width="3"/>
      <circle cx="${cx}" cy="${floorY - 318 * s}" r="${7 * s}" fill="#ffe894" stroke="#a61c26" stroke-width="2"/>
      <circle cx="${cx - 14 * s}" cy="${floorY - 296 * s}" r="${4 * s}" fill="#ffe894"/>
      <circle cx="${cx + 14 * s}" cy="${floorY - 296 * s}" r="${4 * s}" fill="#ffe894"/>
    </g>`;
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" role="img" aria-label="${title}"><title>${title}</title>${bgRect}${body}</svg>`;
  }

  if (rec.archetype === "beast_bird") {
    const by = floorY - 210 * s;
    const body = `<g>
      <ellipse cx="${cx}" cy="${floorY}" rx="${66 * s}" ry="${12 * s}" fill="rgba(12,8,8,0.4)"/>
      <polygon points="${cx - 10 * s},${by} ${cx - 130 * s},${by - 78 * s} ${cx - 94 * s},${by + 10 * s}" fill="${robeSh}" stroke="#140d0c" stroke-width="2.5"/>
      <polygon points="${cx},${by} ${cx + 30 * s},${by - 94 * s} ${cx - 66 * s},${by - 56 * s} ${cx - 24 * s},${by + 12 * s}" fill="${robe}" stroke="#140d0c" stroke-width="2.5"/>
      <ellipse cx="${cx}" cy="${by}" rx="${54 * s}" ry="${30 * s}" fill="${robe}" stroke="#140d0c" stroke-width="2.5"/>
      <circle cx="${cx + 52 * s}" cy="${by - 28 * s}" r="${22 * s}" fill="${robe}" stroke="#140d0c" stroke-width="2.5"/>
      <polygon points="${cx + 70 * s},${by - 34 * s} ${cx + 98 * s},${by - 22 * s} ${cx + 70 * s},${by - 14 * s}" fill="#ffe894" stroke="#140d0c" stroke-width="2"/>
      <circle cx="${cx + 60 * s}" cy="${by - 32 * s}" r="${3.5 * s}" fill="#140d0c"/>
    </g>`;
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" role="img" aria-label="${title}"><title>${title}</title>${bgRect}${body}</svg>`;
  }

  if (rec.archetype === "beast_animal" || rec.archetype === "aquatic") {
    const by = floorY - 104 * s;
    const isDog = rec.species === "dog";
    const isBull = rec.species === "bull" || rec.species === "buffalo";
    const headExtras = isDog
      ? `<polygon points="${cx + 62 * s},${by - 62 * s} ${cx + 72 * s},${by - 96 * s} ${cx + 82 * s},${by - 64 * s}" fill="${robe}" stroke="#140d0c" stroke-width="2"/>
         <polygon points="${cx + 84 * s},${by - 48 * s} ${cx + 122 * s},${by - 38 * s} ${cx + 116 * s},${by - 24 * s} ${cx + 82 * s},${by - 26 * s}" fill="${robe}" stroke="#140d0c" stroke-width="2"/>
         <line x1="${cx + 56 * s}" y1="${by - 26 * s}" x2="${cx + 86 * s}" y2="${by - 18 * s}" stroke="#e0ae3e" stroke-width="${6 * s}"/>`
      : isBull
        ? `<path d="M ${cx + 68 * s} ${by - 68 * s} Q ${cx + 42 * s} ${by - 106 * s} ${cx + 22 * s} ${by - 78 * s}" fill="none" stroke="#faf0d6" stroke-width="${6 * s}" stroke-linecap="round"/>`
        : "";
    const body = `<g>
      <ellipse cx="${cx}" cy="${floorY}" rx="${94 * s}" ry="${14 * s}" fill="rgba(12,8,8,0.4)"/>
      <rect x="${cx - 58 * s}" y="${by + 16 * s}" width="${16 * s}" height="${floorY - by - 16 * s}" rx="4" fill="${robeSh}" stroke="#140d0c" stroke-width="2"/>
      <rect x="${cx - 34 * s}" y="${by + 16 * s}" width="${16 * s}" height="${floorY - by - 16 * s}" rx="4" fill="${robe}" stroke="#140d0c" stroke-width="2"/>
      <rect x="${cx + 26 * s}" y="${by + 16 * s}" width="${16 * s}" height="${floorY - by - 16 * s}" rx="4" fill="${robeSh}" stroke="#140d0c" stroke-width="2"/>
      <rect x="${cx + 48 * s}" y="${by + 16 * s}" width="${16 * s}" height="${floorY - by - 16 * s}" rx="4" fill="${robe}" stroke="#140d0c" stroke-width="2"/>
      <ellipse cx="${cx}" cy="${by}" rx="${84 * s}" ry="${42 * s}" fill="${robe}" stroke="#140d0c" stroke-width="2.5"/>
      <rect x="${cx - 38 * s}" y="${by - 40 * s}" width="${76 * s}" height="${44 * s}" rx="8" fill="${trim}" stroke="#e0ae3e" stroke-width="2"/>
      <circle cx="${cx + 72 * s}" cy="${by - 44 * s}" r="${26 * s}" fill="${robe}" stroke="#140d0c" stroke-width="2.5"/>
      ${headExtras}
      <circle cx="${cx + 82 * s}" cy="${by - 50 * s}" r="${3.5 * s}" fill="#140d0c"/>
    </g>`;
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" role="img" aria-label="${title}"><title>${title}</title>${bgRect}${body}</svg>`;
  }

  // Humanoid archetypes (deity, monarch, archer, sage, woman, child, asura, vanara, everyday)
  const isMeditate = rec.archetype === "ascetic_sage" && rec.pose === "meditate";
  const cy = isMeditate ? floorY - 52 * s : floorY - 148 * s;
  const ty = cy - 86 * s;
  const headY = ty - 42 * s;
  const headR = rec.archetype === "child_innocent" ? 32 * s : 28 * s;
  const shW = rec.archetype === "asura_giant" ? 56 * s : (rec.is_female ? 34 * s : 42 * s);

  const halo = showHalo
    ? `<circle cx="${cx}" cy="${headY}" r="${68 * s}" fill="rgba(255,224,118,0.16)" stroke="#e0ae3e" stroke-width="${2 * s}" stroke-dasharray="6 5"/>`
    : "";

  const tail = rec.headgear === "vanara"
    ? `<path d="M ${cx - 22 * s} ${cy + 8 * s} Q ${cx - 98 * s} ${cy - 76 * s} ${cx - 64 * s} ${cy - 166 * s}" fill="none" stroke="${skinSh}" stroke-width="${10 * s}" stroke-linecap="round"/>`
    : "";

  const extraArms = rec.arms >= 4
    ? `<g stroke-linecap="round" stroke-linejoin="round">
        <path d="M ${cx - shW * 0.8} ${ty + 18 * s} L ${cx - shW * 1.45} ${ty - 24 * s} L ${cx - shW * 1.7} ${ty - 72 * s}" fill="none" stroke="#140d0c" stroke-width="${16 * s}"/>
        <path d="M ${cx - shW * 0.8} ${ty + 18 * s} L ${cx - shW * 1.45} ${ty - 24 * s} L ${cx - shW * 1.7} ${ty - 72 * s}" fill="none" stroke="${skinSh}" stroke-width="${10 * s}"/>
        ${drawPropSvg("conch", cx - shW * 1.7, ty - 72 * s, s * 0.82)}
        <path d="M ${cx + shW * 0.8} ${ty + 18 * s} L ${cx + shW * 1.45} ${ty - 24 * s} L ${cx + shW * 1.7} ${ty - 72 * s}" fill="none" stroke="#140d0c" stroke-width="${16 * s}"/>
        <path d="M ${cx + shW * 0.8} ${ty + 18 * s} L ${cx + shW * 1.45} ${ty - 24 * s} L ${cx + shW * 1.7} ${ty - 72 * s}" fill="none" stroke="${skinSh}" stroke-width="${10 * s}"/>
        ${drawPropSvg(rec.prop === "chakra" ? "lotus" : "chakra", cx + shW * 1.7, ty - 72 * s, s * 0.82)}
      </g>`
    : "";

  let headgearSvg = "";
  if (rec.headgear === "mukut" || rec.headgear === "ten_crown") {
    headgearSvg = `<g>
      <polygon points="${cx - 30 * s},${headY - 18 * s} ${cx + 30 * s},${headY - 18 * s} ${cx},${headY - 82 * s}" fill="#e0ae3e" stroke="#140d0c" stroke-width="2"/>
      <rect x="${cx - 26 * s}" y="${headY - 30 * s}" width="${52 * s}" height="${12 * s}" fill="#ffe894" stroke="#140d0c" stroke-width="1.6"/>
      <circle cx="${cx}" cy="${headY - 24 * s}" r="${4 * s}" fill="#921c26"/>
    </g>`;
  } else if (rec.headgear === "jata") {
    headgearSvg = `<ellipse cx="${cx}" cy="${headY - 34 * s}" rx="${24 * s}" ry="${20 * s}" fill="#221814" stroke="#a87624" stroke-width="2"/>` +
      (rec.name === "Shiva" ? `<path d="M ${cx + 10 * s} ${headY - 46 * s} A 12 12 0 1 1 ${cx + 10 * s} ${headY - 24 * s}" fill="none" stroke="#faf0d6" stroke-width="${3.5 * s}"/>` : "");
  } else if (rec.headgear === "horns") {
    headgearSvg = `<path d="M ${cx - 18 * s} ${headY - 18 * s} Q ${cx - 48 * s} ${headY - 44 * s} ${cx - 32 * s} ${headY - 78 * s}" fill="none" stroke="#140d0c" stroke-width="${9 * s}" stroke-linecap="round"/>
      <path d="M ${cx - 18 * s} ${headY - 18 * s} Q ${cx - 48 * s} ${headY - 44 * s} ${cx - 32 * s} ${headY - 78 * s}" fill="none" stroke="#ece0c6" stroke-width="${5.5 * s}" stroke-linecap="round"/>
      <path d="M ${cx + 18 * s} ${headY - 18 * s} Q ${cx + 48 * s} ${headY - 44 * s} ${cx + 32 * s} ${headY - 78 * s}" fill="none" stroke="#140d0c" stroke-width="${9 * s}" stroke-linecap="round"/>
      <path d="M ${cx + 18 * s} ${headY - 18 * s} Q ${cx + 48 * s} ${headY - 44 * s} ${cx + 32 * s} ${headY - 78 * s}" fill="none" stroke="#ece0c6" stroke-width="${5.5 * s}" stroke-linecap="round"/>`;
  } else if (rec.headgear === "elephant") {
    headgearSvg = `<ellipse cx="${cx - 34 * s}" cy="${headY}" rx="${18 * s}" ry="${24 * s}" fill="${skin}" stroke="#140d0c" stroke-width="2"/>
      <ellipse cx="${cx + 34 * s}" cy="${headY}" rx="${18 * s}" ry="${24 * s}" fill="${skin}" stroke="#140d0c" stroke-width="2"/>
      <path d="M ${cx} ${headY + 4 * s} Q ${cx + 22 * s} ${headY + 28 * s} ${cx + 30 * s} ${headY + 14 * s}" fill="none" stroke="${skin}" stroke-width="${12 * s}" stroke-linecap="round"/>
      <polygon points="${cx - 24 * s},${headY - 22 * s} ${cx + 24 * s},${headY - 22 * s} ${cx},${headY - 68 * s}" fill="#e0ae3e" stroke="#140d0c" stroke-width="2"/>`;
  } else if (rec.headgear === "lion_mane") {
    headgearSvg = `<circle cx="${cx}" cy="${headY}" r="${40 * s}" fill="#c68026" stroke="#140d0c" stroke-width="2.5" stroke-dasharray="10 4"/>`;
  }

  const lowerSvg = isMeditate
    ? `<ellipse cx="${cx}" cy="${floorY - 22 * s}" rx="${70 * s}" ry="${26 * s}" fill="${robe}" stroke="#140d0c" stroke-width="2.5"/>
       <ellipse cx="${cx}" cy="${floorY - 20 * s}" rx="${48 * s}" ry="${16 * s}" fill="${trim}" stroke="#140d0c" stroke-width="1.5"/>`
    : `<rect x="${cx - 26 * s}" y="${cy + 58 * s}" width="${20 * s}" height="${floorY - cy - 58 * s}" fill="${skinSh}" stroke="#140d0c" stroke-width="1.8"/>
       <rect x="${cx + 6 * s}" y="${cy + 58 * s}" width="${20 * s}" height="${floorY - cy - 58 * s}" fill="${skin}" stroke="#140d0c" stroke-width="1.8"/>
       <polygon points="${cx - shW * 0.9},${cy - 2 * s} ${cx + shW * 0.9},${cy - 2 * s} ${cx + shW * (rec.is_female ? 1.55 : 1.15)},${rec.is_female ? floorY - 2 : cy + 78 * s} ${cx - shW * (rec.is_female ? 1.55 : 1.15)},${rec.is_female ? floorY - 2 : cy + 78 * s}" fill="${robe}" stroke="#140d0c" stroke-width="2.2"/>`;

  const capeSvg = (rec.has_cape || rec.archetype === "deity_cosmic")
    ? `<polygon points="${cx - 20 * s},${ty + 10 * s} ${cx - 88 * s},${cy + 26 * s} ${cx - 72 * s},${floorY - 8 * s} ${cx - 12 * s},${floorY - 8 * s}" fill="${robeSh}" stroke="#140d0c" stroke-width="2"/>`
    : "";

  const frontHandX = cx + shW * 1.45;
  const frontHandY = ty + 20 * s;

  const fangs = rec.archetype === "asura_giant" && rec.expression === "roar"
    ? `<polygon points="${cx - 6 * s},${headY + 12 * s} ${cx - 2 * s},${headY + 20 * s} ${cx + 2 * s},${headY + 12 * s}" fill="#faf0d6"/>`
    : "";

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" role="img" aria-label="${title}">
  <title>${title}</title>
  ${bgRect}
  <ellipse cx="${cx}" cy="${floorY}" rx="${68 * s}" ry="${12 * s}" fill="rgba(12,8,8,0.45)"/>
  ${halo}
  ${capeSvg}
  ${tail}
  ${lowerSvg}
  ${extraArms}
  <polygon points="${cx - shW},${ty + 4 * s} ${cx + shW},${ty + 4 * s} ${cx + shW * 0.72},${cy} ${cx - shW * 0.72},${cy}" fill="${rec.is_female ? trim : skin}" stroke="#140d0c" stroke-width="2.2"/>
  <line x1="${cx - shW * 0.55}" y1="${ty + 8 * s}" x2="${cx + shW * 0.55}" y2="${cy - 8 * s}" stroke="${rec.is_female ? "#ffe894" : trim}" stroke-width="${6 * s}"/>
  <rect x="${cx - shW * 0.85}" y="${cy - 10 * s}" width="${shW * 1.7}" height="${16 * s}" rx="5" fill="#e0ae3e" stroke="#140d0c" stroke-width="1.8"/>
  <path d="M ${cx + shW * 0.78} ${ty + 18 * s} L ${cx + shW * 1.18} ${ty + 42 * s} L ${frontHandX} ${frontHandY}" fill="none" stroke="#140d0c" stroke-width="${16 * s}" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M ${cx + shW * 0.78} ${ty + 18 * s} L ${cx + shW * 1.18} ${ty + 42 * s} L ${frontHandX} ${frontHandY}" fill="none" stroke="${skin}" stroke-width="${10 * s}" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="${cx}" cy="${headY}" r="${headR}" fill="${skin}" stroke="#140d0c" stroke-width="2.4"/>
  <circle cx="${cx + 10 * s}" cy="${headY - 5 * s}" r="${3.2 * s}" fill="#140d0c"/>
  <line x1="${cx + 14 * s}" y1="${headY - 22 * s}" x2="${cx + 14 * s}" y2="${headY - 12 * s}" stroke="#921c26" stroke-width="${2.6 * s}"/>
  ${fangs}
  ${headgearSvg}
  ${drawPropSvg(rec.prop, frontHandX, frontHandY, s)}
</svg>`;
}

module.exports = { renderCharacterSvg };
