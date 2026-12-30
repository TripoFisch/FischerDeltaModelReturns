// The parts below a block (#177): each network's channels, junctions and
// pools, each river's elements, and the interfaces between blocks (the
// region's handoffs, region.toml [[handoffs]], as index.json publishes them,
// docs/format.md "Handoffs between reaches"). Read-only: what a part is and
// the values its reach's published geometry carries. Editing a part, and
// carving one out as its own block, is #178.

import { poolShape } from "../poolShape";
import type { LineGeometry, MeshGeometry, NetworkGeometry } from "../../compute-interface/format";
import type { Block, PortRow } from "./model";

export type Geom = LineGeometry | NetworkGeometry | MeshGeometry;
export interface Reach {
  id: string;
  block: string;
  kind: string;
  g: Geom;
}
export type LonLat = [number, number];

export type Network = NetworkGeometry;
type Pool = NonNullable<NetworkGeometry["pools"]>[number];

/** A part picked: a channel or a river's element by its place in the reach's list, a junction by its id, a pool by its id, an interface by its own. */
export type PartRef =
  | { type: "channel"; reach: string; index: number }
  | { type: "node"; reach: string; id: number }
  | { type: "pool"; reach: string; id: string }
  | { type: "element"; reach: string; index: number }
  | { type: "interface"; id: string };

export const partKey = (p: PartRef): string =>
  p.type === "interface" ? `iface:${p.id}` : p.type === "pool" ? `pool:${p.reach}:${p.id}` : p.type === "node" ? `node:${p.reach}:${p.id}` : `${p.type}:${p.reach}:${p.index}`;

/** A part key back as the part. */
export function parseKey(key: string): PartRef | null {
  if (key.startsWith("iface:")) return { type: "interface", id: key.slice(6) };
  const [type, reach, rest] = [key.split(":")[0], key.split(":")[1], key.split(":").slice(2).join(":")];
  if (!reach || rest === "") return null;
  if (type === "pool") return { type, reach, id: rest };
  if (type === "node") return { type, reach, id: Number(rest) };
  if (type === "channel" || type === "element") return { type, reach, index: Number(rest) };
  return null;
}

export const isNetwork =(g: Geom): g is Network => "nodes" in g;
export const isMesh = (g: Geom): g is MeshGeometry => "triangles" in g;
export const isLine = (g: Geom): g is LineGeometry => !isNetwork(g) && !isMesh(g);

/** "franks_tract" as "Franks Tract", "nieuwe-maas" as "Nieuwe Maas". */
export const humanize = (id: string) => id.replace(/[_-]+/g, " ").replace(/\b\p{Ll}/gu, (c) => c.toUpperCase());

const KM_LAT = 110.574;
export function km(a: LonLat, b: LonLat): number {
  const kx = 111.32 * Math.cos((((a[1] + b[1]) / 2) * Math.PI) / 180);
  return Math.hypot((a[0] - b[0]) * kx, (a[1] - b[1]) * KM_LAT);
}

/** Where a pool lies: its own place, else the middle of the junctions it joins. */
export function poolAt(g: Network, p: Pool): LonLat | null {
  if (p.lon !== undefined && p.lat !== undefined) return [p.lon, p.lat];
  const at = g.nodes.filter((n) => p.nodes.includes(n.id));
  return at.length ? [at.reduce((s, n) => s + n.lon, 0) / at.length, at.reduce((s, n) => s + n.lat, 0) / at.length] : null;
}

/** The point `at_m` along a river reach (its chainage), on the element's line by its share of the element's length. */
export function along(g: LineGeometry, at_m: number): LonLat | null {
  const i = g.elements.findIndex((e) => at_m <= e.end_m);
  const k = i < 0 ? g.elements.length - 1 : i;
  const e = g.elements[k], line = g.lines[k];
  if (!e || !line?.length) return null;
  const f = Math.min(1, Math.max(0, (at_m - e.start_m) / Math.max(1e-9, e.end_m - e.start_m)));
  const seg = line.slice(1).map((p, j) => km(line[j], p));
  let left = seg.reduce((s, x) => s + x, 0) * f;
  for (let j = 0; j < seg.length; j++) {
    if (left <= seg[j]) {
      const q = seg[j] ? left / seg[j] : 0;
      return [line[j][0] + (line[j + 1][0] - line[j][0]) * q, line[j][1] + (line[j + 1][1] - line[j][1]) * q];
    }
    left -= seg[j];
  }
  return line[line.length - 1];
}

