// The seabed (#107): drawing only. The bottom from the region's bathymetry
// sources, built off-cycle by tools/seabed.py into files beside the basemap:
// Terrarium elevation tiles (`<region>.seabed.pmtiles`), labelled isobaths
// (`<region>.isobaths.pmtiles`) and what they are (`<region>.seabed.json`:
// the datum, each source's credit and where it is drawn, and the model's own
// bed where it differs from the survey). All from our own server.
//
// Each zone's tiles stop at its own deepest zoom (3 m sources to zoom 16,
// 30 m ones to 12); deeper than that, the `seabed://` tiles are cut from the
// deepest tile there is and resampled here, so the whole map has a bottom at
// every zoom. A pixel at exactly 0 m is not water (or no survey covers it).

import { addProtocol, Popup, type ExpressionSpecification, type Map } from "maplibre-gl";
import { PMTiles } from "pmtiles";
import { whenLoaded } from "./map";
import type { Flavor } from "./map";

const TILE = 256;

export interface SeabedSource {
  id: string;
  title: string;
  credit: string;
  ref: string;
  resolution_m: number;
  datum: string;
  /** Where this source is the one drawn (finer sources cut out), in degrees. */
  outline: GeoJSON.Polygon | GeoJSON.MultiPolygon | null;
}

export interface ModelBed extends GeoJSON.FeatureCollection {
  margin_m: number;
  triangles_checked: number;
  reach: string;
  note: string;
}

export interface SeabedInfo {
  datum: string;
  datum_note: string;
  built: string;
  sources: SeabedSource[];
  /** The chart datum's offset from the surface's datum near the region's main gauge, for the readout. */
  readout: { chart_datum?: string; to_chart_datum_m?: number; where?: string };
  model_bed?: ModelBed;
}

// --- Elevation tiles, and deeper zooms cut from them -----------------------------------------

const archives = new globalThis.Map<string, PMTiles>();
const decoded = new globalThis.Map<string, Float32Array | null>(); // a few hundred tiles, least recently used dropped

function archive(region: string): PMTiles {
  const a = archives.get(region);
  if (!a) throw new Error(`no seabed archive for ${region}`);
  return a;
}

async function decode(bytes: ArrayBuffer): Promise<Float32Array> {
  const bmp = await createImageBitmap(new Blob([bytes], { type: "image/png" }), { premultiplyAlpha: "none", colorSpaceConversion: "none" });
  const c = new OffscreenCanvas(TILE, TILE);
  const g = c.getContext("2d", { willReadFrequently: true })!;
  g.drawImage(bmp, 0, 0);
  const px = g.getImageData(0, 0, TILE, TILE).data;
  const e = new Float32Array(TILE * TILE);
  for (let i = 0; i < e.length; i++) e[i] = px[4 * i] * 256 + px[4 * i + 1] + px[4 * i + 2] / 256 - 32768;
  return e;
}

async function stored(region: string, z: number, x: number, y: number): Promise<{ bytes: ArrayBuffer; e: () => Promise<Float32Array> } | null> {
  const r = await archive(region).getZxy(z, x, y);
  if (!r?.data) return null;
  const k = `${region}/${z}/${x}/${y}`;
  return {
    bytes: r.data,
    e: async () => {
      let v = decoded.get(k);
      if (!v) {
        v = await decode(r.data);
        decoded.set(k, v);
        if (decoded.size > 300) decoded.delete(decoded.keys().next().value!);
      }
      return v;
    },
  };
}

/** The deepest stored tile holding tile (z, x, y): itself or an ancestor. */
async function deepest(region: string, z: number, x: number, y: number) {
  const h = await archive(region).getHeader();
  for (let up = 0; z - up >= h.minZoom; up++) {
    const t = await stored(region, z - up, x >> up, y >> up);
    if (t) return { up, t };
  }
  return null;
}

