// The model as a schematic graph (#131): drawing only. The geographic view
// draws every channel where it is, which crowds the dense parts (the Delta
// interior) into a tangle. Here each junction, each pool, each river's course
// (a few points along it) and each mesh (one node) is a node, each channel or
// river stretch an edge, and the nodes are pushed apart until no two crowd,
// while springs keep each edge near a common length and a weak pull keeps each
// node near where it is. The result keeps the model's shape and makes every
// channel big enough to pick.
//
// Every interface between blocks (#177, the region's handoffs) is a node of
// its own, joined by an edge to the part on each side: the giving river's
// end, and the junction, the river's place, the pool or the mesh it hands
// to. Without these joins nothing held a river's end to the network it feeds,
// and the push apart left every river floating free of it.

import { isLine, isMesh, isNetwork, poolAt, type Iface, type PartAt, type Reach } from "./parts";

export interface SNode {
  x: number;
  y: number;
  x0: number;
  y0: number;
  block: string;
  fixed?: boolean;
  mesh?: boolean;
  pool?: boolean;
  /** An interface's mark: its id. */
  iface?: string;
  flagged?: boolean;
  /** The part this node is (parts.ts partKey): a junction, a pool or an interface. */
  key?: string;
}
export interface SEdge {
  a: number;
  b: number;
  block: string;
  kind: "channel" | "river" | "canal" | "link" | "join";
  /** A channel's or a pool link's part key; an interface's join, its interface's. */
  key?: string;
  /** A river stretch: its reach and the elements it covers, [first, past the last). */
  reach?: string;
  elems?: [number, number];
  iface?: string;
  flagged?: boolean;
}
export interface Graph {
  nodes: SNode[];
  edges: SEdge[];
}

const KM_LAT = 110.574;

