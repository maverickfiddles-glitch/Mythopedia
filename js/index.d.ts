export type RGB = [number, number, number];
export type IconographyStatus = "scripture_verified" | "tradition_default";
export type PromptStyle = "miniature" | "cinematic" | "scroll" | "3d";
export type RelationDirection = "outgoing" | "incoming" | "both";

export interface CharacterRecord {
  readonly name: string;
  readonly tradition: string;
  readonly archetype: string;
  readonly role: string;
  readonly species: string;
  readonly is_female: boolean;
  readonly arms: number;
  readonly headgear: string;
  readonly prop: string;
  readonly facial: string;
  readonly expression: string;
  readonly hair_style: string;
  readonly has_cape: boolean;
  readonly pose: string;
  readonly scale: number;
  readonly skin: RGB;
  readonly robe: RGB;
  readonly trim: RGB;
  readonly verified_iconography: IconographyStatus | string;
  readonly attire_desc: string;
  readonly distinctive_features: string;
  readonly mount: string;
  readonly source: string;
  readonly bio: string;
  readonly deeds: readonly string[];
  readonly name_hi: string;
  readonly name_iast: string;
  readonly aliases: readonly string[];
  readonly pronunciation: string;
  readonly yuga: string;
  readonly race: string;
  readonly realm: string;
  readonly appearance_source: "scripture_verified" | "tradition_default" | "race_fallback" | string;
  readonly fallback_description: string;
  readonly weapons: readonly string[];
  readonly boons: readonly string[];
  readonly curses: readonly string[];
  readonly festivals: readonly string[];
  readonly symbolism: string;
  readonly reference_url: string;
  readonly entity_type?: "character" | "place" | "vahana_beast" | "concept" | string;
  readonly visual_description: string;
}

export interface RelationEdge {
  from: string;
  relation: string;
  relation_label: string;
  to: string;
  description: string;
  yuga: string;
  source: string;
  direction?: "outgoing" | "incoming";
}

export interface ListOptions {
  tradition?: string;
  yuga?: string;
  race?: string;
  realm?: string;
  archetype?: string;
  species?: string;
  is_female?: boolean;
  verifiedOnly?: boolean;
  limit?: number;
  offset?: number;
}

export interface SearchOptions {
  verifiedOnly?: boolean;
  limit?: number;
}

export interface CatalogStats {
  total: number;
  scripture_verified: number;
  tradition_default: number;
  with_deeds: number;
  with_devanagari: number;
  traditions: Record<string, number>;
  yugas: Record<string, number>;
  races: Record<string, number>;
  realms: Record<string, number>;
  appearance_sources: Record<string, number>;
  archetypes: Record<string, number>;
  species: Record<string, number>;
}

export interface FamilyTreeResult {
  root: string;
  depth: number;
  nodes: string[];
  edges: RelationEdge[];
  by_depth: Record<number, string[]>;
}

export interface ConnectionResult {
  found: boolean;
  from: string;
  to: string;
  hops: number;
  path: RelationEdge[];
  narrative?: string;
}

export interface TreeStats {
  linked_characters: number;
  total_edges: number;
  relations: Record<string, number>;
}

export interface EpisodeBundle {
  title: string;
  biome_hint: string;
  cast: CharacterRecord[];
  relations_between_cast: RelationEdge[];
  prompts: Record<string, string>;
  deeds_context: Record<string, string[]>;
}

export interface MythologyLibrary {
  getCharacter(name: string): CharacterRecord | null;
  listCharacters(opts?: ListOptions): CharacterRecord[];
  searchCharacters(query: string, opts?: SearchOptions): CharacterRecord[];
  resolveCast(storyTitle: string, script: string, sceneText?: string): CharacterRecord[];
  stats(): CatalogStats;
  getRelations(name: string, opts?: { relation?: string; direction?: RelationDirection }): RelationEdge[];
  getFamilyTree(root: string, opts?: { depth?: number; relations?: Iterable<string> }): FamilyTreeResult;
  findConnection(sourceName: string, targetName: string, opts?: { maxDepth?: number }): ConnectionResult;
  exportTreeMermaid(root: string, opts?: { depth?: number }): string;
  treeStats(): TreeStats;
  getPrompt(character: string | CharacterRecord, opts?: { style?: PromptStyle; action?: string }): string;
  getEpisodeBundle(title: string, script: string, opts?: { style?: PromptStyle }): EpisodeBundle;
  renderCharacterSvg(character: string | CharacterRecord, opts?: { width?: number; height?: number; background?: string; halo?: boolean; facing?: 1 | -1 | "left" | "right"; pedestal?: "none" | "lotus" | "arch" }): string;
  renderSceneSvg(items: Array<string | { character: string | CharacterRecord; x?: number; y?: number; width?: number; height?: number; scale?: number; facing?: 1 | -1 | "left" | "right"; pedestal?: "none" | "lotus" | "arch"; halo?: boolean }>, opts?: { width?: number; height?: number; background?: string; title?: string }): string;
}

export const getCharacter: MythologyLibrary["getCharacter"];
export const listCharacters: MythologyLibrary["listCharacters"];
export const searchCharacters: MythologyLibrary["searchCharacters"];
export const resolveCast: MythologyLibrary["resolveCast"];
export const stats: MythologyLibrary["stats"];
export const getRelations: MythologyLibrary["getRelations"];
export const getFamilyTree: MythologyLibrary["getFamilyTree"];
export const findConnection: MythologyLibrary["findConnection"];
export const exportTreeMermaid: MythologyLibrary["exportTreeMermaid"];
export const treeStats: MythologyLibrary["treeStats"];
export const getPrompt: MythologyLibrary["getPrompt"];
export const getEpisodeBundle: MythologyLibrary["getEpisodeBundle"];
export const version: string;
export const renderCharacterSvg: MythologyLibrary["renderCharacterSvg"];
export const renderSceneSvg: MythologyLibrary["renderSceneSvg"];

export function createMythologyLibrary(raw: { characters: unknown[]; relations: unknown[] }): MythologyLibrary;
export const rawCatalog: { characters: unknown[]; relations: unknown[]; [key: string]: unknown };

declare const lib: MythologyLibrary & {
  createMythologyLibrary: typeof createMythologyLibrary;
  rawCatalog: typeof rawCatalog;
};
export default lib;