/** A square of an ancestor's elevations at 256 x 256, bilinear between water pixels; off the water stays 0. */
function cut(e: Float32Array, up: number, x: number, y: number): Float32Array {
  const k = 2 ** up, size = TILE / k;
  const ox = (x % k) * size, oy = (y % k) * size;
  const out = new Float32Array(TILE * TILE);
  const at = (c: number, r: number) => e[Math.min(TILE - 1, Math.max(0, r)) * TILE + Math.min(TILE - 1, Math.max(0, c))];
  for (let r = 0; r < TILE; r++) {
    const sy = oy + ((r + 0.5) / TILE) * size - 0.5;
    const y0 = Math.floor(sy), fy = sy - y0;
    for (let c = 0; c < TILE; c++) {
      const sx = ox + ((c + 0.5) / TILE) * size - 0.5;
      const x0 = Math.floor(sx), fx = sx - x0;
      const near = at(Math.round(sx), Math.round(sy));
      if (near === 0) continue; // not water
      const a = at(x0, y0), b = at(x0 + 1, y0), d = at(x0, y0 + 1), f = at(x0 + 1, y0 + 1);
      // Next to the shore a neighbour is 0 (not water): keep the nearest water pixel there.
      out[r * TILE + c] = a && b && d && f ? (a * (1 - fx) + b * fx) * (1 - fy) + (d * (1 - fx) + f * fx) * fy : near;
    }
  }
  return out;
}

async function encode(e: Float32Array): Promise<ArrayBuffer> {
  const img = new ImageData(TILE, TILE);
  for (let i = 0; i < e.length; i++) {
    const v = Math.min(65535.99, Math.max(0, e[i] + 32768));
    const r = Math.floor(v / 256), g = Math.floor(v - r * 256);
    img.data[4 * i] = r;
    img.data[4 * i + 1] = g;
    img.data[4 * i + 2] = Math.floor((v - r * 256 - g) * 256);
    img.data[4 * i + 3] = 255;
  }
  const c = new OffscreenCanvas(TILE, TILE);
  c.getContext("2d")!.putImageData(img, 0, 0);
  return (await c.convertToBlob({ type: "image/png" })).arrayBuffer();
}

let flat: Promise<ArrayBuffer> | null = null; // a tile with no water: where nothing is stored

addProtocol("seabed", async (params) => {
  // seabed://<region>/<z>/<x>/<y>
  const [region, zs, xs, ys] = params.url.replace("seabed://", "").split("/");
  const z = +zs, x = +xs, y = +ys;
  const found = await deepest(region, z, x, y);
  if (!found) return { data: await (flat ??= encode(new Float32Array(TILE * TILE))) };
  if (found.up === 0) return { data: found.t.bytes };
  return { data: await encode(cut(await found.t.e(), found.up, x, y)) };
});

// --- The readout ------------------------------------------------------------------------------

function inside(lon: number, lat: number, g: GeoJSON.Polygon | GeoJSON.MultiPolygon): boolean {
  const polys = g.type === "Polygon" ? [g.coordinates] : g.coordinates;
  for (const rings of polys) {
    let isIn = false;
    for (const ring of rings) {
      for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
        const [xi, yi] = ring[i], [xj, yj] = ring[j];
        if (yi > lat !== yj > lat && lon < ((xj - xi) * (lat - yi)) / (yj - yi) + xi) isIn = !isIn;
      }
    }
    if (isIn) return true; // holes are rings too: even-odd over all of a polygon's rings
  }
  return false;
}

export interface DepthHere {
  /** m below the surface's datum (positive down); negative where the bed dries above it. */
  depth: number;
  source: SeabedSource | null;
  /** The zoom of the tile read: its pixel's size on the ground. */
  pixel_m: number;
}

/** The surveyed depth at a point, from the deepest tile there, and the source drawn there; null off the water. */
export async function depthAt(region: string, info: SeabedInfo, lon: number, lat: number): Promise<DepthHere | null> {
  const h = await archive(region).getHeader();
  const z = h.maxZoom;
  const n = 2 ** z;
  const fx = ((lon + 180) / 360) * n;
  const fy = ((1 - Math.asinh(Math.tan((lat * Math.PI) / 180)) / Math.PI) / 2) * n;
  const found = await deepest(region, z, Math.floor(fx), Math.floor(fy));
  if (!found) return null;
  const k = 2 ** found.up;
  const col = Math.min(TILE - 1, Math.floor(((fx / k) % 1) * TILE));
  const row = Math.min(TILE - 1, Math.floor(((fy / k) % 1) * TILE));
  const e = (await found.t.e())[row * TILE + col];
  if (e === 0) return null;
  const source = info.sources.find((s) => s.outline && inside(lon, lat, s.outline)) ?? null;
  const pixel_m = ((2 * Math.PI * 6378137) / 2 ** (z - found.up) / TILE) * Math.cos((lat * Math.PI) / 180);
  return { depth: -e, source, pixel_m };
}