/** The graph of every reach's geometry and every interface, in km on a local flat projection. */
export function graph(reaches: Reach[], ifaces: Iface[] = []): Graph {
  const all: [number, number][] = [];
  for (const r of reaches) {
    if (isMesh(r.g)) all.push(...r.g.lon.map((x, i) => [x, (r.g as { lat: number[] }).lat[i]] as [number, number]));
    else if (isNetwork(r.g)) all.push(...r.g.nodes.map((n) => [n.lon, n.lat] as [number, number]));
    else all.push(...r.g.lines.flat());
  }
  const lat0 = all.reduce((s, p) => s + p[1], 0) / Math.max(1, all.length);
  const kx = 111.32 * Math.cos((lat0 * Math.PI) / 180);
  const P = ([lon, lat]: [number, number]): [number, number] => [lon * kx, -lat * KM_LAT];
  const nodes: SNode[] = [], edges: SEdge[] = [];
  const add = (p: [number, number], block: string, extra: Partial<SNode> = {}) => {
    const [x, y] = P(p);
    nodes.push({ x, y, x0: x, y0: y, block, ...extra });
    return nodes.length - 1;
  };
  // Where each reach's parts are in the graph, for the interfaces' joins.
  const meshAt = new Map<string, number>();
  const keyAt = new Map<string, number>();
  const riverAt = new Map<string, Map<number, number>>();
  // The places along each river an interface joins: kept as nodes of its course.
  const needed = new Map<string, Set<number>>();
  for (const i of ifaces) for (const m of i.marks) for (const s of [m.sides.from, m.sides.to]) {
    if (s && "boundary" in s) (needed.get(s.reach) ?? needed.set(s.reach, new Set()).get(s.reach)!).add(s.boundary);
  }
  for (const r of reaches) {
    const g = r.g;
    if (isMesh(g)) {
      const cx = g.lon.reduce((a, b) => a + b, 0) / g.lon.length, cy = g.lat.reduce((a, b) => a + b, 0) / g.lat.length;
      meshAt.set(r.id, add([cx, cy], r.block, { mesh: true }));
    } else if (isNetwork(g)) {
      for (const n of g.nodes) keyAt.set(`node:${r.id}:${n.id}`, add([n.lon, n.lat], r.block, { key: `node:${r.id}:${n.id}` }));
      g.elements.forEach((e, index) => {
        const a = keyAt.get(`node:${r.id}:${e.up}`), b = keyAt.get(`node:${r.id}:${e.down}`);
        if (a !== undefined && b !== undefined && a !== b) edges.push({ a, b, block: r.block, kind: r.kind === "canal-network" ? "canal" : "channel", key: `channel:${r.id}:${index}` });
      });
      // Each pool where it lies, joined to its junctions.
      for (const p of g.pools ?? []) {
        const at = poolAt(g, p);
        if (!at) continue;
        const key = `pool:${r.id}:${p.id}`;
        const i = add(at, r.block, { pool: true, key });
        keyAt.set(key, i);
        for (const n of p.nodes) {
          const j = keyAt.get(`node:${r.id}:${n}`);
          if (j !== undefined) edges.push({ a: i, b: j, block: r.block, kind: "link", key });
        }
      }
    } else if (isLine(g)) {
      // A river: its course from first to last point, every few kilometres, and wherever an interface joins it.
      // Boundary k is where element k starts (the last, where the reach ends).
      const n = g.elements.length;
      if (!n || !g.lines[0]?.length) continue;
      const at = (k: number): [number, number] => (k === 0 ? g.lines[0][0] : g.lines[k - 1][g.lines[k - 1].length - 1]);
      const step = Math.max(1, Math.floor(n / 8));
      const keep = new Set<number>([0, n, ...needed.get(r.id) ?? []]);
      for (let k = 0; k < n; k += step) keep.add(k);
      const ks = [...keep].filter((k) => k >= 0 && k <= n).sort((a, b) => a - b);
      const here = new Map<number, number>();
      let prev = -1, prevK = 0;
      for (const k of ks) {
        const i = add(at(k), r.block);
        here.set(k, i);
        if (prev >= 0) edges.push({ a: prev, b: i, block: r.block, kind: "river", reach: r.id, elems: [prevK, k] });
        prev = i;
        prevK = k;
      }
      riverAt.set(r.id, here);
    }
  }
  const resolve = (s: PartAt | undefined): number | undefined =>
    !s ? undefined
    : "mesh" in s ? meshAt.get(s.reach)
    : "boundary" in s ? riverAt.get(s.reach)?.get(s.boundary)
    : "node" in s ? keyAt.get(`node:${s.reach}:${s.node}`)
    : keyAt.get(`pool:${s.reach}:${s.pool}`);
  for (const it of ifaces) {
    const flagged = it.gap_km !== undefined || it.overlap_km !== undefined;
    const from = reaches.find((r) => r.id === it.from);
    for (const m of it.marks) {
      const key = `iface:${it.id}`;
      const i = add(m.at, from?.block ?? it.from, { iface: it.id, key, flagged });
      if (!keyAt.has(key)) keyAt.set(key, i);
      const sides = [resolve(m.sides.from), resolve(m.sides.to)];
      // Along a line: the mesh on one side, and on the other each channel's end where it enters the mesh's water.
      if (it.kind === "line" && from && isNetwork(from.g)) {
        const g = from.g;
        for (const c of it.h.cuts ?? []) {
          const e = g.elements.find((x) => x.id === c.element);
          if (e) sides.push(keyAt.get(`node:${from.id}:${c.inside === "down" ? e.down : e.up}`));
        }
      }
      for (const j of new Set(sides)) if (j !== undefined && j !== i) edges.push({ a: j, b: i, block: nodes[j].block, kind: "join", key, iface: it.id, flagged });
    }
  }
  return { nodes, edges };
}

