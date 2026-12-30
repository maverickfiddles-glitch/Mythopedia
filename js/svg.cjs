"use strict";

/**
 * Zero-dependency scalable SVG character sprite renderer for Node.js & browsers.
 * Renders Mythopedia's 13 structural archetypes in an illuminated Indian miniature
 * vector style with gradients, anatomical silhouettes, prabhamandala halos,
 * all 15 headgears, all 15 props, 6 hair styles, 7 facial traits, and 8 expressions.
 */

let _svgUid = 0;

function clampByte(n) {
  return Math.max(0, Math.min(255, Math.round(n)));
}

function rgb(arr, fallback = [200, 150, 106]) {
  const src = Array.isArray(arr) && arr.length >= 3 ? arr : fallback;
  return `rgb(${clampByte(src[0])},${clampByte(src[1])},${clampByte(src[2])})`;
}

function shade(arr, factor, fallback = [200, 150, 106]) {
  const src = Array.isArray(arr) && arr.length >= 3 ? arr : fallback;
  return `rgb(${clampByte(src[0] * factor)},${clampByte(src[1] * factor)},${clampByte(src[2] * factor)})`;
}

function tint(arr, amt = 0.25, fallback = [200, 150, 106]) {
  const src = Array.isArray(arr) && arr.length >= 3 ? arr : fallback;
  return `rgb(${clampByte(src[0] + (255 - src[0]) * amt)},${clampByte(src[1] + (255 - src[1]) * amt)},${clampByte(src[2] + (255 - src[2]) * amt)})`;
}