// --- The layers -------------------------------------------------------------------------------

// Shallow to deep, pale to dark in both styles: a ramp in one hue family, so
// the depth reads at a glance and the particles' colours stay apart from it.
// The bed that dries (above the datum, on the flats) is sand-coloured.
const RAMP: Record<Flavor, [number, string][]> = {
  dark: [[-4000, "#0b1226"], [-1000, "#111b38"], [-200, "#17274b"], [-100, "#1c335c"], [-50, "#22416e"], [-20, "#2a5482"], [-10, "#326996"], [-5, "#3c7fa6"], [-0.05, "#4d95b3"], [0, "rgba(0,0,0,0)"], [0.05, "#7d7a5c"], [3, "#9a946c"]],
  light: [[-4000, "#173a5e"], [-1000, "#1f4d78"], [-200, "#2b6593"], [-100, "#3a7cab"], [-50, "#4e93c0"], [-20, "#69aad1"], [-10, "#86c0de"], [-5, "#a6d4e8"], [-0.05, "#c8e6f1"], [0, "rgba(0,0,0,0)"], [0.05, "#e2d7a8"], [3, "#d3c58c"]],
};
/** The ramp's legend: [depth (m, positive down), colour]. */
export function seabedLegend(f: Flavor): [number, string][] {
  return RAMP[f].filter(([v]) => v < 0 && v >= -200).map(([v, c]) => [Math.round(-v), c] as [number, string]).reverse();
}

const PAINT: Record<Flavor, { shadow: string; highlight: string; accent: string; line: string; label: string; halo: string }> = {
  dark: { shadow: "#000000", highlight: "#b9c9d8", accent: "#0a0f14", line: "rgba(185, 214, 235, 0.55)", label: "#c9dbe9", halo: "#10171a" },
  light: { shadow: "#1d3347", highlight: "#ffffff", accent: "#2b4258", line: "rgba(30, 80, 120, 0.55)", label: "#1f4f74", halo: "#f2f6f8" },
};
// Okabe-Ito reddish purple and orange: apart from each other for colour-blind
// readers, and from the blue depth colours under them.
const BED = { deeper: "#CC79A7", shallower: "#E69F00" };
const FONT = ["Noto Sans Regular"];
// Relief shading a little stronger close in, where the sand waves and the scour are.
const EXAGGERATION = ["interpolate", ["linear"], ["zoom"], 8, 0.4, 13, 0.55, 16, 0.8] as unknown as ExpressionSpecification;

export type SeabedPart = "relief" | "shade" | "isobaths" | "model_bed";
const LAYERS: Record<SeabedPart, string[]> = {
  relief: ["seabed-relief"],
  shade: ["seabed-shade"],
  isobaths: ["seabed-isobaths", "seabed-isobath-labels"],
  model_bed: ["seabed-model-bed", "seabed-model-bed-edge"],
};
/** Layers that sit with the basemap's water, under its roads and names (map.ts keeps them there on a change of style). */
export const UNDER = { "fdmr:under": true };

/** Where the seabed goes: just above the basemap's water, under its roads, bridges and names. */
export function underLabels(map: Map): string | undefined {
  const ids = map.getStyle().layers.map((l) => l.id);
  let k = ids.indexOf("water");
  if (k < 0) return undefined;
  while (k < ids.length && (ids[k].startsWith("water") || ids[k].startsWith("seabed-") || ids[k].startsWith("chart-under"))) k++;
  return ids[k];
}