/** The element of a river reach that holds chainage `at_m`. */
export const elementAt = (g: LineGeometry, at_m: number) => {
  const i = g.elements.findIndex((e) => at_m <= e.end_m);
  return i < 0 ? g.elements.length - 1 : i;
};

const lastPoint = (g: LineGeometry): LonLat | null => {
  const l = g.lines[g.lines.length - 1];
  return l?.length ? l[l.length - 1] : null;
};

// --- Interfaces --------------------------------------------------------------------------------

/** A handoff as index.json publishes it (docs/format.md, "Handoffs between reaches"). */
export interface Handoff {
  from: string;
  to: string;
  node?: number;
  at_m?: number;
  share?: number;
  owned?: number[];
  cuts?: { element: number; at: number; inside: "up" | "down"; lon: number; lat: number }[];
  junctions?: unknown[];
  meshes?: boolean;
  edges?: number;
  shared?: number;
  outlets?: { export: string; node: number }[];
}

/** The six kinds of join in docs/format.md: at a junction, part way along a river, a river split by flow, along a mesh's edge, two meshes sharing a line, and a network's exports feeding another. */
export type IfaceKind = "node" | "reach" | "split" | "line" | "mesh" | "export";

export interface Mark {
  /** Where the mark is drawn: a point, or the line a join runs along. */
  geometry: GeoJSON.Point | GeoJSON.MultiLineString;
  at: LonLat;
  /** For an export's mark, which export. */
  export?: string;
  /** The join drawn from the giving reach's end to where it hands over, where they are apart. */
  join?: [LonLat, LonLat];
  /** Which part each side joins at, for the schematic: the giving side's end, and the taking side's place. */
  sides: { from?: PartAt; to?: PartAt };
}
/** A place on a reach for joining in the schematic: a river's element boundary, a junction, a pool, or the mesh. */
export type PartAt = { reach: string; boundary: number } | { reach: string; node: number } | { reach: string; pool: string } | { reach: string; mesh: true };

export interface Iface {
  id: string;
  from: string;
  to: string;
  kind: IfaceKind;
  /** The region's words for where it is (region.toml [[handoffs]] `at`). */
  place?: string;
  h: Handoff;
  marks: Mark[];
  /** How far apart the giving reach's end and the place it hands to are, km, where more than GAP_KM. */
  gap_km?: number;
  /** How far the giving reach runs on past the place it hands to, km, where it passes within GAP_KM of it. */
  overlap_km?: number;
  /** Each side's port in the block contract (blocks.json, check_contract.py). */
  ports: { from?: PortRow; to?: PortRow };
}

/** Beyond this, a join that does not meet is flagged: the two reaches' drawn ends are apart, or one runs on past the other.
 * Nearer is the drawing's own error: DWR's centrelines stop up to 1.6 km short of their junctions (fdmr_plugins.dsm2.grid). */
export const GAP_KM = 2;

export const ifaceKind = (h: Handoff): IfaceKind =>
  h.node !== undefined ? "node" : h.outlets ? "export" : h.meshes ? "mesh" : h.cuts || h.owned ? "line" : h.share !== undefined ? "split" : "reach";

