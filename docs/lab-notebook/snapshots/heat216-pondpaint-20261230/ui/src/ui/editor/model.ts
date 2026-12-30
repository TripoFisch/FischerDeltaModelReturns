// The model editor's model (#131): drawing and bookkeeping only. The model
// as its blocks (docs/contract.md): each reach's published geometry drawn as
// lines, nodes and meshes and tagged with the block that computes it; each
// block's laws and values from its descriptor (ui/public/blocks.json, written
// by tools/check_contract.py); and the edits, kept as a what-if
// specification (docs/format.md, "Model edits") for the runner to run on
// request once it can (#130).

import type { LineGeometry, MeshGeometry, NetworkGeometry } from "../../compute-interface/format";
import type { ModelVersion } from "../site";
import { partsKey, type CarveEdit, type PartEdit } from "./carve";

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
  /** The port on the other side of the join (check_contract.py). */
  other?: { block: string; port: string };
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
  /** The contract's quantities (docs/contract.md, section 7). */
  quantities?: Record<string, { unit?: string; kind?: string; meaning?: string }>;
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

/** A feature of the drawn model: its block, what kind of part it is, and (below the block, #177) which part, by `key` (parts.ts partKey). */
export type Feature = GeoJSON.Feature<GeoJSON.Geometry, { block: string; part: string; reach: string; key?: string; label?: string }>;

/** Every part of a reach as its own feature, so a click picks the part as well as its block. */
export function features(block: string, reach: string, kind: string, g: LineGeometry | NetworkGeometry | MeshGeometry): Feature[] {
  const out: Feature[] = [];
  const f = (geometry: GeoJSON.Geometry, part: string, key?: string, label?: string): Feature => ({ type: "Feature", geometry, properties: { block, part, reach, key, label } });
  if ("triangles" in g) {
    // A mesh: its triangles as faint wire, and one outline of each triangle for picking.
    out.push(f({
      type: "MultiPolygon",
      coordinates: g.triangles.map(([a, b2, c]) => [[[g.lon[a], g.lat[a]], [g.lon[b2], g.lat[b2]], [g.lon[c], g.lat[c]], [g.lon[a], g.lat[a]]]]),
    }, "mesh"));
    return out;
  }
  if ("nodes" in g) {
    const part = kind === "canal-network" ? "canal" : "channel";
    g.lines.forEach((l, i) => {
      if (l.length > 1) out.push(f({ type: "LineString", coordinates: l }, part, `channel:${reach}:${i}`));
    });
    for (const n of g.nodes) out.push(f({ type: "Point", coordinates: [n.lon, n.lat] }, "node", `node:${reach}:${n.id}`));
    for (const p of g.pools ?? []) {
      if (p.outline?.length) out.push(f({ type: "MultiPolygon", coordinates: p.outline.map((r) => [[...r, r[0]]]) }, "pool", `pool:${reach}:${p.id}`, p.id));
      // Every pool also as a point where it lies, outlined or not, so each can be seen and picked.
      const at = p.lon !== undefined && p.lat !== undefined ? [p.lon, p.lat]
        : (() => {
            const ns = g.nodes.filter((n) => p.nodes.includes(n.id));
            return ns.length ? [ns.reduce((s, n) => s + n.lon, 0) / ns.length, ns.reduce((s, n) => s + n.lat, 0) / ns.length] : null;
          })();
      if (at) out.push(f({ type: "Point", coordinates: at }, "pool-point", `pool:${reach}:${p.id}`, p.id));
    }
    return out;
  }
  g.lines.forEach((l, i) => {
    if (l.length > 1) out.push(f({ type: "LineString", coordinates: l }, "river", `element:${reach}:${i}`));
  });
  return out;
}

// --- Edits ------------------------------------------------------------------------------------

/** A change to a block: its law for a process, a value its descriptor carries, or where a port's input comes from. */
export type BlockEdit =
  | { block: string; change: "law"; process: string; published: string; to: string }
  | { block: string; change: "value"; name: string; file?: string; at?: string; sources: string[]; published: unknown; to: unknown }
  | { block: string; change: "port"; port: string; quantity: string; published: string; to: string }
  // Part of a block (#178): a part's own value, or the part carved out as a block of its own.
  | PartEdit
  | CarveEdit;

/** Something that happens to the model, run as a what-if (#130): a dam's release set, or an island's levee breached. Times are UTC, "YYYY-MM-DDTHH:MMZ". */
export type Scenario =
  | { change: "dam-release"; reach: string; flow_m3s: number; from: string; to: string | null }
  | { change: "levee-breach"; island: string; at: string; width_m?: number; invert_m?: number };

