// Cartographic support only. This never changes hydraulic widths, storage,
// particle counts, mass, or a parcel's longitudinal/barycentric state.
type Point = [number, number];
type Box = [number, number, number, number];
type Polygon = Point[][];
export interface DisplayWaterFile {
  schema: 1;
  scope: "display-only";
  reaches: string[];
  coverage_bbox: Box;
  provenance: Record<string, unknown>;
  unmodelled_connections?: { reach: string; lon: number; lat: number; name: string; detail: string }[];
  geojson: { type: "FeatureCollection"; features: { type: "Feature"; geometry: { type: "Polygon"; coordinates: Polygon } | { type: "MultiPolygon"; coordinates: Polygon[] } }[] };
}
type Edge = { a: Point; b: Point; box: Box };
type Ring = { polygon: number; hole: boolean; box: Box; bins: Edge[][] };
const overlaps = (a: Box, b: Box) => a[0] <= b[2] && a[2] >= b[0] && a[1] <= b[3] && a[3] >= b[1];
const box = (a: Point, b: Point): Box => [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[0], b[0]), Math.max(a[1], b[1])];
const cross = (a: Point, b: Point) => a[0] * b[1] - a[1] * b[0];
const sub = (a: Point, b: Point): Point => [a[0] - b[0], a[1] - b[1]];

/** Ring boundary counts as support; holes and disconnected water stay separate. */
function inRing(p: Point, ring: Ring): boolean {
  let inside = false;
  const y = Math.max(0, Math.min(ring.bins.length - 1, Math.floor(ring.bins.length * (p[1] - ring.box[1]) / (ring.box[3] - ring.box[1] || 1))));
  for (const { a, b } of ring.bins[y]) {
    const d = sub(b, a), q = sub(p, a);
    const dot = q[0] * d[0] + q[1] * d[1], length2 = d[0] ** 2 + d[1] ** 2;
    if (length2 > 0 && Math.abs(cross(d, q)) <= 1e-12 * Math.sqrt(length2) && dot >= 0 && dot <= length2) return true;
    if ((a[1] > p[1]) !== (b[1] > p[1]) && p[0] < a[0] + (p[1] - a[1]) * d[0] / d[1]) inside = !inside;
  }
  return inside;
}

/** Coarse index keeps per-frame placement local even with a regional shoreline. */
class Grid<T extends { box: Box }> {
  private cells = new Map<number, T[]>();
  private extent: Box;
  constructor(extent: Box, entries: T[]) {
    this.extent = extent;
    for (const entry of entries) for (const key of this.keys(entry.box)) {
      const cell = this.cells.get(key) ?? [];
      cell.push(entry);
      this.cells.set(key, cell);
    }
  }
  private keys(b: Box): number[] {
    const [w, s, e, n] = this.extent;
    const at = (v: number, lo: number, hi: number) => Math.max(0, Math.min(63, Math.floor(64 * (v - lo) / (hi - lo))));
    const keys = [];
    for (let y = at(b[1], s, n); y <= at(b[3], s, n); y++)
      for (let x = at(b[0], w, e); x <= at(b[2], w, e); x++) keys.push(y * 64 + x);
    return keys;
  }
  query(b: Box): T[] {
    const found = new Set<T>();
    for (const key of this.keys(b)) for (const entry of this.cells.get(key) ?? []) if (overlaps(entry.box, b)) found.add(entry);
    return [...found];
  }
}

