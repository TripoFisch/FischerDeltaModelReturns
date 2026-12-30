import type { NetworkGeometry } from "../compute-interface/format";

type Pool = NonNullable<NetworkGeometry["pools"]>[number];
type Ring = [number, number][];

function closed(ring: Ring): boolean {
  return ring.length >= 4 && ring.every(([x, y]) => Number.isFinite(x) && Number.isFinite(y))
    && ring[0][0] === ring[ring.length - 1][0] && ring[0][1] === ring[ring.length - 1][1];
}

/** The generator resolves islands and disconnected shores before publication.
 * Older bundles can contain unrelated open paths. Never invent a closing
 * chord, fill each member way, or drop just a malformed island. */
export function poolShape(pool?: Pick<Pool, "outline" | "polygons">): GeoJSON.MultiPolygon | null {
  const coordinates = pool?.polygons ?? (pool?.outline?.length === 1 ? [pool.outline] : []);
  if (!coordinates.length || !coordinates.every((polygon) => polygon.length && polygon.every(closed))) return null;
  return { type: "MultiPolygon", coordinates };
}