function escapeXml(s) {
  return String(s || "").replace(/[&<>"']/g, (m) => (
    { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&apos;" }[m]
  ));
}

function f(n) {
  return Number(n).toFixed(2).replace(/\.00$/, "");
}

function drawPropSvg(prop, hx, hy, s, uid, facing = 1) {
  const ink = "#180f0d";
  const goldG = `url(#${uid}-gold)`;
  const sw = (n) => f(Math.max(1.2, n * s));
  switch (prop) {
    case "trishul":
      return `<g stroke-linecap="round" stroke-linejoin="round">
        <line x1="${f(hx)}" y1="${f(hy + 96 * s)}" x2="${f(hx)}" y2="${f(hy - 86 * s)}" stroke="${ink}" stroke-width="${sw(5.8)}"/>
        <line x1="${f(hx)}" y1="${f(hy + 96 * s)}" x2="${f(hx)}" y2="${f(hy - 86 * s)}" stroke="${goldG}" stroke-width="${sw(3.4)}"/>
        <path d="M ${f(hx - 17 * s)} ${f(hy - 78 * s)} L ${f(hx - 17 * s)} ${f(hy - 56 * s)} Q ${f(hx)} ${f(hy - 36 * s)} ${f(hx + 17 * s)} ${f(hy - 56 * s)} L ${f(hx + 17 * s)} ${f(hy - 78 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(5.4)}"/>
        <path d="M ${f(hx - 17 * s)} ${f(hy - 78 * s)} L ${f(hx - 17 * s)} ${f(hy - 56 * s)} Q ${f(hx)} ${f(hy - 36 * s)} ${f(hx + 17 * s)} ${f(hy - 56 * s)} L ${f(hx + 17 * s)} ${f(hy - 78 * s)}" fill="none" stroke="${goldG}" stroke-width="${sw(3.2)}"/>
        <polygon points="${f(hx)},${f(hy - 98 * s)} ${f(hx - 4.5 * s)},${f(hy - 82 * s)} ${f(hx + 4.5 * s)},${f(hy - 82 * s)}" fill="${goldG}" stroke="${ink}" stroke-width="${sw(1.3)}"/>
        <polygon points="${f(hx - 17 * s)},${f(hy - 88 * s)} ${f(hx - 21 * s)},${f(hy - 74 * s)} ${f(hx - 13 * s)},${f(hy - 74 * s)}" fill="${goldG}" stroke="${ink}" stroke-width="${sw(1.1)}"/>
        <polygon points="${f(hx + 17 * s)},${f(hy - 88 * s)} ${f(hx + 13 * s)},${f(hy - 74 * s)} ${f(hx + 21 * s)},${f(hy - 74 * s)}" fill="${goldG}" stroke="${ink}" stroke-width="${sw(1.1)}"/>
        <polygon points="${f(hx - 11 * s)},${f(hy - 28 * s)} ${f(hx + 11 * s)},${f(hy - 20 * s)} ${f(hx + 11 * s)},${f(hy - 28 * s)} ${f(hx - 11 * s)},${f(hy - 20 * s)}" fill="#b63832" stroke="${ink}" stroke-width="${sw(1.2)}"/>
      </g>`;
    case "bow":
      return `<g fill="none" stroke-linecap="round" stroke-linejoin="round">
        <path d="M ${f(hx - 4 * s)} ${f(hy - 92 * s)} C ${f(hx + 34 * s)} ${f(hy - 56 * s)}, ${f(hx + 44 * s)} ${f(hy - 18 * s)}, ${f(hx + 24 * s)} ${f(hy)} C ${f(hx + 44 * s)} ${f(hy + 18 * s)}, ${f(hx + 34 * s)} ${f(hy + 56 * s)}, ${f(hx - 4 * s)} ${f(hy + 92 * s)}" stroke="${ink}" stroke-width="${sw(6.5)}"/>
        <path d="M ${f(hx - 4 * s)} ${f(hy - 92 * s)} C ${f(hx + 34 * s)} ${f(hy - 56 * s)}, ${f(hx + 44 * s)} ${f(hy - 18 * s)}, ${f(hx + 24 * s)} ${f(hy)} C ${f(hx + 44 * s)} ${f(hy + 18 * s)}, ${f(hx + 34 * s)} ${f(hy + 56 * s)}, ${f(hx - 4 * s)} ${f(hy + 92 * s)}" stroke="${goldG}" stroke-width="${sw(3.6)}"/>
        <line x1="${f(hx - 4 * s)}" y1="${f(hy - 91 * s)}" x2="${f(hx - 4 * s)}" y2="${f(hy + 91 * s)}" stroke="#faf0d6" stroke-width="${sw(1.4)}"/>
        <line x1="${f(hx - 14 * s)}" y1="${f(hy + 2 * s)}" x2="${f(hx + 52 * s)}" y2="${f(hy - 16 * s)}" stroke="#ffe894" stroke-width="${sw(2.2)}"/>
        <polygon points="${f(hx + 58 * s)},${f(hy - 18 * s)} ${f(hx + 46 * s)},${f(hy - 22 * s)} ${f(hx + 48 * s)},${f(hy - 11 * s)}" fill="#faf0d6" stroke="${ink}" stroke-width="${sw(1.1)}"/>
      </g>`;
    case "mace":
      return `<g stroke-linecap="round">
        <line x1="${f(hx)}" y1="${f(hy + 50 * s)}" x2="${f(hx)}" y2="${f(hy - 48 * s)}" stroke="${ink}" stroke-width="${sw(7.2)}"/>
        <line x1="${f(hx)}" y1="${f(hy + 50 * s)}" x2="${f(hx)}" y2="${f(hy - 48 * s)}" stroke="#b87e28" stroke-width="${sw(4.2)}"/>
        <ellipse cx="${f(hx)}" cy="${f(hy - 62 * s)}" rx="${f(19 * s)}" ry="${f(22 * s)}" fill="${goldG}" stroke="${ink}" stroke-width="${sw(2.1)}"/>
        <line x1="${f(hx - 11 * s)}" y1="${f(hy - 78 * s)}" x2="${f(hx - 11 * s)}" y2="${f(hy - 46 * s)}" stroke="#9a6816" stroke-width="${sw(1.6)}"/>
        <line x1="${f(hx)}" y1="${f(hy - 83 * s)}" x2="${f(hx)}" y2="${f(hy - 41 * s)}" stroke="#fff4bc" stroke-width="${sw(1.8)}"/>
        <line x1="${f(hx + 11 * s)}" y1="${f(hy - 78 * s)}" x2="${f(hx + 11 * s)}" y2="${f(hy - 46 * s)}" stroke="#9a6816" stroke-width="${sw(1.6)}"/>
        <polygon points="${f(hx)},${f(hy - 95 * s)} ${f(hx - 5 * s)},${f(hy - 82 * s)} ${f(hx + 5 * s)},${f(hy - 82 * s)}" fill="${goldG}" stroke="${ink}" stroke-width="${sw(1.2)}"/>
      </g>`;
    case "sword":
      return `<g stroke-linecap="round" stroke-linejoin="round">
        <path d="M ${f(hx)} ${f(hy + 6 * s)} Q ${f(hx + 24 * s)} ${f(hy - 40 * s)} ${f(hx + 15 * s)} ${f(hy - 92 * s)} Q ${f(hx + 6 * s)} ${f(hy - 46 * s)} ${f(hx - 6 * s)} ${f(hy + 4 * s)} Z" fill="#e6eef7" stroke="${ink}" stroke-width="${sw(1.8)}"/>
        <path d="M ${f(hx + 1 * s)} ${f(hy - 4 * s)} Q ${f(hx + 16 * s)} ${f(hy - 44 * s)} ${f(hx + 13 * s)} ${f(hy - 82 * s)}" fill="none" stroke="#ffffff" stroke-width="${sw(1.3)}" opacity="0.75"/>
        <rect x="${f(hx - 16 * s)}" y="${f(hy + 1 * s)}" width="${f(30 * s)}" height="${f(6.5 * s)}" rx="${f(3 * s)}" fill="${goldG}" stroke="${ink}" stroke-width="${sw(1.5)}"/>
        <line x1="${f(hx - 2 * s)}" y1="${f(hy + 7 * s)}" x2="${f(hx - 2 * s)}" y2="${f(hy + 22 * s)}" stroke="${goldG}" stroke-width="${sw(4.5)}"/>
      </g>`;
    case "flute":
      return `<g stroke-linecap="round">
        <line x1="${f(hx - 64 * s)}" y1="${f(hy - 18 * s)}" x2="${f(hx + 26 * s)}" y2="${f(hy - 9 * s)}" stroke="${ink}" stroke-width="${sw(7.4)}"/>
        <line x1="${f(hx - 64 * s)}" y1="${f(hy - 18 * s)}" x2="${f(hx + 26 * s)}" y2="${f(hy - 9 * s)}" stroke="${goldG}" stroke-width="${sw(4.6)}"/>
        <circle cx="${f(hx - 38 * s)}" cy="${f(hy - 15.5 * s)}" r="${f(1.5 * s)}" fill="${ink}"/>
        <circle cx="${f(hx - 26 * s)}" cy="${f(hy - 14.3 * s)}" r="${f(1.5 * s)}" fill="${ink}"/>
        <circle cx="${f(hx - 14 * s)}" cy="${f(hy - 13.1 * s)}" r="${f(1.5 * s)}" fill="${ink}"/>
        <path d="M ${f(hx - 62 * s)} ${f(hy - 16 * s)} Q ${f(hx - 68 * s)} ${f(hy - 2 * s)} ${f(hx - 62 * s)} ${f(hy + 6 * s)}" fill="none" stroke="#c83846" stroke-width="${sw(2.2)}"/>
      </g>`;
    case "lotus":
      return `<g stroke="${ink}" stroke-width="${sw(1.4)}" stroke-linejoin="round">
        <path d="M ${f(hx)} ${f(hy - 2 * s)} Q ${f(hx - 22 * s)} ${f(hy - 10 * s)} ${f(hx - 18 * s)} ${f(hy - 24 * s)} Q ${f(hx - 6 * s)} ${f(hy - 18 * s)} ${f(hx)} ${f(hy - 2 * s)} Z" fill="#e66b88"/>
        <path d="M ${f(hx)} ${f(hy - 2 * s)} Q ${f(hx + 22 * s)} ${f(hy - 10 * s)} ${f(hx + 18 * s)} ${f(hy - 24 * s)} Q ${f(hx + 6 * s)} ${f(hy - 18 * s)} ${f(hx)} ${f(hy - 2 * s)} Z" fill="#e66b88"/>
        <path d="M ${f(hx)} ${f(hy - 1 * s)} Q ${f(hx - 12 * s)} ${f(hy - 18 * s)} ${f(hx)} ${f(hy - 34 * s)} Q ${f(hx + 12 * s)} ${f(hy - 18 * s)} ${f(hx)} ${f(hy - 1 * s)} Z" fill="#fbc0cf"/>
        <ellipse cx="${f(hx)}" cy="${f(hy)}" rx="${f(10 * s)}" ry="${f(3.5 * s)}" fill="#4e9e5c"/>
      </g>`;
    case "chakra": {
      const cy = hy - 26 * s;
      const r = 19 * s;
      let spokes = "";
      for (let i = 0; i < 8; i++) {
        const a = (i * Math.PI) / 4;
        const x1 = hx + Math.cos(a) * r * 1.18;
        const y1 = cy + Math.sin(a) * r * 1.18;
        spokes += `<line x1="${f(hx)}" y1="${f(cy)}" x2="${f(x1)}" y2="${f(y1)}" stroke="${goldG}" stroke-width="${sw(2)}"/>`;
      }
      return `<g>
        <circle cx="${f(hx)}" cy="${f(cy)}" r="${f(28 * s)}" fill="url(#${uid}-aura)"/>
        ${spokes}
        <circle cx="${f(hx)}" cy="${f(cy)}" r="${f(r)}" fill="none" stroke="${ink}" stroke-width="${sw(4.2)}"/>
        <circle cx="${f(hx)}" cy="${f(cy)}" r="${f(r)}" fill="none" stroke="${goldG}" stroke-width="${sw(2.6)}"/>
        <circle cx="${f(hx)}" cy="${f(cy)}" r="${f(5.5 * s)}" fill="#fff2b2" stroke="${ink}" stroke-width="${sw(1.4)}"/>
      </g>`;
    }
    case "conch":
      return `<g stroke="${ink}" stroke-width="${sw(1.6)}" stroke-linejoin="round">
        <path d="M ${f(hx)} ${f(hy - 36 * s)} C ${f(hx + 14 * s)} ${f(hy - 22 * s)}, ${f(hx + 14 * s)} ${f(hy + 4 * s)}, ${f(hx)} ${f(hy + 10 * s)} C ${f(hx - 14 * s)} ${f(hy + 4 * s)}, ${f(hx - 14 * s)} ${f(hy - 22 * s)}, ${f(hx)} ${f(hy - 36 * s)} Z" fill="#fcf3dc"/>
        <path d="M ${f(hx - 9 * s)} ${f(hy - 14 * s)} Q ${f(hx)} ${f(hy - 8 * s)} ${f(hx + 9 * s)} ${f(hy - 14 * s)}" fill="none" stroke="#c89e4c" stroke-width="${sw(1.4)}"/>
        <path d="M ${f(hx - 10 * s)} ${f(hy - 4 * s)} Q ${f(hx)} ${f(hy + 2 * s)} ${f(hx + 10 * s)} ${f(hy - 4 * s)}" fill="none" stroke="#c89e4c" stroke-width="${sw(1.4)}"/>
      </g>`;
    case "veena":
      return `<g stroke-linecap="round">
        <line x1="${f(hx - 28 * s)}" y1="${f(hy + 30 * s)}" x2="${f(hx + 24 * s)}" y2="${f(hy - 56 * s)}" stroke="${ink}" stroke-width="${sw(7.5)}"/>
        <line x1="${f(hx - 28 * s)}" y1="${f(hy + 30 * s)}" x2="${f(hx + 24 * s)}" y2="${f(hy - 56 * s)}" stroke="#b87e28" stroke-width="${sw(4.5)}"/>
        <circle cx="${f(hx - 30 * s)}" cy="${f(hy + 32 * s)}" r="${f(16 * s)}" fill="#9c4222" stroke="${goldG}" stroke-width="${sw(2.2)}"/>
        <circle cx="${f(hx + 20 * s)}" cy="${f(hy - 48 * s)}" r="${f(9 * s)}" fill="#9c4222" stroke="${goldG}" stroke-width="${sw(1.8)}"/>
        <path d="M ${f(hx + 22 * s)} ${f(hy - 56 * s)} Q ${f(hx + 34 * s)} ${f(hy - 66 * s)} ${f(hx + 28 * s)} ${f(hy - 50 * s)}" fill="none" stroke="${goldG}" stroke-width="${sw(2.4)}"/>
      </g>`;
    case "scroll":
      return `<g stroke="${ink}" stroke-width="${sw(1.6)}">
        <rect x="${f(hx - 15 * s)}" y="${f(hy - 32 * s)}" width="${f(30 * s)}" height="${f(36 * s)}" rx="${f(4 * s)}" fill="#faf0d6"/>
        <rect x="${f(hx - 17 * s)}" y="${f(hy - 34 * s)}" width="${f(34 * s)}" height="${f(6 * s)}" rx="${f(3 * s)}" fill="${goldG}"/>
        <rect x="${f(hx - 17 * s)}" y="${f(hy + 1 * s)}" width="${f(34 * s)}" height="${f(6 * s)}" rx="${f(3 * s)}" fill="${goldG}"/>
        <line x1="${f(hx - 9 * s)}" y1="${f(hy - 21 * s)}" x2="${f(hx + 9 * s)}" y2="${f(hy - 21 * s)}" stroke="#9c6e3b" stroke-width="${sw(1.4)}"/>
        <line x1="${f(hx - 9 * s)}" y1="${f(hy - 14 * s)}" x2="${f(hx + 9 * s)}" y2="${f(hy - 14 * s)}" stroke="#9c6e3b" stroke-width="${sw(1.4)}"/>
        <line x1="${f(hx - 9 * s)}" y1="${f(hy - 7 * s)}" x2="${f(hx + 5 * s)}" y2="${f(hy - 7 * s)}" stroke="#9c6e3b" stroke-width="${sw(1.4)}"/>
      </g>`;
    case "pot":
      return `<g stroke="${ink}" stroke-width="${sw(1.6)}">
        <path d="M ${f(hx - 9 * s)} ${f(hy - 24 * s)} Q ${f(hx - 18 * s)} ${f(hy - 8 * s)} ${f(hx - 12 * s)} ${f(hy + 4 * s)} Q ${f(hx)} ${f(hy + 11 * s)} ${f(hx + 12 * s)} ${f(hy + 4 * s)} Q ${f(hx + 18 * s)} ${f(hy - 8 * s)} ${f(hx + 9 * s)} ${f(hy - 24 * s)} Z" fill="#b85c32"/>
        <rect x="${f(hx - 8 * s)}" y="${f(hy - 30 * s)}" width="${f(16 * s)}" height="${f(6 * s)}" rx="${f(2 * s)}" fill="${goldG}"/>
      </g>`;
    case "staff":
      return `<g stroke-linecap="round">
        <line x1="${f(hx)}" y1="${f(hy + 96 * s)}" x2="${f(hx)}" y2="${f(hy - 72 * s)}" stroke="${ink}" stroke-width="${sw(6.5)}"/>
        <line x1="${f(hx)}" y1="${f(hy + 96 * s)}" x2="${f(hx)}" y2="${f(hy - 72 * s)}" stroke="#7a4e26" stroke-width="${sw(3.8)}"/>
        <circle cx="${f(hx)}" cy="${f(hy - 76 * s)}" r="${f(6.5 * s)}" fill="${goldG}" stroke="${ink}" stroke-width="${sw(1.4)}"/>
      </g>`;
    case "lantern":
      return `<g>
        <circle cx="${f(hx)}" cy="${f(hy - 8 * s)}" r="${f(26 * s)}" fill="url(#${uid}-aura)"/>
        <line x1="${f(hx)}" y1="${f(hy - 28 * s)}" x2="${f(hx)}" y2="${f(hy - 18 * s)}" stroke="${goldG}" stroke-width="${sw(2)}"/>
        <rect x="${f(hx - 9 * s)}" y="${f(hy - 18 * s)}" width="${f(18 * s)}" height="${f(22 * s)}" rx="${f(5 * s)}" fill="#ffe894" stroke="${ink}" stroke-width="${sw(1.6)}"/>
        <path d="M ${f(hx)} ${f(hy - 13 * s)} Q ${f(hx + 5 * s)} ${f(hy - 6 * s)} ${f(hx)} ${f(hy - 1 * s)} Q ${f(hx - 5 * s)} ${f(hy - 6 * s)} ${f(hx)} ${f(hy - 13 * s)} Z" fill="#f07828"/>
      </g>`;
    case "dove":
      return `<g stroke="${ink}" stroke-width="${sw(1.4)}" stroke-linejoin="round">
        <ellipse cx="${f(hx)}" cy="${f(hy - 18 * s)}" rx="${f(13 * s)}" ry="${f(8 * s)}" fill="#faf0d6"/>
        <path d="M ${f(hx - 5 * s)} ${f(hy - 20 * s)} Q ${f(hx - 22 * s)} ${f(hy - 38 * s)} ${f(hx - 4 * s)} ${f(hy - 26 * s)} Z" fill="#ffffff"/>
        <polygon points="${f(hx + 11 * s)},${f(hy - 20 * s)} ${f(hx + 19 * s)},${f(hy - 18 * s)} ${f(hx + 11 * s)},${f(hy - 15 * s)}" fill="${goldG}"/>
      </g>`;
    case "vajra":
      return `<g stroke="${ink}" stroke-width="${sw(1.6)}" stroke-linejoin="round">
        <rect x="${f(hx - 4 * s)}" y="${f(hy - 22 * s)}" width="${f(8 * s)}" height="${f(34 * s)}" rx="${f(3 * s)}" fill="${goldG}"/>
        <polygon points="${f(hx)},${f(hy - 56 * s)} ${f(hx - 12 * s)},${f(hy - 22 * s)} ${f(hx + 12 * s)},${f(hy - 22 * s)}" fill="#ffe894"/>
        <polygon points="${f(hx)},${f(hy + 44 * s)} ${f(hx - 12 * s)},${f(hy + 12 * s)} ${f(hx + 12 * s)},${f(hy + 12 * s)}" fill="#ffe894"/>
        <circle cx="${f(hx)}" cy="${f(hy - 5 * s)}" r="${f(6 * s)}" fill="${goldG}"/>
      </g>`;
    case "parashu":
      return `<g stroke-linecap="round" stroke-linejoin="round">
        <line x1="${f(hx)}" y1="${f(hy + 66 * s)}" x2="${f(hx)}" y2="${f(hy - 62 * s)}" stroke="${ink}" stroke-width="${sw(6.5)}"/>
        <line x1="${f(hx)}" y1="${f(hy + 66 * s)}" x2="${f(hx)}" y2="${f(hy - 62 * s)}" stroke="#7a4e26" stroke-width="${sw(3.6)}"/>
        <path d="M ${f(hx)} ${f(hy - 42 * s)} Q ${f(hx + 34 * s)} ${f(hy - 56 * s)} ${f(hx + 32 * s)} ${f(hy - 14 * s)} Q ${f(hx + 14 * s)} ${f(hy - 26 * s)} ${f(hx)} ${f(hy - 28 * s)} Z" fill="#dce6f2" stroke="${ink}" stroke-width="${sw(1.8)}"/>
      </g>`;
    case "ankusha":
      return `<g stroke-linecap="round" stroke-linejoin="round">
        <line x1="${f(hx)}" y1="${f(hy + 52 * s)}" x2="${f(hx)}" y2="${f(hy - 54 * s)}" stroke="${ink}" stroke-width="${sw(5.8)}"/>
        <line x1="${f(hx)}" y1="${f(hy + 52 * s)}" x2="${f(hx)}" y2="${f(hy - 54 * s)}" stroke="${goldG}" stroke-width="${sw(3.2)}"/>
        <path d="M ${f(hx)} ${f(hy - 44 * s)} Q ${f(hx + 22 * s)} ${f(hy - 54 * s)} ${f(hx + 20 * s)} ${f(hy - 30 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(5.4)}"/>
        <path d="M ${f(hx)} ${f(hy - 44 * s)} Q ${f(hx + 22 * s)} ${f(hy - 54 * s)} ${f(hx + 20 * s)} ${f(hy - 30 * s)}" fill="none" stroke="${goldG}" stroke-width="${sw(3)}"/>
      </g>`;
    case "kamandalu":
      return `<g stroke="${ink}" stroke-width="${sw(1.6)}">
        <path d="M ${f(hx - 10 * s)} ${f(hy - 24 * s)} Q ${f(hx)} ${f(hy - 44 * s)} ${f(hx + 10 * s)} ${f(hy - 24 * s)}" fill="none" stroke="${goldG}" stroke-width="${sw(3)}" stroke-linecap="round"/>
        <path d="M ${f(hx - 8 * s)} ${f(hy - 24 * s)} Q ${f(hx - 18 * s)} ${f(hy - 8 * s)} ${f(hx - 11 * s)} ${f(hy + 6 * s)} Q ${f(hx)} ${f(hy + 12 * s)} ${f(hx + 11 * s)} ${f(hy + 6 * s)} Q ${f(hx + 18 * s)} ${f(hy - 8 * s)} ${f(hx + 8 * s)} ${f(hy - 24 * s)} Z" fill="${goldG}"/>
        <path d="M ${f(hx + 12 * s)} ${f(hy - 12 * s)} L ${f(hx + 24 * s)} ${f(hy - 20 * s)}" stroke="${goldG}" stroke-width="${sw(3.6)}" stroke-linecap="round"/>
      </g>`;
    default:
      return "";
  }
}

function resolveBackArmProps(rec) {
  const main = rec.prop || "none";
  const text = Array.isArray(rec.weapons) ? rec.weapons.join(" ").toLowerCase() : "";
  const map = [
    ["vajra", "vajra"],
    ["thunderbolt", "vajra"],
    ["parashu", "parashu"],
    ["axe", "parashu"],
    ["ankusha", "ankusha"],
    ["goad", "ankusha"],
    ["kamandalu", "kamandalu"],
    ["trishul", "trishul"],
    ["trident", "trishul"],
    ["chakra", "chakra"],
    ["discus", "chakra"],
    ["conch", "conch"],
    ["shankha", "conch"],
    ["lotus", "lotus"],
    ["padma", "lotus"],
    ["mace", "mace"],
    ["gada", "mace"],
    ["sword", "sword"],
    ["khadga", "sword"],
  ];
  const picks = [];
  for (const [kw, prop] of map) {
    if (text.includes(kw) && prop !== main && !picks.includes(prop)) picks.push(prop);
    if (picks.length >= 2) break;
  }
  const fallbackLeft = main === "conch" ? "lotus" : "conch";
  const fallbackRight = main === "chakra" ? "lotus" : "chakra";
  return [picks[0] || fallbackLeft, picks[1] || fallbackRight];
}

function drawPedestalSvg(kind, cx, floorY, s, uid, arms = 2) {
  if (!kind || kind === "none") return "";
  const ink = "#180f0d";
  const goldG = `url(#${uid}-gold)`;
  const sw = (n) => f(Math.max(1.0, n * s));
  let out = "";
  if (kind === "arch") {
    const aw = (arms >= 10 ? 156 : (arms >= 6 ? 144 : 118)) * s;
    const ah = (arms >= 6 ? 416 : 404) * s;
    out += `<path d="M ${f(cx - aw)} ${f(floorY - 6 * s)} L ${f(cx - aw)} ${f(floorY - 210 * s)} Q ${f(cx - aw)} ${f(floorY - ah + 12 * s)} ${f(cx)} ${f(floorY - ah)} Q ${f(cx + aw)} ${f(floorY - ah + 12 * s)} ${f(cx + aw)} ${f(floorY - 210 * s)} L ${f(cx + aw)} ${f(floorY - 6 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(10)}" opacity="0.55"/>
      <path d="M ${f(cx - aw)} ${f(floorY - 6 * s)} L ${f(cx - aw)} ${f(floorY - 210 * s)} Q ${f(cx - aw)} ${f(floorY - ah + 12 * s)} ${f(cx)} ${f(floorY - ah)} Q ${f(cx + aw)} ${f(floorY - ah + 12 * s)} ${f(cx + aw)} ${f(floorY - 210 * s)} L ${f(cx + aw)} ${f(floorY - 6 * s)}" fill="none" stroke="${goldG}" stroke-width="${sw(5)}"/>`;
  }
  const petals = [-64, -38, -14, 14, 38, 64].map((ox) =>
    `<path d="M ${f(cx + ox * s)} ${f(floorY + 12 * s)} Q ${f(cx + ox * 1.15 * s)} ${f(floorY - 12 * s)} ${f(cx + ox * 0.65 * s)} ${f(floorY - 4 * s)} Z" fill="#e66b88" stroke="${ink}" stroke-width="${sw(1.3)}"/>`
  ).join("");
  out += `<ellipse cx="${f(cx)}" cy="${f(floorY + 4 * s)}" rx="${f(86 * s)}" ry="${f(16 * s)}" fill="#fbc0cf" stroke="${ink}" stroke-width="${sw(1.8)}"/>${petals}<ellipse cx="${f(cx)}" cy="${f(floorY + 2 * s)}" rx="${f(64 * s)}" ry="${f(10 * s)}" fill="#4e9e5c" stroke="${ink}" stroke-width="${sw(1.3)}"/>`;
  return out;
}

function drawFaceSvg(rec, cx, headY, headR, s, uid) {
  const ink = "#180f0d";
  const expr = rec.expression || "serene";
  const facial = rec.facial || "serene";
  const sw = (n) => f(Math.max(1.0, n * s));

  if (expr === "grief_blindfold" || facial === "blindfold" || rec.headgear === "blindfold") {
    return `<g>
      <path d="M ${f(cx - headR * 0.96)} ${f(headY - 9 * s)} Q ${f(cx)} ${f(headY - 12 * s)} ${f(cx + headR * 0.96)} ${f(headY - 9 * s)} L ${f(cx + headR * 0.96)} ${f(headY + 3 * s)} Q ${f(cx)} ${f(headY + 5 * s)} ${f(cx - headR * 0.96)} ${f(headY + 3 * s)} Z" fill="#faf0d6" stroke="${ink}" stroke-width="${sw(1.6)}"/>
      <path d="M ${f(cx - headR * 0.9)} ${f(headY - 4 * s)} Q ${f(cx - headR * 1.45)} ${f(headY + 6 * s)} ${f(cx - headR * 1.35)} ${f(headY + 20 * s)}" fill="none" stroke="#faf0d6" stroke-width="${sw(4.8)}" stroke-linecap="round"/>
      <path d="M ${f(cx - 5 * s)} ${f(headY + 13 * s)} Q ${f(cx + 4 * s)} ${f(headY + 11 * s)} ${f(cx + 12 * s)} ${f(headY + 13 * s)}" fill="none" stroke="#8e3a38" stroke-width="${sw(1.6)}" stroke-linecap="round"/>
    </g>`;
  }

  // Almond Indian miniature eye + brow + nose + expression mouth + facial hair + tilak/bindi
  const ex = cx + 7.5 * s;
  const ey = headY - 4.5 * s;
  const lx = cx - 8.5 * s;
  const eyeH = (expr === "joyful" || rec.archetype === "child_innocent") ? 4.4 * s : 3.2 * s;
  const eyeW = 6.2 * s;

  const drawEye = (x, y) => `
    <path d="M ${f(x - eyeW)} ${f(y)} Q ${f(x)} ${f(y - eyeH * 1.35)} ${f(x + eyeW)} ${f(y)} Q ${f(x)} ${f(y + eyeH * 1.1)} ${f(x - eyeW)} ${f(y)} Z" fill="#fffaf0" stroke="${ink}" stroke-width="${sw(1.2)}"/>
    <circle cx="${f(x + 1.1 * s)}" cy="${f(y)}" r="${f(2.4 * s)}" fill="${ink}"/>
    <circle cx="${f(x + 1.8 * s)}" cy="${f(y - 0.8 * s)}" r="${f(0.85 * s)}" fill="#ffffff"/>
  `;

  let brows = "";
  if (expr === "fierce" || expr === "roar") {
    brows = `<line x1="${f(lx - 5 * s)}" y1="${f(ey - 8 * s)}" x2="${f(lx + 5 * s)}" y2="${f(ey - 5 * s)}" stroke="${ink}" stroke-width="${sw(2.2)}" stroke-linecap="round"/>
             <line x1="${f(ex - 5 * s)}" y1="${f(ey - 5 * s)}" x2="${f(ex + 5 * s)}" y2="${f(ey - 8 * s)}" stroke="${ink}" stroke-width="${sw(2.2)}" stroke-linecap="round"/>`;
  } else if (expr === "determined") {
    brows = `<line x1="${f(lx - 5 * s)}" y1="${f(ey - 7.5 * s)}" x2="${f(lx + 5 * s)}" y2="${f(ey - 6 * s)}" stroke="${ink}" stroke-width="${sw(1.9)}" stroke-linecap="round"/>
             <line x1="${f(ex - 5 * s)}" y1="${f(ey - 6 * s)}" x2="${f(ex + 5 * s)}" y2="${f(ey - 7.5 * s)}" stroke="${ink}" stroke-width="${sw(1.9)}" stroke-linecap="round"/>`;
  } else {
    brows = `<path d="M ${f(lx - 5.5 * s)} ${f(ey - 5.5 * s)} Q ${f(lx)} ${f(ey - 9.5 * s)} ${f(lx + 5.5 * s)} ${f(ey - 5.5 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(1.6)}" stroke-linecap="round"/>
             <path d="M ${f(ex - 5.5 * s)} ${f(ey - 5.5 * s)} Q ${f(ex)} ${f(ey - 9.5 * s)} ${f(ex + 5.5 * s)} ${f(ey - 5.5 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(1.6)}" stroke-linecap="round"/>`;
  }

  let beard = "";
  if (facial === "beard_white") {
    beard = `<path d="M ${f(cx - 16 * s)} ${f(headY + 5 * s)} Q ${f(cx - 12 * s)} ${f(headY + 34 * s)} ${f(cx + 2 * s)} ${f(headY + 46 * s)} Q ${f(cx + 16 * s)} ${f(headY + 30 * s)} ${f(cx + 17 * s)} ${f(headY + 6 * s)} Z" fill="#f7eed8" stroke="${ink}" stroke-width="${sw(1.4)}"/>`;
  } else if (facial === "beard_dark") {
    beard = `<path d="M ${f(cx - 15 * s)} ${f(headY + 6 * s)} Q ${f(cx - 10 * s)} ${f(headY + 28 * s)} ${f(cx + 2 * s)} ${f(headY + 36 * s)} Q ${f(cx + 14 * s)} ${f(headY + 26 * s)} ${f(cx + 16 * s)} ${f(headY + 6 * s)} Z" fill="#281b17" stroke="${ink}" stroke-width="${sw(1.3)}"/>`;
  }

  let mouth = "";
  if (expr === "roar") {
    mouth = `<ellipse cx="${f(cx + 2 * s)}" cy="${f(headY + 12 * s)}" rx="${f(8 * s)}" ry="${f(5.5 * s)}" fill="#921c26" stroke="${ink}" stroke-width="${sw(1.4)}"/>
      <polygon points="${f(cx - 4 * s)},${f(headY + 8 * s)} ${f(cx - 1.5 * s)},${f(headY + 14 * s)} ${f(cx + 1 * s)},${f(headY + 8 * s)}" fill="#faf0d6"/>
      <polygon points="${f(cx + 3 * s)},${f(headY + 8 * s)} ${f(cx + 5.5 * s)},${f(headY + 14 * s)} ${f(cx + 8 * s)},${f(headY + 8 * s)}" fill="#faf0d6"/>`;
  } else if (expr === "smile" || expr === "joyful" || expr === "serene" || expr === "wise") {
    mouth = `<path d="M ${f(cx - 4.5 * s)} ${f(headY + 10.5 * s)} Q ${f(cx + 2 * s)} ${f(headY + 16 * s)} ${f(cx + 8.5 * s)} ${f(headY + 10.5 * s)}" fill="none" stroke="#9e3636" stroke-width="${sw(1.8)}" stroke-linecap="round"/>`;
  } else {
    mouth = `<line x1="${f(cx - 4 * s)}" y1="${f(headY + 11.5 * s)}" x2="${f(cx + 8 * s)}" y2="${f(headY + 11 * s)}" stroke="#8c3232" stroke-width="${sw(1.8)}" stroke-linecap="round"/>`;
  }

  const mustache = facial === "mustache"
    ? `<path d="M ${f(cx - 9 * s)} ${f(headY + 6.5 * s)} Q ${f(cx + 2 * s)} ${f(headY + 12 * s)} ${f(cx + 13 * s)} ${f(headY + 6.5 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(2.2)}" stroke-linecap="round"/>`
    : "";

  let mark = "";
  if (rec.name === "Shiva" || rec.name === "Mahadev" || rec.archetype === "ascetic_sage") {
    mark = `<g stroke="#faf0d6" stroke-width="${sw(1.3)}" stroke-linecap="round">
      <line x1="${f(cx - 4 * s)}" y1="${f(headY - 17 * s)}" x2="${f(cx + 8 * s)}" y2="${f(headY - 17 * s)}"/>
      <line x1="${f(cx - 3 * s)}" y1="${f(headY - 14 * s)}" x2="${f(cx + 7 * s)}" y2="${f(headY - 14 * s)}"/>
      <circle cx="${f(cx + 2 * s)}" cy="${f(headY - 15.5 * s)}" r="${f(1.8 * s)}" fill="#b8242c" stroke="none"/>
    </g>`;
  } else if (rec.is_female) {
    mark = `<circle cx="${f(cx + 2 * s)}" cy="${f(headY - 14 * s)}" r="${f(2.4 * s)}" fill="#b8242c"/>`;
  } else if (facial === "tilak" || rec.archetype === "deity_cosmic" || rec.archetype === "royal_monarch") {
    mark = `<path d="M ${f(cx - 1.5 * s)} ${f(headY - 19 * s)} L ${f(cx - 1.5 * s)} ${f(headY - 13 * s)} Q ${f(cx + 2 * s)} ${f(headY - 10 * s)} ${f(cx + 5.5 * s)} ${f(headY - 13 * s)} L ${f(cx + 5.5 * s)} ${f(headY - 19 * s)}" fill="none" stroke="#faf0d6" stroke-width="${sw(1.3)}" stroke-linecap="round"/>
      <line x1="${f(cx + 2 * s)}" y1="${f(headY - 18.5 * s)}" x2="${f(cx + 2 * s)}" y2="${f(headY - 12 * s)}" stroke="#b8242c" stroke-width="${sw(1.6)}" stroke-linecap="round"/>`;
  }

  return `<g>
    ${beard}
    ${drawEye(lx, ey)}
    ${drawEye(ex, ey)}
    ${brows}
    <path d="M ${f(cx + 2.5 * s)} ${f(ey - 1 * s)} L ${f(cx + 4.5 * s)} ${f(headY + 4.5 * s)} Q ${f(cx + 1.5 * s)} ${f(headY + 6 * s)} ${f(cx - 1 * s)} ${f(headY + 4.5 * s)}" fill="none" stroke="${shade(rec.skin, 0.72)}" stroke-width="${sw(1.3)}" stroke-linecap="round"/>
    ${mouth}
    ${mustache}
    ${mark}
  </g>`;
}

function drawHairAndHeadgearSvg(rec, cx, headY, headR, s, uid) {
  const ink = "#180f0d";
  const goldG = `url(#${uid}-gold)`;
  const sw = (n) => f(Math.max(1.0, n * s));
  const hg = rec.headgear || "none";
  const hs = rec.hair_style || "short";
  const hairCol = (hs === "silver_bun" || rec.facial === "beard_white") ? "#f4ead4" : "#221714";

  let backHair = "";
  if (!["elephant", "horse", "boar"].includes(hg)) {
    if (hs === "long_flowing") {
      backHair = `<path d="M ${f(cx - 22 * s)} ${f(headY - 14 * s)} Q ${f(cx - 46 * s)} ${f(headY + 26 * s)} ${f(cx - 38 * s)} ${f(headY + 68 * s)} Q ${f(cx)} ${f(headY + 76 * s)} ${f(cx + 34 * s)} ${f(headY + 64 * s)} Q ${f(cx + 40 * s)} ${f(headY + 22 * s)} ${f(cx + 22 * s)} ${f(headY - 14 * s)} Z" fill="${hairCol}" stroke="${ink}" stroke-width="${sw(1.8)}"/>`;
    } else if (hs === "braid_flowers") {
      backHair = `<g>
        <path d="M ${f(cx - 16 * s)} ${f(headY + 4 * s)} Q ${f(cx - 42 * s)} ${f(headY + 40 * s)} ${f(cx - 30 * s)} ${f(headY + 86 * s)}" fill="none" stroke="${hairCol}" stroke-width="${sw(11)}" stroke-linecap="round"/>
        <circle cx="${f(cx - 29 * s)}" cy="${f(headY + 28 * s)}" r="${f(4 * s)}" fill="#faf0d6" stroke="#e0ae3e" stroke-width="${sw(1)}"/>
        <circle cx="${f(cx - 35 * s)}" cy="${f(headY + 52 * s)}" r="${f(4 * s)}" fill="#faf0d6" stroke="#e0ae3e" stroke-width="${sw(1)}"/>
        <circle cx="${f(cx - 32 * s)}" cy="${f(headY + 74 * s)}" r="${f(3.6 * s)}" fill="#faf0d6" stroke="#e0ae3e" stroke-width="${sw(1)}"/>
      </g>`;
    } else if (hs === "bun" || hs === "silver_bun") {
      backHair = `<circle cx="${f(cx - headR * 0.96)}" cy="${f(headY - 4 * s)}" r="${f(13 * s)}" fill="${hairCol}" stroke="${ink}" stroke-width="${sw(1.8)}"/>`;
    } else if (hs === "curly_youth") {
      backHair = `<g fill="${hairCol}" stroke="${ink}" stroke-width="${sw(1.4)}">
        <circle cx="${f(cx - 22 * s)}" cy="${f(headY - 14 * s)}" r="${f(9.5 * s)}"/>
        <circle cx="${f(cx - 8 * s)}" cy="${f(headY - 24 * s)}" r="${f(9.5 * s)}"/>
        <circle cx="${f(cx + 10 * s)}" cy="${f(headY - 22 * s)}" r="${f(9 * s)}"/>
        <circle cx="${f(cx - 24 * s)}" cy="${f(headY + 2 * s)}" r="${f(8 * s)}"/>
      </g>`;
    }
  }

  let headgearSvg = "";
  const isBrahma = rec.name === "Brahma";
  const isShanmukha = rec.name === "Kartikeya" || rec.name === "Skanda" || rec.name === "Murugan";
  if (hg === "mukut") {
    const sideFaces = isBrahma
      ? `<g>
          <circle cx="${f(cx - 35 * s)}" cy="${f(headY + 1 * s)}" r="${f(16 * s)}" fill="${shade(rec.skin, 0.90)}" stroke="${ink}" stroke-width="${sw(1.6)}"/>
          <circle cx="${f(cx - 40 * s)}" cy="${f(headY - 2 * s)}" r="${f(1.8 * s)}" fill="${ink}"/>
          <polygon points="${f(cx - 47 * s)},${f(headY - 12 * s)} ${f(cx - 23 * s)},${f(headY - 12 * s)} ${f(cx - 35 * s)},${f(headY - 52 * s)}" fill="${goldG}" stroke="${ink}" stroke-width="${sw(1.3)}"/>
          <circle cx="${f(cx + 35 * s)}" cy="${f(headY + 1 * s)}" r="${f(16 * s)}" fill="${shade(rec.skin, 0.90)}" stroke="${ink}" stroke-width="${sw(1.6)}"/>
          <circle cx="${f(cx + 40 * s)}" cy="${f(headY - 2 * s)}" r="${f(1.8 * s)}" fill="${ink}"/>
          <polygon points="${f(cx + 23 * s)},${f(headY - 12 * s)} ${f(cx + 47 * s)},${f(headY - 12 * s)} ${f(cx + 35 * s)},${f(headY - 52 * s)}" fill="${goldG}" stroke="${ink}" stroke-width="${sw(1.3)}"/>
        </g>`
      : (isShanmukha
        ? `<g>` + [[-48, 4, 10], [-29, 2, 12], [29, 2, 12], [48, 4, 10]].map(([ox, oy, hr]) =>
            `<circle cx="${f(cx + ox * s)}" cy="${f(headY + oy * s)}" r="${f(hr * s)}" fill="${shade(rec.skin, 0.91)}" stroke="${ink}" stroke-width="${sw(1.3)}"/>
             <circle cx="${f(cx + (ox + (ox < 0 ? -3 : 3)) * s)}" cy="${f(headY + (oy - 2) * s)}" r="${f(1.3 * s)}" fill="${ink}"/>
             <polygon points="${f(cx + (ox - 8) * s)},${f(headY + (oy - hr + 2) * s)} ${f(cx + (ox + 8) * s)},${f(headY + (oy - hr + 2) * s)} ${f(cx + ox * s)},${f(headY + (oy - hr - 24) * s)}" fill="${goldG}" stroke="${ink}" stroke-width="${sw(1.1)}"/>`
          ).join("") + `</g>`
        : "");
    if (sideFaces) backHair = sideFaces + backHair;
    const feather = rec.name === "Krishna"
      ? `<g>
          <path d="M ${f(cx - 5 * s)} ${f(headY - 68 * s)} Q ${f(cx - 18 * s)} ${f(headY - 90 * s)} ${f(cx - 14 * s)} ${f(headY - 104 * s)}" fill="none" stroke="#2c8a62" stroke-width="${sw(4)}" stroke-linecap="round"/>
          <ellipse cx="${f(cx - 14 * s)}" cy="${f(headY - 104 * s)}" rx="${f(9.5 * s)}" ry="${f(12.5 * s)}" fill="#267e98" stroke="#ffe894" stroke-width="${sw(1.4)}"/>
          <ellipse cx="${f(cx - 14 * s)}" cy="${f(headY - 104 * s)}" rx="${f(4.2 * s)}" ry="${f(5.5 * s)}" fill="#182258"/>
        </g>`
      : "";
    headgearSvg = `${feather}<g stroke="${ink}" stroke-width="${sw(1.6)}" stroke-linejoin="round">
      <polygon points="${f(cx - 28 * s)},${f(headY - 16 * s)} ${f(cx + 28 * s)},${f(headY - 16 * s)} ${f(cx + 22 * s)},${f(headY - 38 * s)} ${f(cx - 22 * s)},${f(headY - 38 * s)}" fill="${goldG}"/>
      <polygon points="${f(cx - 19 * s)},${f(headY - 38 * s)} ${f(cx + 19 * s)},${f(headY - 38 * s)} ${f(cx + 12 * s)},${f(headY - 58 * s)} ${f(cx - 12 * s)},${f(headY - 58 * s)}" fill="#ffe894"/>
      <polygon points="${f(cx - 10 * s)},${f(headY - 58 * s)} ${f(cx + 10 * s)},${f(headY - 58 * s)} ${f(cx)},${f(headY - 82 * s)}" fill="${goldG}"/>
      <circle cx="${f(cx)}" cy="${f(headY - 27 * s)}" r="${f(4.5 * s)}" fill="#a61c26" stroke="#ffe894" stroke-width="${sw(1.2)}"/>
    </g>`;
  } else if (hg === "ten_crown") {
    let sideHeads = "";
    for (const [ox, oy, hr] of [[-38, -2, 8.5], [-23, -3, 10], [23, -3, 10], [38, -2, 8.5]]) {
      sideHeads += `<circle cx="${f(cx + ox * s)}" cy="${f(headY + oy * s)}" r="${f(hr * s)}" fill="${shade(rec.skin, 0.86)}" stroke="${ink}" stroke-width="${sw(1.3)}"/>
        <circle cx="${f(cx + (ox + 2) * s)}" cy="${f(headY + (oy - 2) * s)}" r="${f(1.6 * s)}" fill="#faf0d6"/>`;
    }
    let spires = "";
    for (const ox of [-36, -22, -11, 0, 11, 22, 36]) {
      const h = ox === 0 ? 74 : (Math.abs(ox) === 11 ? 64 : (Math.abs(ox) === 22 ? 54 : 44));
      spires += `<polygon points="${f(cx + (ox - 6) * s)},${f(headY - 17 * s)} ${f(cx + ox * s)},${f(headY - h * s)} ${f(cx + (ox + 6) * s)},${f(headY - 17 * s)}" fill="${goldG}" stroke="${ink}" stroke-width="${sw(1.3)}"/>`;
    }
    headgearSvg = `<g>
      ${sideHeads}
      ${spires}
      <rect x="${f(cx - 34 * s)}" y="${f(headY - 23 * s)}" width="${f(68 * s)}" height="${f(8 * s)}" rx="${f(3 * s)}" fill="#ffe894" stroke="${ink}" stroke-width="${sw(1.4)}"/>
    </g>`;
  } else if (hg === "jata") {
    const jCol = rec.facial === "beard_white" ? "#f4ead4" : "#241915";
    const moon = rec.name === "Shiva" || rec.name === "Mahadev"
      ? `<path d="M ${f(cx + 12 * s)} ${f(headY - 52 * s)} A ${f(11 * s)} ${f(11 * s)} 0 1 1 ${f(cx + 12 * s)} ${f(headY - 32 * s)} A ${f(8 * s)} ${f(9 * s)} 0 1 0 ${f(cx + 12 * s)} ${f(headY - 52 * s)} Z" fill="#faf0d6" stroke="${ink}" stroke-width="${sw(1)}"/>`
      : "";
    headgearSvg = `<g>
      <ellipse cx="${f(cx)}" cy="${f(headY - 30 * s)}" rx="${f(24 * s)}" ry="${f(18 * s)}" fill="${jCol}" stroke="#9a6816" stroke-width="${sw(1.8)}"/>
      <ellipse cx="${f(cx)}" cy="${f(headY - 44 * s)}" rx="${f(15 * s)}" ry="${f(11 * s)}" fill="${jCol}" stroke="#9a6816" stroke-width="${sw(1.5)}"/>
      ${moon}
    </g>`;
  } else if (hg === "horns") {
    headgearSvg = `<g stroke-linecap="round">
      <path d="M ${f(cx - 18 * s)} ${f(headY - 16 * s)} Q ${f(cx - 50 * s)} ${f(headY - 38 * s)} ${f(cx - 34 * s)} ${f(headY - 76 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(9.5)}"/>
      <path d="M ${f(cx - 18 * s)} ${f(headY - 16 * s)} Q ${f(cx - 50 * s)} ${f(headY - 38 * s)} ${f(cx - 34 * s)} ${f(headY - 76 * s)}" fill="none" stroke="#ece0c6" stroke-width="${sw(5.8)}"/>
      <path d="M ${f(cx + 18 * s)} ${f(headY - 16 * s)} Q ${f(cx + 50 * s)} ${f(headY - 38 * s)} ${f(cx + 34 * s)} ${f(headY - 76 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(9.5)}"/>
      <path d="M ${f(cx + 18 * s)} ${f(headY - 16 * s)} Q ${f(cx + 50 * s)} ${f(headY - 38 * s)} ${f(cx + 34 * s)} ${f(headY - 76 * s)}" fill="none" stroke="#ece0c6" stroke-width="${sw(5.8)}"/>
      <polygon points="${f(cx - 24 * s)},${f(headY - 16 * s)} ${f(cx + 24 * s)},${f(headY - 16 * s)} ${f(cx + 15 * s)},${f(headY - 46 * s)} ${f(cx)},${f(headY - 58 * s)} ${f(cx - 15 * s)},${f(headY - 46 * s)}" fill="#a87624" stroke="${ink}" stroke-width="${sw(1.6)}"/>
    </g>`;
  } else if (hg === "helm") {
    headgearSvg = `<g stroke="${ink}" stroke-width="${sw(1.6)}" stroke-linejoin="round">
      <polygon points="${f(cx - 28 * s)},${f(headY - 12 * s)} ${f(cx + 28 * s)},${f(headY - 12 * s)} ${f(cx + 18 * s)},${f(headY - 44 * s)} ${f(cx)},${f(headY - 68 * s)} ${f(cx - 18 * s)},${f(headY - 44 * s)}" fill="${goldG}"/>
      <polygon points="${f(cx - 4 * s)},${f(headY - 58 * s)} ${f(cx - 28 * s)},${f(headY - 76 * s)} ${f(cx - 18 * s)},${f(headY - 46 * s)}" fill="#a61c26"/>
    </g>`;
  } else if (hg === "turban") {
    headgearSvg = `<g stroke="${ink}" stroke-width="${sw(1.6)}">
      <ellipse cx="${f(cx)}" cy="${f(headY - 24 * s)}" rx="${f(30 * s)}" ry="${f(18 * s)}" fill="${rgb(rec.trim)}" />
      <path d="M ${f(cx - 24 * s)} ${f(headY - 28 * s)} Q ${f(cx)} ${f(headY - 16 * s)} ${f(cx + 24 * s)} ${f(headY - 28 * s)}" fill="none" stroke="#ffe894" stroke-width="${sw(2.2)}"/>
      <path d="M ${f(cx - 2 * s)} ${f(headY - 38 * s)} Q ${f(cx - 12 * s)} ${f(headY - 60 * s)} ${f(cx - 2 * s)} ${f(headY - 66 * s)}" fill="none" stroke="#faf0d6" stroke-width="${sw(3.2)}" stroke-linecap="round"/>
    </g>`;
  } else if (hg === "shikha") {
    headgearSvg = `<g>
      <path d="M ${f(cx - 25 * s)} ${f(headY - 10 * s)} A ${f(25 * s)} ${f(20 * s)} 0 0 1 ${f(cx + 25 * s)} ${f(headY - 10 * s)}" fill="#221714" stroke="${ink}" stroke-width="${sw(1.4)}"/>
      <circle cx="${f(cx - 22 * s)}" cy="${f(headY - 26 * s)}" r="${f(8 * s)}" fill="#221714" stroke="${ink}" stroke-width="${sw(1.4)}"/>
    </g>`;
  } else if (hg === "veil") {
    headgearSvg = `<path d="M ${f(cx - 32 * s)} ${f(headY + 26 * s)} Q ${f(cx - 34 * s)} ${f(headY - 36 * s)} ${f(cx)} ${f(headY - 36 * s)} Q ${f(cx + 34 * s)} ${f(headY - 36 * s)} ${f(cx + 30 * s)} ${f(headY + 18 * s)}" fill="none" stroke="${rgb(rec.robe)}" stroke-width="${sw(9)}" stroke-linecap="round"/>
      <path d="M ${f(cx - 30 * s)} ${f(headY + 24 * s)} Q ${f(cx - 32 * s)} ${f(headY - 34 * s)} ${f(cx)} ${f(headY - 34 * s)} Q ${f(cx + 32 * s)} ${f(headY - 34 * s)} ${f(cx + 28 * s)} ${f(headY + 16 * s)}" fill="none" stroke="#ffe894" stroke-width="${sw(1.8)}" stroke-linecap="round"/>`;
  } else if (hg === "vanara") {
    headgearSvg = `<g>
      <circle cx="${f(cx - headR * 0.96)}" cy="${f(headY - 4 * s)}" r="${f(9 * s)}" fill="${rgb(rec.skin)}" stroke="${ink}" stroke-width="${sw(1.6)}"/>
      <circle cx="${f(cx + headR * 0.96)}" cy="${f(headY - 4 * s)}" r="${f(9 * s)}" fill="${rgb(rec.skin)}" stroke="${ink}" stroke-width="${sw(1.6)}"/>
      <ellipse cx="${f(cx + 2 * s)}" cy="${f(headY + 9 * s)}" rx="${f(16 * s)}" ry="${f(11 * s)}" fill="${tint(rec.skin, 0.35)}" stroke="${ink}" stroke-width="${sw(1.2)}"/>
      <polygon points="${f(cx - 22 * s)},${f(headY - 18 * s)} ${f(cx + 22 * s)},${f(headY - 18 * s)} ${f(cx)},${f(headY - 60 * s)}" fill="${goldG}" stroke="${ink}" stroke-width="${sw(1.6)}"/>
    </g>`;
  } else if (hg === "elephant") {
    const skinG = `url(#${uid}-skin)`;
    const earCol = tint(rec.skin, 0.35);
    headgearSvg = `<g>
      <ellipse cx="${f(cx - 34 * s)}" cy="${f(headY + 2 * s)}" rx="${f(18 * s)}" ry="${f(25 * s)}" fill="${skinG}" stroke="${ink}" stroke-width="${sw(2)}"/>
      <ellipse cx="${f(cx - 34 * s)}" cy="${f(headY + 3 * s)}" rx="${f(10 * s)}" ry="${f(16 * s)}" fill="${earCol}"/>
      <ellipse cx="${f(cx + 34 * s)}" cy="${f(headY + 2 * s)}" rx="${f(18 * s)}" ry="${f(25 * s)}" fill="${skinG}" stroke="${ink}" stroke-width="${sw(2)}"/>
      <ellipse cx="${f(cx + 34 * s)}" cy="${f(headY + 3 * s)}" rx="${f(10 * s)}" ry="${f(16 * s)}" fill="${earCol}"/>
      <circle cx="${f(cx)}" cy="${f(headY)}" r="${f(headR * 1.04)}" fill="${skinG}" stroke="${ink}" stroke-width="${sw(2.2)}"/>
      <polygon points="${f(cx - 12 * s)},${f(headY + 9 * s)} ${f(cx - 20 * s)},${f(headY + 22 * s)} ${f(cx - 7 * s)},${f(headY + 13 * s)}" fill="#faf0d6" stroke="${ink}" stroke-width="${sw(1.2)}"/>
      <polygon points="${f(cx + 12 * s)},${f(headY + 9 * s)} ${f(cx + 18 * s)},${f(headY + 18 * s)} ${f(cx + 8 * s)},${f(headY + 12 * s)}" fill="#faf0d6" stroke="${ink}" stroke-width="${sw(1.2)}"/>
      <path d="M ${f(cx)} ${f(headY + 2 * s)} Q ${f(cx + 6 * s)} ${f(headY + 28 * s)} ${f(cx + 26 * s)} ${f(headY + 26 * s)} Q ${f(cx + 34 * s)} ${f(headY + 22 * s)} ${f(cx + 28 * s)} ${f(headY + 14 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(16)}" stroke-linecap="round"/>
      <path d="M ${f(cx)} ${f(headY + 2 * s)} Q ${f(cx + 6 * s)} ${f(headY + 28 * s)} ${f(cx + 26 * s)} ${f(headY + 26 * s)} Q ${f(cx + 34 * s)} ${f(headY + 22 * s)} ${f(cx + 28 * s)} ${f(headY + 14 * s)}" fill="none" stroke="${skinG}" stroke-width="${sw(11.5)}" stroke-linecap="round"/>
      <circle cx="${f(cx - 10 * s)}" cy="${f(headY - 8 * s)}" r="${f(2.8 * s)}" fill="${ink}"/>
      <circle cx="${f(cx + 10 * s)}" cy="${f(headY - 8 * s)}" r="${f(2.8 * s)}" fill="${ink}"/>
      <path d="M ${f(cx - 2 * s)} ${f(headY - 19 * s)} L ${f(cx - 2 * s)} ${f(headY - 12 * s)} Q ${f(cx)} ${f(headY - 9 * s)} ${f(cx + 2 * s)} ${f(headY - 12 * s)} L ${f(cx + 2 * s)} ${f(headY - 19 * s)}" fill="none" stroke="#b8242c" stroke-width="${sw(2.4)}"/>
      <polygon points="${f(cx - 24 * s)},${f(headY - 22 * s)} ${f(cx + 24 * s)},${f(headY - 22 * s)} ${f(cx)},${f(headY - 72 * s)}" fill="${goldG}" stroke="${ink}" stroke-width="${sw(1.8)}"/>
      <circle cx="${f(cx)}" cy="${f(headY - 32 * s)}" r="${f(4 * s)}" fill="#a61c26" stroke="#ffe894" stroke-width="${sw(1)}"/>
    </g>`;
  } else if (hg === "horse") {
    const skinG = `url(#${uid}-skin)`;
    headgearSvg = `<g>
      <polygon points="${f(cx - 12 * s)},${f(headY - 22 * s)} ${f(cx - 38 * s)},${f(headY + 2 * s)} ${f(cx - 22 * s)},${f(headY + 26 * s)}" fill="#ffe894" stroke="${ink}" stroke-width="${sw(1.5)}"/>
      <ellipse cx="${f(cx)}" cy="${f(headY)}" rx="${f(25 * s)}" ry="${f(24 * s)}" fill="${skinG}" stroke="${ink}" stroke-width="${sw(2)}"/>
      <polygon points="${f(cx + 12 * s)},${f(headY - 10 * s)} ${f(cx + 48 * s)},${f(headY + 14 * s)} ${f(cx + 40 * s)},${f(headY + 28 * s)} ${f(cx + 8 * s)},${f(headY + 19 * s)}" fill="${skinG}" stroke="${ink}" stroke-width="${sw(1.8)}"/>
      <polygon points="${f(cx - 8 * s)},${f(headY - 20 * s)} ${f(cx - 2 * s)},${f(headY - 44 * s)} ${f(cx + 6 * s)},${f(headY - 22 * s)}" fill="${skinG}" stroke="${ink}" stroke-width="${sw(1.6)}"/>
      <circle cx="${f(cx + 11 * s)}" cy="${f(headY - 7 * s)}" r="${f(3 * s)}" fill="${ink}"/>
      <polygon points="${f(cx - 21 * s)},${f(headY - 21 * s)} ${f(cx + 21 * s)},${f(headY - 21 * s)} ${f(cx)},${f(headY - 72 * s)}" fill="${goldG}" stroke="${ink}" stroke-width="${sw(1.8)}"/>
    </g>`;
  } else if (hg === "boar") {
    const skinG = `url(#${uid}-skin)`;
    headgearSvg = `<g>
      <ellipse cx="${f(cx)}" cy="${f(headY)}" rx="${f(28 * s)}" ry="${f(24 * s)}" fill="${skinG}" stroke="${ink}" stroke-width="${sw(2)}"/>
      <polygon points="${f(cx + 14 * s)},${f(headY - 8 * s)} ${f(cx + 50 * s)},${f(headY + 5 * s)} ${f(cx + 44 * s)},${f(headY + 20 * s)} ${f(cx + 10 * s)},${f(headY + 17 * s)}" fill="${skinG}" stroke="${ink}" stroke-width="${sw(1.8)}"/>
      <path d="M ${f(cx + 26 * s)} ${f(headY + 14 * s)} Q ${f(cx + 52 * s)} ${f(headY + 12 * s)} ${f(cx + 48 * s)} ${f(headY - 18 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(7.5)}" stroke-linecap="round"/>
      <path d="M ${f(cx + 26 * s)} ${f(headY + 14 * s)} Q ${f(cx + 52 * s)} ${f(headY + 12 * s)} ${f(cx + 48 * s)} ${f(headY - 18 * s)}" fill="none" stroke="#faf0d6" stroke-width="${sw(4.5)}" stroke-linecap="round"/>
      <circle cx="${f(cx + 10 * s)}" cy="${f(headY - 8 * s)}" r="${f(3 * s)}" fill="${ink}"/>
      <polygon points="${f(cx - 22 * s)},${f(headY - 21 * s)} ${f(cx + 22 * s)},${f(headY - 21 * s)} ${f(cx)},${f(headY - 70 * s)}" fill="${goldG}" stroke="${ink}" stroke-width="${sw(1.8)}"/>
    </g>`;
  } else if (hg === "lion_mane") {
    let tufts = "";
    for (let i = 0; i < 12; i++) {
      const a = (i * Math.PI * 2) / 12;
      const mx = cx + Math.cos(a) * 33 * s;
      const my = headY + Math.sin(a) * 33 * s;
      tufts += `<circle cx="${f(mx)}" cy="${f(my)}" r="${f(13 * s)}" fill="#c88024" stroke="${ink}" stroke-width="${sw(1.6)}"/>`;
    }
    backHair = `<g>${tufts}</g>`;
    headgearSvg = `<polygon points="${f(cx - 21 * s)},${f(headY - 20 * s)} ${f(cx + 21 * s)},${f(headY - 20 * s)} ${f(cx)},${f(headY - 68 * s)}" fill="${goldG}" stroke="${ink}" stroke-width="${sw(1.6)}"/>`;
  }

  return { backHair, headgearSvg };
}

function renderCharacterSvg(rec, opts = {}) {
  const uid = `mp${++_svgUid}`;
  const width = Number(opts.width || 360);
  const height = Number(opts.height || 480);
  const facing = opts.facing === -1 || opts.facing === "left" ? -1 : 1;
  const pedestal = opts.pedestal || "none";
  const background = opts.background || "transparent";
  const showHalo = opts.halo !== undefined
    ? Boolean(opts.halo)
    : (rec.archetype === "deity_cosmic" || rec.race === "Deva" || rec.race === "Devi");

  const skinBase = rgb(rec.skin);
  const skinHi = tint(rec.skin, 0.22);
  const skinSh = shade(rec.skin, 0.76);
  const robeBase = rgb(rec.robe, [176, 46, 56]);
  const robeHi = tint(rec.robe, 0.16, [176, 46, 56]);
  const robeSh = shade(rec.robe, 0.70, [176, 46, 56]);
  const trimBase = rgb(rec.trim, [224, 174, 62]);
  const trimSh = shade(rec.trim, 0.78, [224, 174, 62]);

  const ink = "#180f0d";
  const s = (height / 480) * Math.min(1.16, Math.max(0.82, rec.scale || 1));
  const sw = (n) => f(Math.max(1.0, n * s));
  const cx = width / 2;
  const floorY = height - 42 * (height / 480);
  const title = escapeXml(`${rec.name}${rec.name_hi ? ` (${rec.name_hi})` : ""}`);

  const defs = `<defs>
    <linearGradient id="${uid}-skin" x1="25%" y1="15%" x2="80%" y2="85%">
      <stop offset="0%" stop-color="${skinHi}"/>
      <stop offset="55%" stop-color="${skinBase}"/>
      <stop offset="100%" stop-color="${skinSh}"/>
    </linearGradient>
    <linearGradient id="${uid}-robe" x1="20%" y1="0%" x2="85%" y2="100%">
      <stop offset="0%" stop-color="${robeHi}"/>
      <stop offset="55%" stop-color="${robeBase}"/>
      <stop offset="100%" stop-color="${robeSh}"/>
    </linearGradient>
    <linearGradient id="${uid}-trim" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="${tint(rec.trim, 0.22, [224, 174, 62])}"/>
      <stop offset="100%" stop-color="${trimSh}"/>
    </linearGradient>
    <linearGradient id="${uid}-gold" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fff1ad"/>
      <stop offset="50%" stop-color="#e0ae3e"/>
      <stop offset="100%" stop-color="#9b6a16"/>
    </linearGradient>
    <radialGradient id="${uid}-aura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ffe894" stop-opacity="0.46"/>
      <stop offset="60%" stop-color="#e0ae3e" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#e0ae3e" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="${uid}-shadow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#0b0706" stop-opacity="0.52"/>
      <stop offset="100%" stop-color="#0b0706" stop-opacity="0"/>
    </radialGradient>
  </defs>`;

  const bgRect = background !== "transparent"
    ? `<rect width="${width}" height="${height}" fill="${escapeXml(background)}"/>`
    : "";

  const archAttr = escapeXml(rec.archetype || "royal_monarch");
  const hgAttr = escapeXml(rec.headgear || "none");
  const wrap = (body) => {
    const inner = facing === -1
      ? `<g data-part="rig" transform="translate(${f(width)} 0) scale(-1 1)">${body}</g>`
      : `<g data-part="rig">${body}</g>`;
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" role="img" aria-label="${title}" data-archetype="${archAttr}" data-headgear="${hgAttr}" data-facing="${facing}"><title>${title}</title>${defs}${bgRect}${inner}</svg>`;
  };

  // 1. Serpent / Naga (Vasuki, Sheshnag, Kaliya)
  if (rec.archetype === "serpent_naga" || rec.species === "serpent") {
    const coils = [
      { rx: 88, ry: 24, y: -16, col: robeSh },
      { rx: 70, ry: 21, y: -42, col: robeBase },
      { rx: 50, ry: 18, y: -66, col: robeHi },
    ].map((c) => `<ellipse cx="${f(cx)}" cy="${f(floorY + c.y * s)}" rx="${f(c.rx * s)}" ry="${f(c.ry * s)}" fill="${c.col}" stroke="${ink}" stroke-width="${sw(2.2)}"/>`).join("");

    const neck = `M ${f(cx)} ${f(floorY - 72 * s)} C ${f(cx - 46 * s)} ${f(floorY - 150 * s)}, ${f(cx + 38 * s)} ${f(floorY - 210 * s)}, ${f(cx)} ${f(floorY - 278 * s)}`;
    const hx = cx, hy = floorY - 278 * s;
    const hoods = [
      { ox: -44, oy: 14, sc: 0.58 },
      { ox: -24, oy: -6, sc: 0.72 },
      { ox: 24, oy: -6, sc: 0.72 },
      { ox: 44, oy: 14, sc: 0.58 },
      { ox: 0, oy: -18, sc: 1.0 },
    ].map((h) => {
      const px = hx + h.ox * s, py = hy + h.oy * s;
      return `<g>
        <ellipse cx="${f(px)}" cy="${f(py)}" rx="${f(34 * h.sc * s)}" ry="${f(38 * h.sc * s)}" fill="url(#${uid}-robe)" stroke="url(#${uid}-gold)" stroke-width="${sw(2.2)}"/>
        <ellipse cx="${f(px)}" cy="${f(py)}" rx="${f(15 * h.sc * s)}" ry="${f(18 * h.sc * s)}" fill="url(#${uid}-trim)" stroke="${ink}" stroke-width="${sw(1.3)}"/>
        <circle cx="${f(px - 6 * h.sc * s)}" cy="${f(py - 4 * h.sc * s)}" r="${f(2.4 * h.sc * s)}" fill="#ffe894"/>
        <circle cx="${f(px + 6 * h.sc * s)}" cy="${f(py - 4 * h.sc * s)}" r="${f(2.4 * h.sc * s)}" fill="#ffe894"/>
      </g>`;
    }).join("");

    return wrap(`
      <ellipse cx="${f(cx)}" cy="${f(floorY)}" rx="${f(98 * s)}" ry="${f(18 * s)}" fill="url(#${uid}-shadow)"/>
      ${coils}
      <path d="${neck}" fill="none" stroke="${ink}" stroke-width="${sw(32)}" stroke-linecap="round"/>
      <path d="${neck}" fill="none" stroke="url(#${uid}-robe)" stroke-width="${sw(24)}" stroke-linecap="round"/>
      ${hoods}
      <circle cx="${f(hx)}" cy="${f(hy - 42 * s)}" r="${f(8 * s)}" fill="#b8242c" stroke="#ffe894" stroke-width="${sw(1.8)}"/>
    `);
  }

  // 2. Mythological Birds (Garuda, Jatayu, Swan, Peacock, Hawk)
  if (rec.archetype === "beast_bird") {
    const by = floorY - 210 * s;
    const isPeacock = rec.species === "peacock";
    let tailSvg = `<path d="M ${f(cx - 40 * s)} ${f(by + 8 * s)} L ${f(cx - 102 * s)} ${f(by + 36 * s)} L ${f(cx - 86 * s)} ${f(by + 56 * s)} Z" fill="${trimBase}" stroke="${ink}" stroke-width="${sw(1.8)}"/>`;
    if (isPeacock) {
      tailSvg = [-150, -135, -120, -105, -90].map((deg) => {
        const a = (deg * Math.PI) / 180;
        const ex = cx - 122 * s * Math.abs(Math.cos(a * 0.45));
        const ey = by + 54 * s * Math.sin(a);
        return `<line x1="${f(cx - 20 * s)}" y1="${f(by + 10 * s)}" x2="${f(ex)}" y2="${f(ey)}" stroke="#2c8a62" stroke-width="${sw(6)}" stroke-linecap="round"/>
                <circle cx="${f(ex)}" cy="${f(ey)}" r="${f(9.5 * s)}" fill="#267e98" stroke="#ffe894" stroke-width="${sw(1.6)}"/>`;
      }).join("");
    }
    return wrap(`
      <ellipse cx="${f(cx)}" cy="${f(floorY)}" rx="${f(70 * s)}" ry="${f(14 * s)}" fill="url(#${uid}-shadow)"/>
      ${tailSvg}
      <path d="M ${f(cx - 8 * s)} ${f(by - 8 * s)} Q ${f(cx - 82 * s)} ${f(by - 92 * s)} ${f(cx - 126 * s)} ${f(by - 72 * s)} Q ${f(cx - 102 * s)} ${f(by - 18 * s)} ${f(cx - 42 * s)} ${f(by + 14 * s)} Z" fill="${robeSh}" stroke="${ink}" stroke-width="${sw(2)}"/>
      <ellipse cx="${f(cx)}" cy="${f(by)}" rx="${f(50 * s)}" ry="${f(28 * s)}" fill="url(#${uid}-robe)" stroke="${ink}" stroke-width="${sw(2.2)}"/>
      <path d="M ${f(cx + 32 * s)} ${f(by - 10 * s)} Q ${f(cx + 42 * s)} ${f(by - 28 * s)} ${f(cx + 54 * s)} ${f(by - 32 * s)}" fill="none" stroke="${robeBase}" stroke-width="${sw(20)}" stroke-linecap="round"/>
      <circle cx="${f(cx + 54 * s)}" cy="${f(by - 34 * s)}" r="${f(21 * s)}" fill="url(#${uid}-robe)" stroke="${ink}" stroke-width="${sw(2)}"/>
      <polygon points="${f(cx + 71 * s)},${f(by - 40 * s)} ${f(cx + 98 * s)},${f(by - 28 * s)} ${f(cx + 71 * s)},${f(by - 20 * s)}" fill="url(#${uid}-gold)" stroke="${ink}" stroke-width="${sw(1.6)}"/>
      <polygon points="${f(cx + 46 * s)},${f(by - 53 * s)} ${f(cx + 38 * s)},${f(by - 70 * s)} ${f(cx + 56 * s)},${f(by - 54 * s)}" fill="url(#${uid}-gold)" stroke="${ink}" stroke-width="${sw(1.3)}"/>
      <circle cx="${f(cx + 62 * s)}" cy="${f(by - 38 * s)}" r="${f(3.4 * s)}" fill="${ink}"/>
      <path d="M ${f(cx)} ${f(by)} Q ${f(cx + 22 * s)} ${f(by - 112 * s)} ${f(cx - 24 * s)} ${f(by - 94 * s)} Q ${f(cx - 72 * s)} ${f(by - 62 * s)} ${f(cx - 28 * s)} ${f(by + 10 * s)} Z" fill="url(#${uid}-robe)" stroke="${ink}" stroke-width="${sw(2.2)}"/>
      <line x1="${f(cx - 12 * s)}" y1="${f(by + 24 * s)}" x2="${f(cx - 4 * s)}" y2="${f(by + 54 * s)}" stroke="url(#${uid}-gold)" stroke-width="${sw(4)}"/>
      <line x1="${f(cx + 12 * s)}" y1="${f(by + 24 * s)}" x2="${f(cx + 20 * s)}" y2="${f(by + 54 * s)}" stroke="url(#${uid}-gold)" stroke-width="${sw(4)}"/>
    `);
  }

  // 3. Aquatic (Matsya fish & Kurma tortoise)
  if (rec.archetype === "aquatic") {
    const cy = floorY - 110 * s;
    const ripples = `<ellipse cx="${f(cx)}" cy="${f(floorY - 10 * s)}" rx="${f(114 * s)}" ry="${f(18 * s)}" fill="none" stroke="#c89226" stroke-width="${sw(2.2)}" opacity="0.82"/>
      <ellipse cx="${f(cx)}" cy="${f(floorY - 10 * s)}" rx="${f(82 * s)}" ry="${f(12 * s)}" fill="none" stroke="#9e6d14" stroke-width="${sw(1.6)}" opacity="0.68"/>`;
    if (rec.species === "tortoise") {
      return wrap(`
        ${ripples}
        <path d="M ${f(cx - 88 * s)} ${f(cy + 16 * s)} A ${f(88 * s)} ${f(66 * s)} 0 0 1 ${f(cx + 88 * s)} ${f(cy + 16 * s)} Z" fill="url(#${uid}-robe)" stroke="url(#${uid}-gold)" stroke-width="${sw(3)}"/>
        <ellipse cx="${f(cx - 34 * s)}" cy="${f(cy - 18 * s)}" rx="${f(14 * s)}" ry="${f(12 * s)}" fill="${robeHi}" stroke="${ink}" stroke-width="${sw(1.5)}"/>
        <ellipse cx="${f(cx)}" cy="${f(cy - 26 * s)}" rx="${f(16 * s)}" ry="${f(14 * s)}" fill="${robeHi}" stroke="${ink}" stroke-width="${sw(1.5)}"/>
        <ellipse cx="${f(cx + 34 * s)}" cy="${f(cy - 18 * s)}" rx="${f(14 * s)}" ry="${f(12 * s)}" fill="${robeHi}" stroke="${ink}" stroke-width="${sw(1.5)}"/>
        <ellipse cx="${f(cx + 84 * s)}" cy="${f(cy + 6 * s)}" rx="${f(22 * s)}" ry="${f(16 * s)}" fill="url(#${uid}-skin)" stroke="${ink}" stroke-width="${sw(2)}"/>
        <circle cx="${f(cx + 92 * s)}" cy="${f(cy + 2 * s)}" r="${f(3 * s)}" fill="${ink}"/>
      `);
    }
    return wrap(`
      ${ripples}
      <polygon points="${f(cx - 72 * s)},${f(cy)} ${f(cx - 134 * s)},${f(cy - 54 * s)} ${f(cx - 116 * s)},${f(cy)} ${f(cx - 134 * s)},${f(cy + 54 * s)}" fill="url(#${uid}-trim)" stroke="${ink}" stroke-width="${sw(2)}"/>
      <polygon points="${f(cx - 18 * s)},${f(cy - 44 * s)} ${f(cx + 4 * s)},${f(cy - 88 * s)} ${f(cx + 28 * s)},${f(cy - 40 * s)}" fill="url(#${uid}-gold)" stroke="${ink}" stroke-width="${sw(1.8)}"/>
      <ellipse cx="${f(cx)}" cy="${f(cy)}" rx="${f(86 * s)}" ry="${f(48 * s)}" fill="url(#${uid}-robe)" stroke="url(#${uid}-gold)" stroke-width="${sw(3)}"/>
      <path d="M ${f(cx - 24 * s)} ${f(cy - 18 * s)} Q ${f(cx)} ${f(cy - 6 * s)} ${f(cx - 24 * s)} ${f(cy + 8 * s)}" fill="none" stroke="${robeSh}" stroke-width="${sw(1.8)}"/>
      <path d="M ${f(cx + 2 * s)} ${f(cy - 22 * s)} Q ${f(cx + 22 * s)} ${f(cy - 6 * s)} ${f(cx + 2 * s)} ${f(cy + 12 * s)}" fill="none" stroke="${robeSh}" stroke-width="${sw(1.8)}"/>
      <circle cx="${f(cx + 50 * s)}" cy="${f(cy - 10 * s)}" r="${f(7 * s)}" fill="#faf0d6" stroke="${ink}" stroke-width="${sw(1.5)}"/>
      <circle cx="${f(cx + 52 * s)}" cy="${f(cy - 10 * s)}" r="${f(3 * s)}" fill="${ink}"/>
      <polygon points="${f(cx + 40 * s)},${f(cy - 46 * s)} ${f(cx + 66 * s)},${f(cy - 46 * s)} ${f(cx + 53 * s)},${f(cy - 76 * s)}" fill="url(#${uid}-gold)" stroke="${ink}" stroke-width="${sw(1.5)}"/>
    `);
  }

  // 4. Quadruped Beasts (Bull/Nandi, Elephant/Airavata, Horse/Uchchaihshravas, Lion, Deer, Dog)
  if (rec.archetype === "beast_animal") {
    const sp = rec.species || "deer";
    const by = floorY - 106 * s;
    const hx = cx + 80 * s, hy = by - 48 * s;
    let headExtras = "";
    if (sp === "dog") {
      headExtras = `<polygon points="${f(hx - 10 * s)},${f(hy - 18 * s)} ${f(hx - 2 * s)},${f(hy - 48 * s)} ${f(hx + 8 * s)},${f(hy - 20 * s)}" fill="${robeBase}" stroke="${ink}" stroke-width="${sw(1.6)}"/>
        <polygon points="${f(hx + 12 * s)},${f(hy - 6 * s)} ${f(hx + 46 * s)},${f(hy + 2 * s)} ${f(hx + 40 * s)},${f(hy + 14 * s)} ${f(hx + 10 * s)},${f(hy + 14 * s)}" fill="${robeBase}" stroke="${ink}" stroke-width="${sw(1.6)}"/>
        <line x1="${f(hx - 16 * s)}" y1="${f(hy + 18 * s)}" x2="${f(hx + 10 * s)}" y2="${f(hy + 24 * s)}" stroke="url(#${uid}-gold)" stroke-width="${sw(5)}"/>`;
    } else if (sp === "bull" || sp === "buffalo") {
      headExtras = `<path d="M ${f(hx)} ${f(hy - 18 * s)} Q ${f(hx - 28 * s)} ${f(hy - 58 * s)} ${f(hx - 52 * s)} ${f(hy - 30 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(8.5)}" stroke-linecap="round"/>
        <path d="M ${f(hx)} ${f(hy - 18 * s)} Q ${f(hx - 28 * s)} ${f(hy - 58 * s)} ${f(hx - 52 * s)} ${f(hy - 30 * s)}" fill="none" stroke="#faf0d6" stroke-width="${sw(5.2)}" stroke-linecap="round"/>`;
    } else if (sp === "elephant") {
      headExtras = `<ellipse cx="${f(hx - 18 * s)}" cy="${f(hy + 2 * s)}" rx="${f(14 * s)}" ry="${f(22 * s)}" fill="${robeSh}" stroke="${ink}" stroke-width="${sw(1.6)}"/>
        <path d="M ${f(hx + 18 * s)} ${f(hy)} Q ${f(hx + 48 * s)} ${f(hy + 42 * s)} ${f(hx + 28 * s)} ${f(hy + 78 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(15)}" stroke-linecap="round"/>
        <path d="M ${f(hx + 18 * s)} ${f(hy)} Q ${f(hx + 48 * s)} ${f(hy + 42 * s)} ${f(hx + 28 * s)} ${f(hy + 78 * s)}" fill="none" stroke="${robeBase}" stroke-width="${sw(10.5)}" stroke-linecap="round"/>
        <path d="M ${f(hx + 16 * s)} ${f(hy + 14 * s)} Q ${f(hx + 34 * s)} ${f(hy + 26 * s)} ${f(hx + 44 * s)} ${f(hy + 16 * s)}" fill="none" stroke="#faf0d6" stroke-width="${sw(4)}" stroke-linecap="round"/>`;
    } else if (sp === "horse") {
      headExtras = `<polygon points="${f(hx + 14 * s)},${f(hy - 12 * s)} ${f(hx + 48 * s)},${f(hy + 14 * s)} ${f(hx + 12 * s)},${f(hy + 22 * s)}" fill="${robeBase}" stroke="${ink}" stroke-width="${sw(1.6)}"/>
        <polygon points="${f(hx - 10 * s)},${f(hy - 22 * s)} ${f(hx - 38 * s)},${f(hy - 6 * s)} ${f(hx - 26 * s)},${f(hy + 18 * s)}" fill="${trimBase}" stroke="${ink}" stroke-width="${sw(1.6)}"/>`;
    } else if (sp === "deer") {
      headExtras = `<path d="M ${f(hx - 2 * s)} ${f(hy - 22 * s)} L ${f(hx - 16 * s)} ${f(hy - 68 * s)} M ${f(hx - 8 * s)} ${f(hy - 44 * s)} L ${f(hx + 14 * s)} ${f(hy - 58 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(3.5)}" stroke-linecap="round"/>`;
    } else if (sp === "lion") {
      for (let i = 0; i < 8; i++) {
        const a = (i * Math.PI * 2) / 8;
        headExtras += `<circle cx="${f(hx + Math.cos(a) * 26 * s)}" cy="${f(hy + Math.sin(a) * 26 * s)}" r="${f(11 * s)}" fill="${trimBase}" stroke="${ink}" stroke-width="${sw(1.4)}"/>`;
      }
    }

    const saddle = ["bull", "buffalo", "horse", "elephant"].includes(sp)
      ? `<rect x="${f(cx - 38 * s)}" y="${f(by - 42 * s)}" width="${f(76 * s)}" height="${f(44 * s)}" rx="${f(10 * s)}" fill="url(#${uid}-trim)" stroke="url(#${uid}-gold)" stroke-width="${sw(2)}"/>`
      : "";
    const hump = sp === "bull"
      ? `<ellipse cx="${f(cx + 36 * s)}" cy="${f(by - 38 * s)}" rx="${f(22 * s)}" ry="${f(16 * s)}" fill="url(#${uid}-robe)" stroke="${ink}" stroke-width="${sw(2)}"/>`
      : "";

    const legs = [
      { x: -56, dx: -4, c: robeSh }, { x: -34, dx: 2, c: robeBase },
      { x: 32, dx: -2, c: robeSh }, { x: 54, dx: 4, c: robeBase },
    ].map((l) => `<path d="M ${f(cx + l.x * s)} ${f(by + 16 * s)} Q ${f(cx + (l.x + l.dx) * s)} ${f((by + floorY) * 0.52)} ${f(cx + l.x * s)} ${f(floorY - 4 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(15)}" stroke-linecap="round"/>
      <path d="M ${f(cx + l.x * s)} ${f(by + 16 * s)} Q ${f(cx + (l.x + l.dx) * s)} ${f((by + floorY) * 0.52)} ${f(cx + l.x * s)} ${f(floorY - 4 * s)}" fill="none" stroke="${l.c}" stroke-width="${sw(10)}" stroke-linecap="round"/>
      <ellipse cx="${f(cx + l.x * s)}" cy="${f(floorY - 2 * s)}" rx="${f(7 * s)}" ry="${f(3.5 * s)}" fill="#261c18" stroke="${ink}" stroke-width="${sw(1.2)}"/>`).join("");

    return wrap(`
      <ellipse cx="${f(cx)}" cy="${f(floorY)}" rx="${f(98 * s)}" ry="${f(15 * s)}" fill="url(#${uid}-shadow)"/>
      <path d="M ${f(cx - 76 * s)} ${f(by - 10 * s)} Q ${f(cx - 106 * s)} ${f(by + 10 * s)} ${f(cx - 98 * s)} ${f(by + 30 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(6)}" stroke-linecap="round"/>
      ${legs}
      ${hump}
      <ellipse cx="${f(cx)}" cy="${f(by)}" rx="${f(82 * s)}" ry="${f(42 * s)}" fill="url(#${uid}-robe)" stroke="${ink}" stroke-width="${sw(2.2)}"/>
      ${saddle}
      <polygon points="${f(cx + 44 * s)},${f(by - 20 * s)} ${f(hx - 14 * s)},${f(hy + 14 * s)} ${f(hx + 14 * s)},${f(hy + 10 * s)} ${f(cx + 68 * s)},${f(by + 4 * s)}" fill="url(#${uid}-robe)" stroke="${ink}" stroke-width="${sw(2)}"/>
      ${headExtras}
      <circle cx="${f(hx)}" cy="${f(hy)}" r="${f(25 * s)}" fill="url(#${uid}-robe)" stroke="${ink}" stroke-width="${sw(2.2)}"/>
      <circle cx="${f(hx + 11 * s)}" cy="${f(hy - 6 * s)}" r="${f(3.2 * s)}" fill="${ink}"/>
    `);
  }

  // 5. Humanoid Archetypes (9 distinct proportions, poses, draperies & arm counts)
  const arch = rec.archetype || "royal_monarch";
  const hg = rec.headgear || "none";
  const isMeditate = arch === "ascetic_sage" && rec.pose === "meditate";
  const isArcher = arch === "hero_archer";
  const isFemale = Boolean(rec.is_female || arch === "woman_grace" || arch === "elder_woman");
  const cy = isMeditate ? floorY - 44 * s : floorY - 148 * s;
  const ty = cy - (arch === "child_innocent" ? 70 : 88) * s;
  const headR = (arch === "child_innocent" ? 31 : (arch === "asura_giant" ? 30 : 27)) * s;
  const headY = ty - headR * 1.18;
  const shW = arch === "asura_giant" ? 54 * s : (isFemale ? 33 * s : (arch === "child_innocent" ? 32 * s : 42 * s));
  const waistW = isFemale ? 22 * s : (arch === "asura_giant" ? 36 * s : 30 * s);

  const halo = showHalo
    ? `<g>
        <circle cx="${f(cx)}" cy="${f(headY)}" r="${f(76 * s)}" fill="url(#${uid}-aura)"/>
        <circle cx="${f(cx)}" cy="${f(headY)}" r="${f(58 * s)}" fill="none" stroke="url(#${uid}-gold)" stroke-width="${sw(2.2)}" stroke-dasharray="5 4"/>
      </g>`
    : "";

  const { backHair, headgearSvg } = drawHairAndHeadgearSvg(rec, cx, headY, headR, s, uid);

  const tail = rec.headgear === "vanara"
    ? `<path d="M ${f(cx - 20 * s)} ${f(cy + 10 * s)} Q ${f(cx - 98 * s)} ${f(cy - 68 * s)} ${f(cx - 62 * s)} ${f(cy - 156 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(14)}" stroke-linecap="round"/>
       <path d="M ${f(cx - 20 * s)} ${f(cy + 10 * s)} Q ${f(cx - 98 * s)} ${f(cy - 68 * s)} ${f(cx - 62 * s)} ${f(cy - 156 * s)}" fill="none" stroke="${skinSh}" stroke-width="${sw(8.5)}" stroke-linecap="round"/>`
    : "";

  const capeSvg = (rec.has_cape || arch === "deity_cosmic" || arch === "royal_monarch" || arch === "asura_giant")
    ? `<path d="M ${f(cx - 18 * s)} ${f(ty + 8 * s)} Q ${f(cx - 88 * s)} ${f(cy - 6 * s)} ${f(cx - 72 * s)} ${f(floorY - 10 * s)} Q ${f(cx - 38 * s)} ${f(floorY - 4 * s)} ${f(cx - 14 * s)} ${f(floorY - 10 * s)} Z" fill="${robeSh}" stroke="${ink}" stroke-width="${sw(1.8)}"/>`
    : "";

  let lowerSvg = "";
  if (isMeditate) {
    lowerSvg = `<g>
      <ellipse cx="${f(cx)}" cy="${f(floorY - 12 * s)}" rx="${f(76 * s)}" ry="${f(18 * s)}" fill="url(#${uid}-gold)" stroke="${ink}" stroke-width="${sw(1.8)}"/>
      <path d="M ${f(cx - 68 * s)} ${f(floorY - 14 * s)} Q ${f(cx - 74 * s)} ${f(floorY - 44 * s)} ${f(cx - 30 * s)} ${f(floorY - 44 * s)} L ${f(cx + 30 * s)} ${f(floorY - 44 * s)} Q ${f(cx + 74 * s)} ${f(floorY - 44 * s)} ${f(cx + 68 * s)} ${f(floorY - 14 * s)} Z" fill="url(#${uid}-robe)" stroke="${ink}" stroke-width="${sw(2.2)}"/>
      <ellipse cx="${f(cx - 36 * s)}" cy="${f(floorY - 22 * s)}" rx="${f(26 * s)}" ry="${f(12 * s)}" fill="url(#${uid}-trim)" stroke="${ink}" stroke-width="${sw(1.5)}"/>
      <ellipse cx="${f(cx + 36 * s)}" cy="${f(floorY - 22 * s)}" rx="${f(26 * s)}" ry="${f(12 * s)}" fill="url(#${uid}-trim)" stroke="${ink}" stroke-width="${sw(1.5)}"/>
    </g>`;
  } else if (isFemale) {
    lowerSvg = `<g>
      <path d="M ${f(cx - waistW * 1.15)} ${f(cy - 2 * s)} Q ${f(cx - shW * 1.55)} ${f(cy + 70 * s)} ${f(cx - shW * 1.65)} ${f(floorY - 6 * s)} L ${f(cx + shW * 1.65)} ${f(floorY - 6 * s)} Q ${f(cx + shW * 1.55)} ${f(cy + 70 * s)} ${f(cx + waistW * 1.15)} ${f(cy - 2 * s)} Z" fill="url(#${uid}-robe)" stroke="${ink}" stroke-width="${sw(2.1)}"/>
      <line x1="${f(cx - 14 * s)}" y1="${f(cy + 8 * s)}" x2="${f(cx - 24 * s)}" y2="${f(floorY - 20 * s)}" stroke="${robeSh}" stroke-width="${sw(2.5)}"/>
      <line x1="${f(cx)}" y1="${f(cy + 8 * s)}" x2="${f(cx)}" y2="${f(floorY - 20 * s)}" stroke="${robeSh}" stroke-width="${sw(2.5)}"/>
      <line x1="${f(cx + 14 * s)}" y1="${f(cy + 8 * s)}" x2="${f(cx + 24 * s)}" y2="${f(floorY - 20 * s)}" stroke="${robeSh}" stroke-width="${sw(2.5)}"/>
      <rect x="${f(cx - shW * 1.64)}" y="${f(floorY - 18 * s)}" width="${f(shW * 3.28)}" height="${f(12 * s)}" rx="${f(2 * s)}" fill="url(#${uid}-gold)" stroke="${ink}" stroke-width="${sw(1.6)}"/>
      <ellipse cx="${f(cx - 18 * s)}" cy="${f(floorY - 2 * s)}" rx="${f(11 * s)}" ry="${f(5 * s)}" fill="${skinSh}" stroke="${ink}" stroke-width="${sw(1.4)}"/>
      <ellipse cx="${f(cx + 18 * s)}" cy="${f(floorY - 2 * s)}" rx="${f(11 * s)}" ry="${f(5 * s)}" fill="${skinBase}" stroke="${ink}" stroke-width="${sw(1.4)}"/>
    </g>`;
  } else if (isArcher) {
    lowerSvg = `<g>
      <path d="M ${f(cx - 18 * s)} ${f(cy + 44 * s)} L ${f(cx - 42 * s)} ${f(floorY - 6 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(20)}" stroke-linecap="round"/>
      <path d="M ${f(cx - 18 * s)} ${f(cy + 44 * s)} L ${f(cx - 42 * s)} ${f(floorY - 6 * s)}" fill="none" stroke="${skinSh}" stroke-width="${sw(14)}" stroke-linecap="round"/>
      <path d="M ${f(cx + 18 * s)} ${f(cy + 44 * s)} L ${f(cx + 42 * s)} ${f(floorY - 6 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(20)}" stroke-linecap="round"/>
      <path d="M ${f(cx + 18 * s)} ${f(cy + 44 * s)} L ${f(cx + 42 * s)} ${f(floorY - 6 * s)}" fill="none" stroke="url(#${uid}-skin)" stroke-width="${sw(14)}" stroke-linecap="round"/>
      <ellipse cx="${f(cx - 42 * s)}" cy="${f(floorY - 2 * s)}" rx="${f(13 * s)}" ry="${f(5.5 * s)}" fill="${skinSh}" stroke="${ink}" stroke-width="${sw(1.5)}"/>
      <ellipse cx="${f(cx + 46 * s)}" cy="${f(floorY - 2 * s)}" rx="${f(13 * s)}" ry="${f(5.5 * s)}" fill="${skinBase}" stroke="${ink}" stroke-width="${sw(1.5)}"/>
      <path d="M ${f(cx - 38 * s)} ${f(cy - 2 * s)} L ${f(cx + 38 * s)} ${f(cy - 2 * s)} L ${f(cx + 62 * s)} ${f(cy + 78 * s)} L ${f(cx - 58 * s)} ${f(cy + 78 * s)} Z" fill="url(#${uid}-robe)" stroke="${ink}" stroke-width="${sw(2)}"/>
      <rect x="${f(cx - 58 * s)}" y="${f(cy + 67 * s)}" width="${f(120 * s)}" height="${f(11 * s)}" fill="url(#${uid}-gold)" stroke="${ink}" stroke-width="${sw(1.5)}"/>
    </g>`;
  } else {
    lowerSvg = `<g>
      <path d="M ${f(cx - 18 * s)} ${f(cy + 46 * s)} L ${f(cx - 20 * s)} ${f(floorY - 6 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(20)}" stroke-linecap="round"/>
      <path d="M ${f(cx - 18 * s)} ${f(cy + 46 * s)} L ${f(cx - 20 * s)} ${f(floorY - 6 * s)}" fill="none" stroke="${skinSh}" stroke-width="${sw(14)}" stroke-linecap="round"/>
      <path d="M ${f(cx + 18 * s)} ${f(cy + 46 * s)} L ${f(cx + 20 * s)} ${f(floorY - 6 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(20)}" stroke-linecap="round"/>
      <path d="M ${f(cx + 18 * s)} ${f(cy + 46 * s)} L ${f(cx + 20 * s)} ${f(floorY - 6 * s)}" fill="none" stroke="url(#${uid}-skin)" stroke-width="${sw(14)}" stroke-linecap="round"/>
      <ellipse cx="${f(cx - 20 * s)}" cy="${f(floorY - 2 * s)}" rx="${f(12 * s)}" ry="${f(5.5 * s)}" fill="${skinSh}" stroke="${ink}" stroke-width="${sw(1.4)}"/>
      <ellipse cx="${f(cx + 22 * s)}" cy="${f(floorY - 2 * s)}" rx="${f(12 * s)}" ry="${f(5.5 * s)}" fill="${skinBase}" stroke="${ink}" stroke-width="${sw(1.4)}"/>
      <path d="M ${f(cx - shW * 0.85)} ${f(cy - 2 * s)} L ${f(cx + shW * 0.85)} ${f(cy - 2 * s)} L ${f(cx + shW * 1.15)} ${f(cy + 80 * s)} Q ${f(cx)} ${f(cy + 88 * s)} ${f(cx - shW * 1.15)} ${f(cy + 80 * s)} Z" fill="url(#${uid}-robe)" stroke="${ink}" stroke-width="${sw(2.1)}"/>
      <path d="M ${f(cx - shW * 1.12)} ${f(cy + 70 * s)} Q ${f(cx)} ${f(cy + 78 * s)} ${f(cx + shW * 1.12)} ${f(cy + 70 * s)}" fill="none" stroke="url(#${uid}-gold)" stroke-width="${sw(6)}"/>
    </g>`;
  }

  const [backLeftProp, backRightProp] = resolveBackArmProps(rec);
  let extraArms = "";
  if (rec.arms >= 4) {
    const pairs = [
      { spread: 1.98, lift: 80, lp: backLeftProp, rp: backRightProp },
    ];
    if (rec.arms >= 6) pairs.push({ spread: 2.52, lift: 32, lp: "lotus", rp: "sword" });
    if (rec.arms >= 8) pairs.push({ spread: 2.74, lift: -16, lp: "bow", rp: "mace" });
    if (rec.arms >= 10) pairs.push({ spread: 2.58, lift: -62, lp: "vajra", rp: "parashu" });
    extraArms = `<g stroke-linecap="round" stroke-linejoin="round">` + pairs.map((p) => `
      <path d="M ${f(cx - shW * 0.82)} ${f(ty + 18 * s)} Q ${f(cx - shW * (p.spread * 0.84))} ${f(ty + (18 - p.lift * 0.45) * s)} ${f(cx - shW * p.spread)} ${f(ty - p.lift * s)}" fill="none" stroke="${ink}" stroke-width="${sw(15)}"/>
      <path d="M ${f(cx - shW * 0.82)} ${f(ty + 18 * s)} Q ${f(cx - shW * (p.spread * 0.84))} ${f(ty + (18 - p.lift * 0.45) * s)} ${f(cx - shW * p.spread)} ${f(ty - p.lift * s)}" fill="none" stroke="${skinSh}" stroke-width="${sw(9.5)}"/>
      <circle cx="${f(cx - shW * p.spread)}" cy="${f(ty - p.lift * s)}" r="${f(5.8 * s)}" fill="${skinSh}" stroke="${ink}" stroke-width="${sw(1.3)}"/>
      ${drawPropSvg(p.lp, cx - shW * p.spread, ty - (p.lift + 2) * s, s * 0.78, uid, -1)}
      <path d="M ${f(cx + shW * 0.82)} ${f(ty + 18 * s)} Q ${f(cx + shW * (p.spread * 0.84))} ${f(ty + (18 - p.lift * 0.45) * s)} ${f(cx + shW * p.spread)} ${f(ty - p.lift * s)}" fill="none" stroke="${ink}" stroke-width="${sw(15)}"/>
      <path d="M ${f(cx + shW * 0.82)} ${f(ty + 18 * s)} Q ${f(cx + shW * (p.spread * 0.84))} ${f(ty + (18 - p.lift * 0.45) * s)} ${f(cx + shW * p.spread)} ${f(ty - p.lift * s)}" fill="none" stroke="${skinSh}" stroke-width="${sw(9.5)}"/>
      <circle cx="${f(cx + shW * p.spread)}" cy="${f(ty - p.lift * s)}" r="${f(5.8 * s)}" fill="${skinBase}" stroke="${ink}" stroke-width="${sw(1.3)}"/>
      ${drawPropSvg(p.rp, cx + shW * p.spread, ty - (p.lift + 2) * s, s * 0.78, uid, 1)}
    `).join("") + `</g>`;
  }

  const backArm = `<g stroke-linecap="round" stroke-linejoin="round">
    <path d="M ${f(cx - shW * 0.80)} ${f(ty + 16 * s)} Q ${f(cx - shW * 1.18)} ${f(ty + 48 * s)} ${f(cx - shW * 1.04)} ${f(cy - 2 * s)}" fill="none" stroke="${ink}" stroke-width="${sw(15)}"/>
    <path d="M ${f(cx - shW * 0.80)} ${f(ty + 16 * s)} Q ${f(cx - shW * 1.18)} ${f(ty + 48 * s)} ${f(cx - shW * 1.04)} ${f(cy - 2 * s)}" fill="none" stroke="${skinSh}" stroke-width="${sw(9.5)}"/>
    <circle cx="${f(cx - shW * 1.04)}" cy="${f(cy - 2 * s)}" r="${f(6 * s)}" fill="${skinSh}" stroke="${ink}" stroke-width="${sw(1.4)}"/>
  </g>`;

  const frontHandX = isArcher ? cx + shW * 1.72 : cx + shW * 1.48;
  const frontHandY = isArcher ? ty + 6 * s : ty + 20 * s;

  const frontArm = `<g stroke-linecap="round" stroke-linejoin="round">
    <path d="M ${f(cx + shW * 0.80)} ${f(ty + 16 * s)} Q ${f(cx + shW * 1.24)} ${f(ty + 46 * s)} ${f(frontHandX)} ${f(frontHandY)}" fill="none" stroke="${ink}" stroke-width="${sw(15.5)}"/>
    <path d="M ${f(cx + shW * 0.80)} ${f(ty + 16 * s)} Q ${f(cx + shW * 1.24)} ${f(ty + 46 * s)} ${f(frontHandX)} ${f(frontHandY)}" fill="none" stroke="url(#${uid}-skin)" stroke-width="${sw(10)}"/>
    <circle cx="${f(frontHandX)}" cy="${f(frontHandY)}" r="${f(6.5 * s)}" fill="${skinBase}" stroke="${ink}" stroke-width="${sw(1.4)}"/>
  </g>`;

  const torsoFill = isFemale ? `url(#${uid}-trim)` : `url(#${uid}-skin)`;
  const torso = `<path d="M ${f(cx - shW)} ${f(ty + 8 * s)} Q ${f(cx)} ${f(ty - 2 * s)} ${f(cx + shW)} ${f(ty + 8 * s)} Q ${f(cx + shW * 0.86)} ${f(cy * 0.5 + ty * 0.5)} ${f(cx + waistW)} ${f(cy - 4 * s)} L ${f(cx - waistW)} ${f(cy - 4 * s)} Q ${f(cx - shW * 0.86)} ${f(cy * 0.5 + ty * 0.5)} ${f(cx - shW)} ${f(ty + 8 * s)} Z" fill="${torsoFill}" stroke="${ink}" stroke-width="${sw(2.1)}"/>`;

  const necklace = (arch === "royal_monarch" || arch === "deity_cosmic" || isFemale)
    ? `<path d="M ${f(cx - shW * 0.55)} ${f(ty + 6 * s)} Q ${f(cx)} ${f(ty + 28 * s)} ${f(cx + shW * 0.55)} ${f(ty + 6 * s)}" fill="none" stroke="url(#${uid}-gold)" stroke-width="${sw(4.2)}" stroke-linecap="round"/>`
    : "";

  const sash = `<path d="M ${f(cx - shW * 0.58)} ${f(ty + 8 * s)} Q ${f(cx)} ${f(ty + 44 * s)} ${f(cx + waistW * 0.85)} ${f(cy - 8 * s)}" fill="none" stroke="${isFemale ? "url(#" + uid + "-gold)" : "url(#" + uid + "-trim)"}" stroke-width="${sw(6.2)}" stroke-linecap="round"/>`;

  const belt = `<rect x="${f(cx - waistW * 1.25)}" y="${f(cy - 10 * s)}" width="${f(waistW * 2.5)}" height="${f(13 * s)}" rx="${f(6 * s)}" fill="url(#${uid}-gold)" stroke="${ink}" stroke-width="${sw(1.6)}"/>`;

  const neck = `<rect x="${f(cx - 8.5 * s)}" y="${f(headY + headR * 0.65)}" width="${f(17 * s)}" height="${f(ty + 10 * s - (headY + headR * 0.65))}" fill="${skinSh}" stroke="${ink}" stroke-width="${sw(1.6)}"/>`;

  const head = !["elephant", "horse", "boar"].includes(hg)
    ? `<circle cx="${f(cx)}" cy="${f(headY)}" r="${f(headR)}" fill="url(#${uid}-skin)" stroke="${ink}" stroke-width="${sw(2.2)}"/>`
    : "";

  const earrings = (arch !== "child_innocent" && !["elephant", "horse", "boar"].includes(hg))
    ? `<circle cx="${f(cx - headR * 0.94)}" cy="${f(headY + 6 * s)}" r="${f(3.8 * s)}" fill="url(#${uid}-gold)" stroke="${ink}" stroke-width="${sw(1.2)}"/>
       <circle cx="${f(cx + headR * 0.94)}" cy="${f(headY + 6 * s)}" r="${f(3.8 * s)}" fill="url(#${uid}-gold)" stroke="${ink}" stroke-width="${sw(1.2)}"/>`
    : "";

  const faceSvg = !["elephant", "horse", "boar"].includes(hg)
    ? drawFaceSvg(rec, cx, headY, headR, s, uid)
    : "";

  const pedestalSvg = drawPedestalSvg(pedestal, cx, floorY, s, uid, rec.arms || 2);
  return wrap(`
    <g data-part="shadow"><ellipse cx="${f(cx)}" cy="${f(floorY)}" rx="${f(72 * s)}" ry="${f(14 * s)}" fill="url(#${uid}-shadow)"/></g>
    ${pedestalSvg ? `<g data-part="pedestal">${pedestalSvg}</g>` : ""}
    ${halo ? `<g data-part="halo" data-pivot="${f(cx)} ${f(headY)}">${halo}</g>` : ""}
    ${capeSvg ? `<g data-part="cape" data-pivot="${f(cx - 18 * s)} ${f(ty + 8 * s)}">${capeSvg}</g>` : ""}
    ${tail ? `<g data-part="tail" data-pivot="${f(cx - 20 * s)} ${f(cy + 10 * s)}">${tail}</g>` : ""}
    ${backHair ? `<g data-part="hair-back">${backHair}</g>` : ""}
    <g data-part="lower">${lowerSvg}</g>
    ${extraArms ? `<g data-part="arms-back" data-pivot="${f(cx)} ${f(ty + 18 * s)}">${extraArms}</g>` : ""}
    <g data-part="arm-left" data-pivot="${f(cx - shW * 0.80)} ${f(ty + 16 * s)}">${backArm}</g>
    <g data-part="torso">${torso}${sash}${necklace}</g>
    <g data-part="belt">${belt}</g>
    <g data-part="neck">${neck}</g>
    <g data-part="head" data-pivot="${f(cx)} ${f(ty + 8 * s)}">${head}${earrings}<g data-part="face">${faceSvg}</g>${headgearSvg ? `<g data-part="headgear">${headgearSvg}</g>` : ""}</g>
    <g data-part="arm-right" data-pivot="${f(cx + shW * 0.80)} ${f(ty + 16 * s)}">${frontArm}</g>
    ${rec.prop && rec.prop !== "none" ? `<g data-part="prop" data-pivot="${f(frontHandX)} ${f(frontHandY)}">${drawPropSvg(rec.prop, frontHandX, frontHandY, s, uid, 1)}</g>` : ""}
  `);
}

function renderSceneSvg(items = [], opts = {}) {
  const width = Number(opts.width || 1080);
  const height = Number(opts.height || 640);
  const background = opts.background || "#1b1412";
  const title = escapeXml(opts.title || "Mythopedia Scene");
  const slotW = width / Math.max(1, items.length);
  const defs = [];
  const layers = items.map((item, i) => {
    const rec = item.character || item;
    const cw = Number(item.width || Math.min(360, slotW * 1.05));
    const ch = Number(item.height || height * 0.9);
    const svg = renderCharacterSvg(rec, {
      width: cw,
      height: ch,
      background: "transparent",
      facing: item.facing !== undefined ? item.facing : (i >= items.length / 2 ? -1 : 1),
      pedestal: item.pedestal || "none",
      halo: item.halo,
    });
    const dm = svg.match(/<defs>[\s\S]*?<\/defs>/);
    if (dm) defs.push(dm[0].replace(/^<defs>|<\/defs>$/g, ""));
    const inner = svg.replace(/^<svg[^>]*><title>[\s\S]*?<\/title><defs>[\s\S]*?<\/defs>/, "").replace(/<\/svg>$/, "");
    const x = item.x !== undefined ? Number(item.x) - cw / 2 : slotW * i + (slotW - cw) / 2;
    const y = item.y !== undefined ? Number(item.y) - ch : height - ch - 12;
    const sc = Number(item.scale || 1);
    const face = item.facing !== undefined ? (item.facing === -1 || item.facing === "left" ? -1 : 1) : (i >= items.length / 2 ? -1 : 1);
    return `<g data-character="${escapeXml(rec.name)}" data-facing="${face}" transform="translate(${f(x)} ${f(y)}) scale(${f(sc)})">${inner}</g>`;
  }).join("");
  const bgRect = background !== "transparent" ? `<rect width="${width}" height="${height}" fill="${escapeXml(background)}"/>` : "";
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" role="img" aria-label="${title}"><title>${title}</title><defs>${defs.join("")}</defs>${bgRect}${layers}</svg>`;
}

module.exports = { renderCharacterSvg, renderSceneSvg };
