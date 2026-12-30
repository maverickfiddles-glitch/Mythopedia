import { renderCharacterSvg } from "./index.mjs";

const ATTRS = ["name", "width", "height", "bg", "facing", "pedestal", "halo"];

export class MythopediaSpriteElement extends HTMLElement {
  static get observedAttributes() {
    return ATTRS;
  }

  connectedCallback() {
    this.render();
  }

  attributeChangedCallback() {
    if (this.isConnected) this.render();
  }

  render() {
    const name = this.getAttribute("name") || "";
    if (!name) return;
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
      this.innerHTML = renderCharacterSvg(name, opts);
    } catch (err) {
      this.textContent = err instanceof Error ? err.message : String(err);
    }
  }
}

if (typeof globalThis.customElements !== "undefined" && !globalThis.customElements.get("mythopedia-sprite")) {
  globalThis.customElements.define("mythopedia-sprite", MythopediaSpriteElement);
}