/** Where a part is in the graph, for zooming to it: its middle and its size, km. */
export function locate(gr: Graph, key: string): { x: number; y: number; span: number } | null {
  const n = gr.nodes.findIndex((x) => x.key === key);
  if (n >= 0 && !key.startsWith("channel:")) return { x: gr.nodes[n].x, y: gr.nodes[n].y, span: 0 };
  const [type, reach, idx] = key.split(":");
  const e = gr.edges.find((x) => (x.kind === "channel" || x.kind === "canal") && x.key === key)
    ?? (type === "element" ? gr.edges.find((x) => x.kind === "river" && x.reach === reach && x.elems && x.elems[0] <= +idx && +idx < x.elems[1]) : undefined);
  if (!e) return null;
  const a = gr.nodes[e.a], b = gr.nodes[e.b];
  return { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, span: Math.hypot(a.x - b.x, a.y - b.y) };
}

/** Push the nodes apart where they crowd: Fruchterman-Reingold with springs to a common
 * edge length and a weak pull home, on a grid so only near nodes repel. In place. */
export function relax(gr: Graph, iterations = 220): void {
  const { nodes, edges } = gr;
  if (!nodes.length) return;
  const lens = edges.filter((e) => e.kind !== "join").map((e) => Math.hypot(nodes[e.a].x - nodes[e.b].x, nodes[e.a].y - nodes[e.b].y)).sort((a, b) => a - b);
  const span = Math.max(...nodes.map((n) => n.x0)) - Math.min(...nodes.map((n) => n.x0));
  // Every edge at least this long: long enough to pick at the whole model's scale.
  const L = Math.max(lens[Math.floor(lens.length * 0.75)] ?? 1, span / 140);
  const R = L * 1.6, cell = R;
  const fx = new Float64Array(nodes.length), fy = new Float64Array(nodes.length);
  for (let it = 0; it < iterations; it++) {
    fx.fill(0);
    fy.fill(0);
    const grid = new Map<string, number[]>();
    nodes.forEach((n, i) => {
      const k = `${Math.floor(n.x / cell)},${Math.floor(n.y / cell)}`;
      (grid.get(k) ?? grid.set(k, []).get(k)!).push(i);
    });
    nodes.forEach((n, i) => {
      const gx = Math.floor(n.x / cell), gy = Math.floor(n.y / cell);
      for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) {
        for (const j of grid.get(`${gx + dx},${gy + dy}`) ?? []) {
          if (j <= i) continue;
          const m = nodes[j];
          let x = n.x - m.x, y = n.y - m.y;
          let d = Math.hypot(x, y);
          if (d === 0) { x = (i % 7) - 3 + 0.1; y = (j % 5) - 2 + 0.1; d = Math.hypot(x, y); }
          if (d > R) continue;
          const f = (R - d) / d * 0.5;
          fx[i] += x * f; fy[i] += y * f; fx[j] -= x * f; fy[j] -= y * f;
        }
      }
    });
    for (const e of edges) {
      const a = nodes[e.a], b = nodes[e.b];
      const x = b.x - a.x, y = b.y - a.y, d = Math.hypot(x, y) || 1e-9;
      // A channel is a spring to the common length both ways, so a junction stays by its neighbours;
      // a river's stretch is only lengthened, never shortened, so a long river keeps its length.
      // An interface's join and a pool's link are shorter springs: what they join stays together.
      const rest = e.kind === "join" ? L * 0.8 : e.kind === "link" ? L * 0.7 : L;
      const f = e.kind === "river" ? (d < L ? ((d - L) / d) * 0.3 : 0) : ((d - rest) / d) * (e.kind === "join" ? 0.2 : 0.12);
      fx[e.a] += x * f; fy[e.a] += y * f; fx[e.b] -= x * f; fy[e.b] -= y * f;
    }
    const cool = 1 - it / iterations;
    nodes.forEach((n, i) => {
      fx[i] += (n.x0 - n.x) * 0.02;
      fy[i] += (n.y0 - n.y) * 0.02;
      const m = Math.hypot(fx[i], fy[i]), cap = L * 0.5 * cool + 1e-9;
      const s = m > cap ? cap / m : 1;
      n.x += fx[i] * s;
      n.y += fy[i] * s;
    });
  }
}
