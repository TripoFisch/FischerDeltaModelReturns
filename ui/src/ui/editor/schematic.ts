// The model as a schematic graph (#131): drawing only. The geographic view
// draws every channel where it is, which crowds the dense parts (the Delta
// interior) into a tangle. Here each junction, each river's course (a few
// points along it) and each mesh (one node) is a node, each channel or river
// stretch an edge, and the nodes are pushed apart until no two crowd, while
// springs keep each edge near a common length and a weak pull keeps each node
// near where it is. The result keeps the model's shape and makes every
// channel big enough to pick.

import type { LineGeometry, MeshGeometry, NetworkGeometry } from "../../compute-interface/format";

export interface SNode { x: number; y: number; x0: number; y0: number; block: string; fixed?: boolean; mesh?: boolean }
export interface SEdge { a: number; b: number; block: string; kind: "channel" | "river" | "canal" }
export interface Graph { nodes: SNode[]; edges: SEdge[] }

const KM_LAT = 110.574;

/** The graph of every reach's geometry, in km on a local flat projection. */
export function graph(reaches: { block: string; kind: string; g: LineGeometry | NetworkGeometry | MeshGeometry }[]): Graph {
  const all: [number, number][] = [];
  for (const r of reaches) {
    if ("lon" in r.g) all.push(...r.g.lon.map((x, i) => [x, (r.g as MeshGeometry).lat[i]] as [number, number]));
    else if ("nodes" in r.g) all.push(...r.g.nodes.map((n) => [n.lon, n.lat] as [number, number]));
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
  for (const r of reaches) {
    const g = r.g;
    if ("lon" in g) {
      const cx = g.lon.reduce((a, b) => a + b, 0) / g.lon.length, cy = g.lat.reduce((a, b) => a + b, 0) / g.lat.length;
      add([cx, cy], r.block, { mesh: true });
    } else if ("nodes" in g) {
      const at = new Map<number, number>();
      for (const n of g.nodes) at.set(n.id, add([n.lon, n.lat], r.block));
      for (const e of g.elements) {
        const a = at.get(e.up), b = at.get(e.down);
        if (a !== undefined && b !== undefined && a !== b) edges.push({ a, b, block: r.block, kind: r.kind === "canal-network" ? "canal" : "channel" });
      }
    } else {
      // A river: its course from first to last point, every few kilometres.
      const pts = g.lines.flat();
      if (pts.length < 2) continue;
      const step = Math.max(1, Math.floor(pts.length / 8));
      const keep = pts.filter((_, i) => i % step === 0 || i === pts.length - 1);
      let prev = -1;
      for (const p of keep) {
        const i = add(p, r.block);
        if (prev >= 0) edges.push({ a: prev, b: i, block: r.block, kind: "river" });
        prev = i;
      }
    }
  }
  return { nodes, edges };
}

/** Push the nodes apart where they crowd: Fruchterman-Reingold with springs to a common
 * edge length and a weak pull home, on a grid so only near nodes repel. In place. */
export function relax(gr: Graph, iterations = 220): void {
  const { nodes, edges } = gr;
  if (!nodes.length) return;
  const lens = edges.map((e) => Math.hypot(nodes[e.a].x - nodes[e.b].x, nodes[e.a].y - nodes[e.b].y)).sort((a, b) => a - b);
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
      const f = e.kind === "river" ? (d < L ? ((d - L) / d) * 0.3 : 0) : ((d - L) / d) * 0.12;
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