export type Edit = BlockEdit | Scenario;

export const isScenario = (e: Edit): e is Scenario => e.change === "dam-release" || e.change === "levee-breach";

export const editKey = (e: Edit) =>
  e.change === "dam-release" ? `event/release/${e.reach}`
  : e.change === "levee-breach" ? `event/breach/${e.island}`
  : e.change === "law" ? `${e.block}/law/${e.process}` : e.change === "value" ? `${e.block}/value/${e.name}`
  : e.change === "part" ? `${e.block}/part/${partsKey(e.parts)}/${e.name}`
  : e.change === "carve" ? `${e.block}/carve/${e.id}` : `${e.block}/port/${e.port}/${e.quantity}`;

/** The reaches whose dam release a what-if can set, as the runner takes them (fdmr_runner.whatif): a river
 * reach with a release gauge (region.toml, a [[gauges]] entry with role = "release"). A reach that joins
 * another river carries its change on into it (#159). */
export function releaseReaches(regionToml: string): { reach: string; gauge: string }[] {
  const out: { reach: string; gauge: string }[] = [];
  for (const part of regionToml.split(/^\[\[gauges\]\][ \t]*$/m).slice(1)) {
    const body = part.split(/^\[/m)[0];
    const reach = /^\s*reach\s*=\s*"([^"]+)"/m.exec(body)?.[1];
    if (!reach || !/^\s*role\s*=\s*"release"/m.test(body) || out.some((o) => o.reach === reach)) continue;
    out.push({ reach, gauge: /^\s*name\s*=\s*"([^"]+)"/m.exec(body)?.[1] ?? reach });
  }
  return out;
}

export interface Island {
  id: string;
  name: string;
  /** The breach's own width and bottom, m, where the file gives them. */
  width_m?: number;
  invert_m?: number;
}

/** The islands a what-if may breach (regions/<id>/islands.toml, #130). */
export function islands(toml: string): Island[] {
  const out: Island[] = [];
  let at: { island: Island; breach: boolean } | null = null;
  const num = (line: string, key: string) => {
    const m = new RegExp(`^\\s*${key}\\s*=\\s*(?:\\{[^}]*\\bvalue\\s*=\\s*)?(-?[0-9][0-9_.eE+-]*)`).exec(line);
    return m ? Number(m[1].replaceAll("_", "")) : undefined;
  };
  for (const line of toml.split("\n")) {
    const h = /^\s*\[island\.([A-Za-z0-9_-]+)(\.breach)?\]\s*$/.exec(line);
    if (h) {
      let island = out.find((i) => i.id === h[1]);
      if (!island) out.push((island = { id: h[1], name: h[1] }));
      at = { island, breach: !!h[2] };
      continue;
    }
    if (/^\s*\[/.test(line)) at = null;
    if (!at) continue;
    const name = /^\s*name\s*=\s*"([^"]+)"/.exec(line)?.[1];
    if (name && !at.breach) at.island.name = name;
    if (at.breach) {
      at.island.width_m ??= num(line, "width_m");
      at.island.invert_m ??= num(line, "invert_m");
    }
  }
  return out;
}

export interface WhatIf {
  format: "fdmr-model-edit";
  version: [number, number];
  region: string;
  title: string;
  created: string;
  base: { cycle?: string; model_version?: ModelVersion; release?: string; contract: string };
  edits: (Edit & { descriptor?: string; departs: boolean })[];
  run: string;
}

/** The what-if specification for a set of edits (docs/format.md, "Model edits"). */
export function whatIf(region: string, title: string, blocks: Blocks, base: { cycle?: string; model_version?: ModelVersion; release?: string }, edits: Edit[]): WhatIf {
  const byId = new Map(blocks.regions[region]?.blocks.map((b) => [b.id, b]) ?? []);
  return {
    format: "fdmr-model-edit",
    version: [0, 1],
    region,
    title,
    created: new Date().toISOString().slice(0, 16) + "Z",
    base: { ...base, contract: blocks.contract },
    edits: edits.map((e) =>
      // An event departs from what was measured or forecast; a law chosen from the register keeps its
      // source; a value or a boundary changed departs from its sources.
      isScenario(e) ? { ...e, departs: true } : { ...e, descriptor: byId.get(e.block)?.file, departs: e.change !== "law" },
    ),
    run: "Not run here. The owner can send this file to the runner, which runs it as its own file set beside the live forecast (fdmr_runner.whatif, #130).",
  };
}
