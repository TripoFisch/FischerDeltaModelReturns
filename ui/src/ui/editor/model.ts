// The model editor's model (#131): drawing and bookkeeping only. The model
// as its blocks (docs/contract.md): each reach's published geometry drawn as
// lines, nodes and meshes and tagged with the block that computes it; each
// block's laws and values from its descriptor (ui/public/blocks.json, written
// by tools/check_contract.py); and the edits, kept as a what-if
// specification (docs/format.md, "Model edits") for the runner to run on
// request once it can (#130).

import type { LineGeometry, MeshGeometry, NetworkGeometry } from "../../compute-interface/format";
import type { ModelVersion } from "../site";

export interface LawRow {
  process: string;
  name: string;
  profile?: boolean;
  extension?: boolean;
}
export interface ValueRow {
  name: string;
  sources: string[];
  note?: string;
  unit?: string;
  file?: string;
  at?: string;
  value?: unknown;
  summary?: string;
}
export interface PortRow {
  id: string;
  joins: string;
  role?: string;
  kind?: string;
  quantities?: string[];
  supplied?: Record<string, string>;
  note?: string;
}
export interface Block {
  id: string;
  type: string;
  dims: number;
  reach?: string;
  name?: string;
  kind?: string;
  note?: string;
  file: string;
  laws: LawRow[];
  values: ValueRow[];
  ports: PortRow[];
}
export interface Law {
  name: string;
  what: string;
  source: string;
  refs: string[];
}
export interface Blocks {
  contract: string;
  regions: Record<string, { name: string; blocks: Block[] }>;
  laws: Record<string, { kind?: string; what?: string; source?: string; external?: string }>;
  register: Record<string, Record<string, Law[]>>;
  profiles: string[];
}

/** The laws a block may choose for a process: its kind's and every kind's ("all"); for the vertical, the contract's profiles. */
export function choices(b: Blocks, block: Block, row: LawRow): Law[] {
  if (row.process === "vertical") return b.profiles.map((p) => ({ name: p, what: "", source: "docs/contract.md, section 3", refs: [] }));
  const reg = [...(b.register[block.kind ?? ""]?.[row.process] ?? []), ...(b.register.all?.[row.process] ?? [])];
  if (!reg.some((l) => l.name === row.name)) {
    const used = b.laws[row.name];
    reg.unshift({ name: row.name, what: used?.what ?? used?.external ?? "", source: used?.source ?? "", refs: [] });
  }
  return reg;
}

// --- Geometry: every reach as features tagged with its block ----------------------------------

export type Feature = GeoJSON.Feature<GeoJSON.Geometry, { block: string; part: string; label?: string }>;

export function features(block: string, kind: string, g: LineGeometry | NetworkGeometry | MeshGeometry): Feature[] {
  const out: Feature[] = [];
  const f = (geometry: GeoJSON.Geometry, part: string, label?: string): Feature => ({ type: "Feature", geometry, properties: { block, part, label } });
  if ("triangles" in g) {
    // A mesh: its triangles as faint wire, and one outline of each triangle for picking.
    out.push(f({
      type: "MultiPolygon",
      coordinates: g.triangles.map(([a, b2, c]) => [[[g.lon[a], g.lat[a]], [g.lon[b2], g.lat[b2]], [g.lon[c], g.lat[c]], [g.lon[a], g.lat[a]]]]),
    }, "mesh"));
    return out;
  }
  if ("nodes" in g) {
    out.push(f({ type: "MultiLineString", coordinates: g.lines.filter((l) => l.length > 1) }, kind === "canal-network" ? "canal" : "channel"));
    out.push(f({ type: "MultiPoint", coordinates: g.nodes.map((n) => [n.lon, n.lat]) }, "node"));
    for (const p of g.pools ?? []) {
      if (p.outline?.length) out.push(f({ type: "MultiPolygon", coordinates: p.outline.map((r) => [[...r, r[0]]]) }, "pool", p.id));
    }
    return out;
  }
  out.push(f({ type: "MultiLineString", coordinates: g.lines.filter((l) => l.length > 1) }, "river"));
  return out;
}

// --- Edits ------------------------------------------------------------------------------------

export type Edit =
  | { block: string; change: "law"; process: string; published: string; to: string }
  | { block: string; change: "value"; name: string; file?: string; at?: string; sources: string[]; published: unknown; to: unknown }
  | { block: string; change: "port"; port: string; quantity: string; published: string; to: string };

export const editKey = (e: Edit) =>
  e.change === "law" ? `${e.block}/law/${e.process}` : e.change === "value" ? `${e.block}/value/${e.name}` : `${e.block}/port/${e.port}/${e.quantity}`;

export interface WhatIf {
  format: "fdmr-model-edit";
  version: [number, number];
  region: string;
  title: string;
  created: string;
  base: { cycle?: string; model_version?: ModelVersion; contract: string };
  edits: (Edit & { descriptor?: string; departs: boolean })[];
  run: string;
}

/** The what-if specification for a set of edits (docs/format.md, "Model edits"). */
export function whatIf(region: string, title: string, blocks: Blocks, base: { cycle?: string; model_version?: ModelVersion }, edits: Edit[]): WhatIf {
  const byId = new Map(blocks.regions[region]?.blocks.map((b) => [b.id, b]) ?? []);
  return {
    format: "fdmr-model-edit",
    version: [0, 1],
    region,
    title,
    created: new Date().toISOString().slice(0, 16) + "Z",
    base: { ...base, contract: blocks.contract },
    edits: edits.map((e) => ({
      ...e,
      descriptor: byId.get(e.block)?.file,
      // A law chosen from the register keeps its source; a value or a boundary changed departs from its sources.
      departs: e.change !== "law",
    })),
    run: "Not run: running an edited model on request is not built yet (#130). This file is the specification the runner will take.",
  };
}
