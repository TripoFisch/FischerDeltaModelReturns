// Stable across frames and styles. Bump whenever same-name PMTiles assets are
// replaced, and activate those assets before releasing the revised viewer.
// Otherwise a cached archive header can retain the former map bounds for a day.
export const BASEMAP_REVISION = "coverage-20261211-v192";

export function basemapUrl(base: string, region: string): string {
  return `pmtiles://${base}basemap/${region}.pmtiles?v=${BASEMAP_REVISION}`;
}
