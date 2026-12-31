import { renderCharacterSvg } from "./svg.mjs";

const ATTRS = ["name", "width", "height", "bg", "facing", "pedestal", "halo", "catalog-url", "data-character"];
const catalogCache = new Map();

async function loadCatalog(url) {
  if (!catalogCache.has(url)) {
    catalogCache.set(
      url,
      fetch(url)
        .then((res) => {
          if (!res.ok) throw new Error(`HTTP ${res.status} loading ${url}`);
          return res.json();
        })
        .then((json) => {
          const list = Array.isArray(json) ? json : json.characters || [];
          const idx = new Map();
          for (const rec of list) {
            if (!rec || !rec.name) continue;
            idx.set(rec.name.toLowerCase(), rec);
            if (rec.name_hi) idx.set(rec.name_hi, rec);
            for (const al of rec.aliases || []) {
              const key = String(al).toLowerCase();
              if (!idx.has(key)) idx.set(key, rec);
            }
          }
          return idx;
        })
    );
  }
  return catalogCache.get(url);
}

export class MythopediaSpriteElement extends HTMLElement {
  static get observedAttributes() {
    return ATTRS;
  }

  constructor() {
    super();
    this._character = null;
    this._renderToken = 0;
  }

  get character() {
    return this._character;
  }

  set character(val) {
    this._character = val && typeof val === "object" ? val : null;
    if (this.isConnected) this.render();
  }

  connectedCallback() {
    this.render();
  }

  attributeChangedCallback() {
    if (this.isConnected) this.render();
  }

  async _resolveCharacter() {
    if (this._character) return this._character;
    const rawJson = this.getAttribute("data-character");
    if (rawJson) {
      return JSON.parse(rawJson);
    }
    const name = (this.getAttribute("name") || "").trim();
    if (!name) return null;
    const catalogUrl = this.getAttribute("catalog-url");
    if (catalogUrl) {
      const idx = await loadCatalog(catalogUrl);
      return idx.get(name.toLowerCase()) || idx.get(name) || null;
    }
    // Bundler / Node fallback when no catalog-url or inline character is supplied.
    const mod = await import("./index.mjs");
    return mod.getCharacter ? mod.getCharacter(name) : null;
  }

  async render() {
    const token = ++this._renderToken;
    const width = Number(this.getAttribute("width") || "240");
    const height = Number(this.getAttribute("height") || "320");
    const background = this.getAttribute("bg") || "transparent";
    const facingRaw = this.getAttribute("facing");
    const facing = facingRaw === "-1" || facingRaw === "left" ? -1 : 1;
    const pedestal = this.getAttribute("pedestal") || "none";
    const haloAttr = this.getAttribute("halo");
    const opts = { width, height, background, facing, pedestal };
    if (haloAttr !== null) opts.halo = haloAttr !== "false";
    try {
      const rec = await this._resolveCharacter();
      if (token !== this._renderToken) return;
      if (!rec) {
        const name = this.getAttribute("name") || "";
        if (name) this.textContent = `Character not found: ${name}`;
        return;
      }
      this.innerHTML = renderCharacterSvg(rec, opts);
    } catch (err) {
      if (token !== this._renderToken) return;
      this.textContent = err instanceof Error ? err.message : String(err);
    }
  }
}

if (typeof globalThis.customElements !== "undefined" && !globalThis.customElements.get("mythopedia-sprite")) {
  globalThis.customElements.define("mythopedia-sprite", MythopediaSpriteElement);
}
