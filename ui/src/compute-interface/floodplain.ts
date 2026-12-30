import type { NetworkGeometry } from "./format";
import type { Layer } from "./messages";

type Pool = NonNullable<NetworkGeometry["pools"]>[number];

/** 2.1.4 used block:grid-index, one exact centre, area and a bed elevation.
 * New publications opt in explicitly. Never classify an ordinary point alone. */
export function isGroundCell(pool: Pool | undefined): boolean {
  if (!pool) return false;
  return pool.floodplain_cell ?? (
    /^[^:]+:[0-9]+$/.test(pool.id) && Number.isFinite(pool.bottom_m)
    && pool.points?.length === 1 && !pool.outline?.length && !pool.polygons?.length
    && pool.lon === pool.points[0][0] && pool.lat === pool.points[0][1]
  );
}

export type GroundCell = { pool: number; area: number };

export function groundCells(pools: NetworkGeometry["pools"]): GroundCell[] {
  return (pools ?? []).flatMap((p, pool) =>
    isGroundCell(p) && p.area_m2 > 0 && Number.isFinite(p.area_m2)
      && Number.isFinite(p.lon) && Number.isFinite(p.lat) ? [{ pool, area: p.area_m2 }] : []);
}

/** Matches the 1 cm moving-water cutoff in fdmr_math::shallow2d.
 * Stored films are not moving surface water. Never treat gaps as permanent
 * water, or use a level anomaly in place of the current water inventory. */
export function wetCells(
  cells: GroundCell[], volumes: Float64Array, count: number, layer: Layer,
  values?: Float64Array,
): { wetGround: Uint32Array; groundValue: Float32Array } {
  const ids: number[] = [], shown: number[] = [];
  if (volumes.length === count) {
    for (const cell of cells) {
      const depth = volumes[cell.pool] / cell.area;
      if (!Number.isFinite(depth) || depth <= 0.01) continue;
      ids.push(cell.pool);
      // A 1D channel velocity is undefined inside a 2D storage cell.
      shown.push(layer === "depth" ? depth : values?.[cell.pool] ?? NaN);
    }
  }
  return { wetGround: Uint32Array.from(ids), groundValue: Float32Array.from(shown) };
}