/** Read the region's seabed files and add its layers, hidden. Resolves with what the files say, or null if there are none. */
export async function addSeabed(map: Map, base: string, region: string, flavor: Flavor, describeBed: (p: Record<string, number>) => string): Promise<SeabedInfo | null> {
  const url = `${base}basemap/${region}.seabed.pmtiles`;
  let info: SeabedInfo;
  try {
    info = await fetch(`${base}basemap/${region}.seabed.json`).then((r) => {
      if (!r.ok) throw new Error(`${r.status}`);
      return r.json();
    });
  } catch {
    return null; // this region has no seabed yet
  }
  const a = new PMTiles(url);
  archives.set(region, a);
  const h = await a.getHeader();
  const credit = [...new Set(info.sources.map((s) => s.credit))].join("; ");
  await new Promise<void>((done) => whenLoaded(map, () => done()));
  map.addSource("seabed", {
    type: "raster-dem",
    tiles: [`seabed://${region}/{z}/{x}/{y}`],
    tileSize: TILE,
    encoding: "terrarium",
    minzoom: h.minZoom,
    maxzoom: 16,
    bounds: [h.minLon, h.minLat, h.maxLon, h.maxLat],
    attribution: credit,
  });
  const before = underLabels(map);
  const p = PAINT[flavor];
  map.addLayer({ id: "seabed-relief", type: "color-relief", source: "seabed", metadata: UNDER, layout: { visibility: "none" }, paint: { "color-relief-color": ramp(flavor), "color-relief-opacity": 0.9 } }, before);
  map.addLayer({
    id: "seabed-shade", type: "hillshade", source: "seabed", metadata: UNDER, layout: { visibility: "none" },
    paint: { "hillshade-shadow-color": p.shadow, "hillshade-highlight-color": p.highlight, "hillshade-accent-color": p.accent, "hillshade-exaggeration": EXAGGERATION },
  }, before);
  map.addSource("isobaths", { type: "vector", url: `pmtiles://${base}basemap/${region}.isobaths.pmtiles`, attribution: credit });
  map.addLayer({
    id: "seabed-isobaths", type: "line", source: "isobaths", "source-layer": "isobaths", metadata: UNDER, layout: { visibility: "none", "line-join": "round" },
    paint: { "line-color": p.line, "line-width": ["match", ["get", "depth"], [10, 20, 50, 100, 200], 1.25, 0.8] as unknown as ExpressionSpecification },
  }, before);
  // Labelled as a chart labels its depth contours: the depth along the line.
  map.addLayer({
    id: "seabed-isobath-labels", type: "symbol", source: "isobaths", "source-layer": "isobaths", layout: {
      visibility: "none", "symbol-placement": "line", "symbol-spacing": 280, "text-field": ["concat", ["to-string", ["get", "depth"]], " m"],
      "text-font": FONT, "text-size": 10.5, "text-keep-upright": true, "text-max-angle": 30,
    },
    paint: { "text-color": p.label, "text-halo-color": p.halo, "text-halo-width": 1.5 },
  });
  if (info.model_bed?.features.length) {
    map.addSource("model-bed", { type: "geojson", data: info.model_bed });
    const colour = ["case", [">", ["get", "diff"], 0], BED.deeper, BED.shallower] as unknown as ExpressionSpecification;
    map.addLayer({ id: "seabed-model-bed", type: "fill", source: "model-bed", layout: { visibility: "none" }, paint: { "fill-color": colour, "fill-opacity": 0.45 } });
    map.addLayer({ id: "seabed-model-bed-edge", type: "line", source: "model-bed", layout: { visibility: "none" }, paint: { "line-color": colour, "line-width": 0.6 } });
    const popup = new Popup({ closeButton: true, maxWidth: "20rem" });
    map.on("click", "seabed-model-bed", (e) => {
      const f = e.features?.[0];
      if (f) popup.setLngLat(e.lngLat).setHTML(describeBed(f.properties as Record<string, number>)).addTo(map);
    });
  }
  return info;
}

function ramp(f: Flavor): ExpressionSpecification {
  return ["interpolate", ["linear"], ["elevation"], ...RAMP[f].flat()] as unknown as ExpressionSpecification;
}

export const MODEL_BED_COLOUR = BED;

/** Show or hide one part of the seabed. */
export function showSeabed(map: Map, part: SeabedPart, on: boolean): void {
  for (const id of LAYERS[part]) if (map.getLayer(id)) map.setLayoutProperty(id, "visibility", on ? "visible" : "none");
}

/** The seabed's colours for a map style (after map.ts has changed the basemap). */
export function restyleSeabed(map: Map, f: Flavor): void {
  const p = PAINT[f];
  const set = (id: string, k: string, v: unknown) => map.getLayer(id) && map.setPaintProperty(id, k as never, v as never);
  set("seabed-relief", "color-relief-color", ramp(f));
  set("seabed-shade", "hillshade-shadow-color", p.shadow);
  set("seabed-shade", "hillshade-highlight-color", p.highlight);
  set("seabed-shade", "hillshade-accent-color", p.accent);
  set("seabed-isobaths", "line-color", p.line);
  set("seabed-isobath-labels", "text-color", p.label);
  set("seabed-isobath-labels", "text-halo-color", p.halo);
}