export class DisplayWater {
  private rings: Grid<Ring>;
  private edges: Grid<Edge>;
  readonly reaches: ReadonlySet<string>;
  readonly file: DisplayWaterFile;
  constructor(file: DisplayWaterFile) {
    this.file = file;
    if (file.schema !== 1 || file.scope !== "display-only" || !Array.isArray(file.reaches) || !file.reaches.every((r) => typeof r === "string") ||
        !Array.isArray(file.coverage_bbox) || file.coverage_bbox.length !== 4 || !file.coverage_bbox.every(Number.isFinite) ||
        file.coverage_bbox[0] >= file.coverage_bbox[2] || file.coverage_bbox[1] >= file.coverage_bbox[3] || file.geojson?.type !== "FeatureCollection")
      throw new Error("Unsupported display-water file");
    this.reaches = new Set(file.reaches);
    const indexedRings: Ring[] = [], edges: Edge[] = [];
    let polygon = 0;
    for (const feature of file.geojson.features) {
      const g = feature.geometry;
      if (!g || (g.type !== "Polygon" && g.type !== "MultiPolygon")) throw new Error("Unsupported display-water geometry");
      for (const rings of g.type === "Polygon" ? [g.coordinates] : g.coordinates) {
        if (!rings.length || rings.some((ring) => ring.length < 4 || ring.some((p) => p.length !== 2 || !p.every(Number.isFinite)))) throw new Error("Invalid display-water ring");
        for (let r = 0; r < rings.length; r++) {
          const ring = rings[r], b: Box = [Infinity, Infinity, -Infinity, -Infinity], ownEdges: Edge[] = [];
          for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
            const p = ring[i];
            b[0] = Math.min(b[0], p[0]); b[1] = Math.min(b[1], p[1]); b[2] = Math.max(b[2], p[0]); b[3] = Math.max(b[3], p[1]);
            const edge = { a: ring[j], b: p, box: box(ring[j], p) };
            edges.push(edge); ownEdges.push(edge);
          }
          // A large coastal polygon can contain thousands of vertices and
          // islands. Scan only edges crossing this latitude, not every vertex.
          const count = Math.min(512, Math.max(1, Math.ceil(ring.length / 16)));
          const bins: Edge[][] = Array.from({ length: count }, () => []);
          const at = (y: number) => Math.max(0, Math.min(count - 1, Math.floor(count * (y - b[1]) / (b[3] - b[1] || 1))));
          for (const edge of ownEdges) for (let y = at(edge.box[1]); y <= at(edge.box[3]); y++) bins[y].push(edge);
          indexedRings.push({ polygon, hole: r > 0, box: b, bins });
        }
        polygon++;
      }
    }
    this.rings = new Grid(file.coverage_bbox, indexedRings);
    this.edges = new Grid(file.coverage_bbox, edges);
  }

  contains(p: Point): boolean {
    if (!p.every(Number.isFinite) || !overlaps(this.file.coverage_bbox, box(p, p))) return false;
    const outers = new Set<number>(), holes = new Set<number>();
    for (const ring of this.rings.query(box(p, p))) if (inRing(p, ring)) (ring.hole ? holes : outers).add(ring.polygon);
    return [...outers].some((id) => !holes.has(id));
  }

  /** The connected wet interval through this exact centreline point. Never
   * jump a bank/island to another channel; never exceed the physical width.
   * Mapping the same lateral rank across the interval avoids bank pile-ups. */
  channel(centre: Point, left: Point, right: Point, lateral: number): Point | null {
    if (!this.contains(centre)) return null;
    const d = sub(right, left), stops = [0, 0.5, 1];
    if (d[0] === 0 && d[1] === 0) return centre;
    for (const edge of this.edges.query(box(left, right))) {
      const v = sub(edge.b, edge.a), q = sub(edge.a, left), den = cross(d, v);
      if (Math.abs(den) < 1e-24) continue;
      const t = cross(q, v) / den, u = cross(q, d) / den;
      if (t > 0 && t < 1 && u >= 0 && u <= 1) stops.push(t);
    }
    // Coverage boundaries are support boundaries too, even if a polygon extends beyond them.
    const [w, s, e, n] = this.file.coverage_bbox;
    for (const [axis, bound] of [[0, w], [0, e], [1, s], [1, n]]) {
      const t = (bound - left[axis]) / d[axis];
      if (t > 0 && t < 1) stops.push(t);
    }
    const ordered = [...new Set(stops)].sort((a, b) => a - b);
    const at = (t: number): Point => [left[0] + t * d[0], left[1] + t * d[1]];
    const mid = ordered.indexOf(0.5);
    let a = mid, b = mid;
    while (a > 0 && this.contains(at((ordered[a - 1] + ordered[a]) / 2))) a--;
    while (b < ordered.length - 1 && this.contains(at((ordered[b] + ordered[b + 1]) / 2))) b++;
    if (a === b) return null;
    const rank = Math.max(0, Math.min(1, (lateral + 1) / 2));
    // Stay a microscopic distance inside: a polygon hole's boundary is not water.
    const t = ordered[a] + (ordered[b] - ordered[a]) * (1e-9 + rank * (1 - 2e-9));
    const p = at(t);
    return this.contains(p) ? p : null;
  }
}