/** Each [[handoffs]] entry's `at`, by its from and to (region.toml). */
export function handoffPlaces(regionToml: string): Map<string, string> {
  const out = new Map<string, string>();
  for (const part of regionToml.split(/^\[\[handoffs\]\][ \t]*$/m).slice(1)) {
    const body = part.split(/^\[/m)[0];
    const get = (k: string) => new RegExp(`^\\s*${k}\\s*=\\s*"([^"]*)"`, "m").exec(body)?.[1];
    const from = get("from"), to = get("to"), at = get("at");
    if (from && to && at) out.set(`${from}>${to}`, at);
  }
  return out;
}

/** How far along a line reach the point nearest `p` is, and how near: for a reach that runs on past where it hands over. */
function nearestAlong(g: LineGeometry, p: LonLat): { d: number; at_m: number } {
  let best = { d: Infinity, at_m: 0 };
  g.lines.forEach((line, i) => {
    const e = g.elements[i];
    line.forEach((q, j) => {
      const d = km(q, p);
      if (d < best.d) best = { d, at_m: e.start_m + ((e.end_m - e.start_m) * j) / Math.max(1, line.length - 1) };
    });
  });
  return best;
}

/** Every handoff as an interface between blocks: its kind, its marks, any gap, and each side's port. */
export function interfaces(handoffs: Handoff[], reaches: Reach[], places: Map<string, string>, blocks: Block[]): Iface[] {
  const by = new Map(reaches.map((r) => [r.id, r]));
  const blockOf = new Map(blocks.filter((b) => b.reach).map((b) => [b.reach!, b]));
  const out: Iface[] = [];
  const seen = new Map<string, number>();
  for (const h of handoffs) {
    const f = by.get(h.from), t = by.get(h.to);
    if (!f || !t) continue;
    const kind = ifaceKind(h);
    const base = `${h.from}>${h.to}`;
    const n = seen.get(base) ?? 0;
    seen.set(base, n + 1);
    const it: Iface = { id: n ? `${base}#${n + 1}` : base, from: h.from, to: h.to, kind, place: places.get(base), h, marks: [], ports: {} };
    const fromEnd: PartAt | undefined = isLine(f.g) ? { reach: f.id, boundary: f.g.elements.length } : undefined;
    const end = isLine(f.g) ? lastPoint(f.g) : null;
    const pointMark = (at: LonLat, to: PartAt) => {
      const m: Mark = { geometry: { type: "Point", coordinates: at }, at, sides: { from: fromEnd, to } };
      if (end && km(end, at) > 0.05) m.join = [end, at];
      it.marks.push(m);
      if (end && isLine(f.g)) {
        const gap = km(end, at);
        const near = nearestAlong(f.g, at);
        const left = (f.g.elements[f.g.elements.length - 1].end_m - near.at_m) / 1000;
        if (near.d <= GAP_KM && left > GAP_KM) it.overlap_km = left;
        else if (gap > GAP_KM) it.gap_km = gap;
      }
    };
    if (kind === "node" && isNetwork(t.g)) {
      const nd = t.g.nodes.find((x) => x.id === h.node);
      if (nd) pointMark([nd.lon, nd.lat], { reach: t.id, node: nd.id });
    } else if ((kind === "reach" || kind === "split") && isLine(t.g) && h.at_m !== undefined) {
      const at = along(t.g, h.at_m);
      const k = elementAt(t.g, h.at_m), e = t.g.elements[k];
      if (at) pointMark(at, { reach: t.id, boundary: h.at_m - e.start_m < e.end_m - h.at_m ? k : k + 1 });
    } else if (kind === "line" || kind === "mesh") {
      // The line is the mesh's edges handed to the other reach (its geometry's `edges`).
      const mesh = isMesh(t.g) ? t : isMesh(f.g) ? f : null;
      const other = mesh === t ? f : t;
      const edges = mesh && isMesh(mesh.g) ? mesh.g.edges[other.id] ?? [] : [];
      const mg = mesh?.g as MeshGeometry | undefined;
      const lines: LonLat[][] = mg ? edges.map(([a, b]) => [[mg.lon[a], mg.lat[a]], [mg.lon[b], mg.lat[b]]]) : [];
      const pts = lines.flat().concat(kind === "line" ? (h.cuts ?? []).map((c) => [c.lon, c.lat] as LonLat) : []);
      if (pts.length) {
        const at: LonLat = [pts.reduce((s, p) => s + p[0], 0) / pts.length, pts.reduce((s, p) => s + p[1], 0) / pts.length];
        const side = (r: Reach): PartAt | undefined => (isMesh(r.g) ? { reach: r.id, mesh: true } : undefined);
        it.marks.push({ geometry: { type: "MultiLineString", coordinates: lines.length ? lines : [[at, at]] }, at, sides: { from: side(f), to: side(t) } });
      }
    } else if (kind === "export" && isNetwork(f.g) && isNetwork(t.g)) {
      const fg = f.g, tg = t.g;
      for (const o of h.outlets ?? []) {
        const ex = fg.exports?.find((e) => e.name === o.export);
        const pool = ex?.pool ? fg.pools?.find((p) => p.id === ex.pool) : undefined;
        const nd = ex?.node !== undefined ? fg.nodes.find((x) => x.id === ex.node) : undefined;
        const at: LonLat | null = nd ? [nd.lon, nd.lat] : pool ? poolAt(fg, pool) : null;
        const into = tg.nodes.find((x) => x.id === o.node);
        if (!at) continue;
        it.marks.push({
          geometry: { type: "Point", coordinates: at }, at, export: o.export,
          join: into && km(at, [into.lon, into.lat]) > 0.05 ? [at, [into.lon, into.lat]] : undefined,
          sides: { from: nd ? { reach: f.id, node: nd.id } : pool ? { reach: f.id, pool: pool.id } : undefined, to: into ? { reach: t.id, node: into.id } : undefined },
        });
      }
    }
    // Each side's port: the giving block's port that the contract joins to the taking block, then the port it names.
    const fb = blockOf.get(h.from), tb = blockOf.get(h.to);
    if (fb && tb) {
      const cands = fb.ports.filter((p) => p.other?.block === tb.id);
      const pick = cands.find((p) => (h.node !== undefined && p.other?.port === String(h.node)) || (h.outlets?.length && h.outlets.some((o) => o.export === p.id))) ?? cands[0];
      it.ports.from = pick;
      it.ports.to = pick ? tb.ports.find((p) => p.id === pick.other?.port) : undefined;
    }
    out.push(it);
  }
  return out;
}

/** What crosses an interface: what both sides carry, and what one side takes from elsewhere (its `supplied`) instead. */
export function crossing(i: Iface): { crosses: string[]; supplied: { side: "from" | "to"; quantity: string; from: string[] }[]; oneSided: { side: "from" | "to"; quantity: string }[] } {
  const a = i.ports.from?.quantities ?? [], b = i.ports.to?.quantities ?? [];
  const crosses = a.filter((q) => b.includes(q));
  const supplied: { side: "from" | "to"; quantity: string; from: string[] }[] = [];
  const oneSided: { side: "from" | "to"; quantity: string }[] = [];
  for (const [side, mine, theirs, port] of [["from", a, b, i.ports.from], ["to", b, a, i.ports.to]] as const) {
    for (const q of mine) {
      if (theirs.includes(q)) continue;
      const s = (port?.supplied as Record<string, string | string[]> | undefined)?.[q];
      if (s) supplied.push({ side, quantity: q, from: Array.isArray(s) ? s : [s] });
      else oneSided.push({ side, quantity: q });
    }
  }
  return { crosses, supplied, oneSided };
}

// --- Search ------------------------------------------------------------------------------------

export interface Found {
  label: string;
  what: string;
  part?: PartRef;
  block?: string;
  words: string;
}

const norm = (s: string) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/['’]/g, "").replace(/[_\-→>,.:;()]+/g, " ").replace(/\s+/g, " ").trim();

/** Everything a search can find: the blocks, each network's channels, junctions and pools, and the interfaces. */
export function searchIndex(reaches: Reach[], ifaces: Iface[], blocks: Block[], words: { block: string; channel: string; node: string; pool: string; iface: string }): Found[] {
  const out: Found[] = [];
  for (const b of blocks) out.push({ label: b.name ?? b.id, what: words.block, block: b.id, words: norm(`${b.name ?? ""} ${b.id} ${b.reach ?? ""}`) });
  for (const r of reaches) {
    if (!isNetwork(r.g)) continue;
    const g = r.g;
    g.elements.forEach((e, index) => {
      const name = e.name ? humanize(e.name) : "";
      out.push({ label: `${words.channel} ${e.id}${name ? `, ${name}` : ""}`, what: r.id, part: { type: "channel", reach: r.id, index }, words: norm(`channel ${e.id} ${name}`) });
    });
    for (const n of g.nodes) {
      const name = n.name ? humanize(n.name) : "";
      out.push({ label: `${words.node} ${n.id}${name ? `, ${name}` : ""}`, what: r.id, part: { type: "node", reach: r.id, id: n.id }, words: norm(`node ${n.id} junction ${n.id} ${name}`) });
    }
    for (const p of g.pools ?? []) out.push({ label: humanize(p.id), what: `${words.pool}, ${r.id}`, part: { type: "pool", reach: r.id, id: p.id }, words: norm(`${p.id} ${humanize(p.id)} pool reservoir`) });
  }
  for (const i of ifaces) out.push({ label: `${i.from} → ${i.to}`, what: `${words.iface}${i.place ? `, ${i.place}` : ""}`, part: { type: "interface", id: i.id }, words: norm(`${i.from} ${i.to} ${i.place ?? ""} interface handoff join ${i.h.node !== undefined ? `node ${i.h.node}` : ""}`) });
  return out;
}

const esc = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

/** The best matches for what was typed: a whole match first, then one starting with it, then every word of it found.
 * Among equals, a named part (a pool, a junction, a channel) comes before a block that names it, and an interface last. */
export function search(index: Found[], query: string, limit = 8): Found[] {
  const q = norm(query);
  if (!q) return [];
  const terms = q.split(" ");
  const rank = (f: Found) => (f.part?.type === "pool" ? 0 : f.part?.type === "node" ? 1 : f.part?.type === "channel" ? 2 : f.block ? 3 : 4);
  const scored: [number, number, Found][] = [];
  index.forEach((f) => {
    const w = f.words;
    let s = 0;
    if (w === q || norm(f.label) === q) s = 4;
    else if (new RegExp(`(^| )${esc(q)}( |$)`).test(w)) s = 3;
    else if (w.startsWith(q) || w.includes(` ${q}`)) s = 2;
    else if (terms.every((t) => new RegExp(`(^| )${esc(t)}`).test(w))) s = 1;
    if (s) scored.push([s, rank(f), f]);
  });
  // A stable sort: within a rank, the index's own order.
  return scored.sort((a, b) => b[0] - a[0] || a[1] - b[1]).slice(0, limit).map((x) => x[2]);
}

/** A number in a TOML file's section, e.g. [salt] dispersion_m, written plainly or as { value = ... }. */
export function tomlNumber(toml: string, section: string, key: string): number | undefined {
  const body = toml.split(new RegExp(`^\\[${esc(section)}\\][ \\t]*$`, "m"))[1]?.split(/^\[/m)[0];
  const m = body ? new RegExp(`^\\s*${esc(key)}\\s*=\\s*(?:\\{[^}]*\\bvalue\\s*=\\s*)?(-?[0-9][0-9_.eE+-]*)`, "m").exec(body) : null;
  return m ? Number(m[1].replaceAll("_", "")) : undefined;
}

// --- Where a part is ---------------------------------------------------------------------------

/** A part's extent, lon/lat (west, south, east, north), to zoom to it. */
export function partBounds(p: PartRef, reaches: Reach[], ifaces: Iface[]): [number, number, number, number] | null {
  const pts: LonLat[] = [];
  if (p.type === "interface") {
    for (const m of ifaces.find((i) => i.id === p.id)?.marks ?? []) {
      pts.push(m.at, ...(m.join ?? []));
      if (m.geometry.type === "MultiLineString") pts.push(...(m.geometry.coordinates.flat() as LonLat[]));
    }
  } else {
    const r = reaches.find((x) => x.id === p.reach);
    if (!r) return null;
    const g = r.g;
    if ((p.type === "channel" || p.type === "element") && !isMesh(g)) pts.push(...((g.lines[p.index] ?? []) as LonLat[]));
    else if (p.type === "node" && isNetwork(g)) {
      const n = g.nodes.find((x) => x.id === p.id);
      if (n) pts.push([n.lon, n.lat]);
    } else if (p.type === "pool" && isNetwork(g)) {
      const pool = g.pools?.find((x) => x.id === p.id);
      const at = pool ? poolAt(g, pool) : null;
      const water = poolShape(pool);
      if (water) pts.push(...(water.coordinates.flat(2) as LonLat[]));
      if (at) pts.push(at);
    }
  }
  if (!pts.length) return null;
  const xs = pts.map((q) => q[0]), ys = pts.map((q) => q[1]);
  return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
}

/** The part's own shape, for drawing it picked on the map. */
export function partShape(p: PartRef, reaches: Reach[], ifaces: Iface[]): GeoJSON.Geometry | null {
  if (p.type === "interface") {
    const i = ifaces.find((x) => x.id === p.id);
    if (!i?.marks.length) return null;
    return { type: "GeometryCollection", geometries: i.marks.map((m) => m.geometry) };
  }
  const r = reaches.find((x) => x.id === p.reach);
  if (!r) return null;
  const g = r.g;
  if ((p.type === "channel" || p.type === "element") && !isMesh(g)) return { type: "LineString", coordinates: g.lines[p.index] ?? [] };
  if (p.type === "node" && isNetwork(g)) {
    const n = g.nodes.find((x) => x.id === p.id);
    return n ? { type: "Point", coordinates: [n.lon, n.lat] } : null;
  }
  if (p.type === "pool" && isNetwork(g)) {
    const pool = g.pools?.find((x) => x.id === p.id);
    const water = poolShape(pool);
    if (water) return water;
    const at = pool ? poolAt(g, pool) : null;
    return at ? { type: "Point", coordinates: at } : null;
  }
  return null;
}
