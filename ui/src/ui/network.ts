// Placing things in a channel network on the map: drawing only.
// The compute engine answers with an element (a channel, or a pool after the
// channels) and a fraction along it; this turns those into longitude and
// latitude using the published channel lines and junction positions.

import type { Cut, NetworkGeometry } from "../compute-interface/format";
import { cumulative, metres, pointOnLine } from "./reach";

/** The network's own part of a channel: (from, to) as fractions along it. */
export function ownPart(cut: Cut | undefined): [number, number] {
  if (!cut) return [0, 1];
  return cut.inside === "down" ? [0, cut.at] : [cut.at, 1];
}

export class NetworkPlace {
  private cum: Float64Array[];
  private poolCentre: [number, number][];
  private poolRadiusM: number[];

  /** Channels another reach tracks (a mesh covers them) or draws (a river beside them, #189): not shown, not offered for releases. */
  readonly hidden: Set<number>;

  /** Channels cut by the join: shown and offered only on the network's side. */
  readonly cut: Map<number, Cut>;

  constructor(readonly id: string, readonly geometry: NetworkGeometry, hidden: number[] = [], cuts: Cut[] = []) {
    this.hidden = new Set(hidden);
    this.cut = new Map(cuts.map((c) => [c.element, c]));
    this.cum = geometry.lines.map(cumulative);
    const at = new Map(geometry.nodes.map((n) => [n.id, [n.lon, n.lat] as [number, number]]));
    this.poolCentre = (geometry.pools ?? []).map((p) => {
      if (p.lon !== undefined && p.lat !== undefined) return [p.lon, p.lat];
      const pts = p.nodes.map((n) => at.get(n)).filter((x): x is [number, number] => !!x);
      if (!pts.length) return [0, 0];
      return [pts.reduce((s, q) => s + q[0], 0) / pts.length, pts.reduce((s, q) => s + q[1], 0) / pts.length];
    });
    // Parcels in a pool are spread over a disc about the pool's size.
    this.poolRadiusM = (geometry.pools ?? []).map((p) => Math.sqrt(p.area_m2 / Math.PI) * 0.6);
  }

  /** Half a channel's width, m, to spread its particles across: cartographic
   * `display_width_m` where declared for wide bays/straits, else hydraulic `width_m`. */
  halfWidth(e: number): number {
    const el = this.geometry.elements[e];
    const w = el?.display_width_m ?? el?.width_m;
    return w && w > 0 ? w / 2 : 25;
  }

  get channels(): number {
    return this.geometry.lines.length;
  }

  /** Where element `e` at fraction `f` is, nudged sideways by `lateral` x `halfWidthM`.
   * For a pool, `seed` spreads things steadily over it: on its published
   * water points where it has them, else over a disc about its size. */
  place(e: number, f: number, lateral = 0, halfWidthM = 0, seed = 0): [number, number] {
    if (e < this.channels) return pointOnLine(this.geometry.lines[e], this.cum[e], f, lateral, halfWidthM);
    const p = e - this.channels;
    const pts = this.geometry.pools?.[p]?.points;
    if (pts?.length) return pts[(seed * 2654435761) % pts.length];
    const [lon, lat] = this.poolCentre[p] ?? [0, 0];
    const a = ((seed * 2654435761) % 1000) / 1000 * 2 * Math.PI;
    const r = Math.sqrt(((seed * 40503) % 997) / 997) * (this.poolRadiusM[p] ?? 0);
    const kx = Math.cos((lat * Math.PI) / 180);
    return [lon + (r * Math.cos(a)) / (111_195 * kx), lat + (r * Math.sin(a)) / 111_195];
  }

  /** The channel (or off-fairway mapped lake/bay pool) nearest a point, for placing a release. */
  nearest(lon: number, lat: number): { element: number; fraction: number; metres: number } {
    let best = { element: 0, fraction: 0, metres: Infinity };
    this.geometry.lines.forEach((line, e) => {
      if (this.hidden.has(e)) return;
      const c = this.cum[e];
      const [a, b] = ownPart(this.cut.get(e));
      line.forEach((p, i) => {
        if (c[i] < a || c[i] > b) return;
        const d = metres(p, [lon, lat]);
        if (d < best.metres) best = { element: e, fraction: c[i], metres: d };
      });
    });
    // If clicked outside the nearest channel's hydraulic width and closer to a mapped pool water point,
    // place the release directly into that pool (`element = this.channels + p`)!
    const chHalf = best.element < this.channels ? (this.geometry.elements[best.element]?.width_m ?? 50) / 2 : 25;
    if (best.metres > Math.max(chHalf, 120) && this.geometry.pools?.length) {
      this.geometry.pools.forEach((pool, p) => {
        for (const pt of pool.points ?? []) {
          const d = metres(pt, [lon, lat]);
          if (d < best.metres) {
            best = { element: this.channels + p, fraction: 0, metres: d };
          }
        }
      });
    }
    return best;
  }
}
