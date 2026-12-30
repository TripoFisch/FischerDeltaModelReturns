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
  waterway_lines?: Point[][];
  unmodelled_connections?: { reach: string; lon: number; lat: number; name: string; detail: string }[];
  geojson: { type: "FeatureCollection"; features: { type: "Feature"; geometry: { type: "Polygon"; coordinates: Polygon } | { type: "MultiPolygon"; coordinates: Polygon[] } }[] };
}
type Edge = { a: Point; b: Point; box: Box };
type StreamEdge = Edge & { line: Point[]; end: number };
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
  private keyAt(x: number, y: number): number {
    const [w, s, e, n] = this.extent;
    const cx = Math.max(0, Math.min(63, Math.floor(64 * (x - w) / (e - w))));
    const cy = Math.max(0, Math.min(63, Math.floor(64 * (y - s) / (n - s))));
    return cy * 64 + cx;
  }
  cellAt(x: number, y: number): readonly T[] {
    return this.cells.get(this.keyAt(x, y)) ?? [];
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
  private streams: Grid<StreamEdge>;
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
    const streams: StreamEdge[] = [];
    for (const line of file.waterway_lines ?? []) {
      for (let i = 1; i < line.length; i++) {
        const a = line[i - 1], b = line[i];
        streams.push({ a, b, box: box(a, b), line, end: i });
      }
    }
    this.streams = new Grid(file.coverage_bbox, streams);
  }

  /** Transfer the real banks and holes once. The ambient pool engine has
   * no basemap and cannot infer them from the spacing of water samples. */
  poolBankSegments(): Float64Array {
    const [w, s, e, n] = this.file.coverage_bbox;
    const boundary: Point[] = [[w, s], [w, n], [e, n], [e, s], [w, s]];
    const rings = [boundary];
    let count = 4;
    for (const { geometry: g } of this.file.geojson.features) {
      for (const poly of g.type === "Polygon" ? [g.coordinates] : g.coordinates) {
        for (const ring of poly) {
          rings.push(ring);
          count += ring.length;
        }
      }
    }
    const packed = new Float64Array(4 * count);
    let offset = 0;
    for (const ring of rings) {
      let a = ring[ring.length - 1];
      for (const b of ring) {
        if (a[0] !== b[0] || a[1] !== b[1]) {
          packed[offset++] = a[0];
          packed[offset++] = a[1];
          packed[offset++] = b[0];
          packed[offset++] = b[1];
        }
        a = b;
      }
    }
    return packed.subarray(0, offset);
  }

  /** Some small tributaries are mapped as lines only. Two metres cover
   * tile simplification and rounding. Never infer a bank width from a line. */
  onStream([x, y]: Point): boolean {
    const [w, s, e, n] = this.file.coverage_bbox;
    if (!(w <= x && x <= e && s <= y && y <= n)) return false;
    const cos = Math.cos(y * Math.PI / 180), dy = 2 / 111195, dx = dy / Math.max(0.01, cos);
    return this.streams.query([x - dx, y - dy, x + dx, y + dy]).some(({ a, b }) => {
      const u = (b[0] - a[0]) * cos, v = b[1] - a[1];
      const px = (x - a[0]) * cos, py = y - a[1];
      const t = Math.min(1, Math.max(0, (px * u + py * v) / (u * u + v * v || 1)));
      return Math.hypot(px - u * t, py - v * t) <= dy;
    });
  }

  /** Only the ambient symbol may follow a detailed stream across the
   * routed river's section. Reject branches, short fragments and banks. */
  streamCrossing(centre: Point, left: Point, right: Point): Point | null {
    const cos = Math.cos(centre[1] * Math.PI / 180);
    const d = sub(right, left);
    const span = Math.hypot(d[0] * cos, d[1]) * 111195;
    if (!span || this.contains(centre)) return null;
    let hit: Point | null = null;
    for (const { a, b, line, end } of this.streams.query(box(left, right))) {
      const v = sub(b, a), q = sub(a, left), den = cross(d, v);
      if (Math.abs(den) < 1e-24) continue;
      const t = cross(q, v) / den, u = cross(q, d) / den;
      if (t < 0 || t > 1 || u < 0 || u > 1) continue;
      const length = Math.hypot(v[0] * cos, v[1]) * 111195;
      // Require ten continuous metres in both directions on this one
      // mapped path. Tile vertices need not be ten metres apart, but
      // each contributing segment must follow the channel within 45°.
      // Do not stitch ways or jump a reversal, branch or separate bank.
      const aligned = (edge: Point, metres: number) =>
        Math.sign(den) * cross(d, edge) * cos * 111195 ** 2 >= Math.SQRT1_2 * span * metres;
      if (hit || Math.abs(t - 0.5) * span > 25 || !aligned(v, length)) return null;
      const extendsAlong = (sign: -1 | 1, metres: number) => {
        for (let i = end + sign; metres < 10; i += sign) {
          if (i < 1 || i >= line.length) return false;
          const edge = sub(line[i], line[i - 1]);
          const m = Math.hypot(edge[0] * cos, edge[1]) * 111195;
          if (!m || !aligned(edge, m)) return false;
          metres += m;
        }
        return true;
      };
      if (!extendsAlong(-1, u * length) || !extendsAlong(1, (1 - u) * length)) return null;
      hit = [left[0] + t*d[0], left[1] + t*d[1]];
    }
    if (!hit) return null;
    const [w, s, e, n] = this.file.coverage_bbox;
    if ([centre, hit].some(([x, y]) => x < w || x > e || y < s || y > n)) return null;
    const step = sub(hit, centre);
    for (const {a, b} of this.edges.query(box(centre, hit))) {
      const v = sub(b, a), q = sub(a, centre), den = cross(step, v);
      if (Math.abs(den) < 1e-24) continue;
      const t = cross(q, v) / den, u = cross(q, step) / den;
      if (t >= 0 && t <= 1 && u >= 0 && u <= 1) return null;
    }
    return hit;
  }

  contains(p: Point): boolean {
    const px = p[0], py = p[1];
    if (!Number.isFinite(px) || !Number.isFinite(py)) return false;
    const [w, s, e, n] = this.file.coverage_bbox;
    if (px < w || px > e || py < s || py > n) return false;
    const candidates = this.rings.cellAt(px, py);
    if (!candidates.length) return false;
    let outers: number[] | null = null;
    let holes: Set<number> | null = null;
    for (let i = 0; i < candidates.length; i++) {
      const ring = candidates[i];
      if (px < ring.box[0] || px > ring.box[2] || py < ring.box[1] || py > ring.box[3]) continue;
      if (inRing(p, ring)) {
        if (ring.hole) (holes ??= new Set()).add(ring.polygon);
        else (outers ??= []).push(ring.polygon);
      }
    }
    if (!outers) return false;
    if (!holes) return true;
    for (let i = 0; i < outers.length; i++) if (!holes.has(outers[i])) return true;
    return false;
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
