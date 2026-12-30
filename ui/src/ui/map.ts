// The map and its layers: drawing only (specification section 8.4).
// The self-hosted basemap, the river, flow particles and pollutant particles,
// the pollutant's colour faded toward neutral as certainty falls.

import {
  AttributionControl,
  Map,
  Marker,
  Popup,
  NavigationControl,
  addProtocol,
  setWorkerUrl,
  type ExpressionSpecification,
  type GeoJSONSource,
  type StyleSpecification,
} from "maplibre-gl";
import mapWorkerUrl from "maplibre-gl/dist/maplibre-gl-worker.mjs?url";
import "maplibre-gl/dist/maplibre-gl.css";
import { Protocol } from "pmtiles";
import { layers, namedFlavor } from "@protomaps/basemaps";

// MapLibre runs its own worker; ship it with the page rather than fetch it from elsewhere.
setWorkerUrl(mapWorkerUrl);
// The basemap is one PMTiles file on our own server, read in pieces (specification 5.1).
addProtocol("pmtiles", new Protocol().tile);
import { isGroundCell } from "../compute-interface/floodplain";
import type { Frame } from "../compute-interface/messages";
import { colour, fade, FLOOD_OVER, FLOOD_WATER, POLLUTANT_STOPS } from "./layers";
import type { Catchment, MeshGeometry, NetworkGeometry, TimeScaleMaps, UnmodelledWater } from "../compute-interface/format";
import type { MeshPlace } from "./mesh";
import type { NetworkPlace } from "./network";
import type { Reach } from "./reach";
import type { DisplayWater } from "./displayWater";
import { paletteColour } from "./palette";
import { basemapUrl } from "./basemap";
import { MIN_VISIBLE_LOG_MGL, volumeShapeFor, type ParticleShape, type ParticleSink } from "./particleCanvas";

const MAX_DRAWN_PARCELS = 4000;
// Screen pixels of a mesh's water per flow particle drawn (about one per 8 x 8 px):
// enough to read the currents, sparse enough that the open coast stays dark at a
// regional zoom. Zoomed in, every particle is drawn.
const PX_PER_MESH_PARTICLE = 64;

function pollutantColour(certainty: number): ExpressionSpecification {
  return ["interpolate", ["linear"], ["get", "c"], ...POLLUTANT_STOPS.flatMap(([v, h]) => [v, fade(h, certainty)])] as ExpressionSpecification;
}
/** Maps whose style has loaded. Once it has, layers can be added at any time;
 * `isStyleLoaded()` is no guide, as it reads false while any source is updating,
 * which with particles moving is nearly always. */
const loadedMaps = new WeakSet<Map>();

/** Run `fn` now if the map has loaded, or when it does. */
export function whenLoaded(map: Map, fn: () => void): void {
  if (loadedMaps.has(map)) fn();
  else map.once("load", fn);
}

let drawnCertainty = 1;
let drawnRings = false;
export const RING = paletteColour("--cadmium-signal-light"); // the release ring, in the palette's accent

/** The basemap's two styles: dark (the default) and light. */
export type Flavor = "dark" | "light";

/** The page's own folder: fonts, icons and tiles all come from our own server, nothing from a third party. */
export const BASE = location.href.replace(/[?#].*$/, "").replace(/[^/]*$/, "");

function basemapStyle(region: string, flavor: Flavor): StyleSpecification {
  return {
    version: 8,
    glyphs: `${BASE}basemap/assets/fonts/{fontstack}/{range}.pbf`,
    sprite: `${BASE}basemap/assets/sprites/v4/${flavor}`,
    sources: {
      protomaps: {
        type: "vector",
        url: basemapUrl(BASE, region),
        attribution: '<a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a>',
      },
    },
    layers: layers("protomaps", namedFlavor(flavor), { lang: "en" }),
  };
}

// Plain water's particles: pale on the dark map, a deep blue on the light one.
export const PLAIN: Record<Flavor, string> = { dark: "#cfe6ff", light: "#1f5f99" };

/** Change the basemap's style and keep everything the app has added: layers
 * marked as under the labels (the seabed, the charts' areas) go back just
 * above the basemap's water, the rest on top as they were. */
/** Maps whose style is being changed: feature state cannot be set until the new one is in. */
const changing = new WeakSet<Map>();
export const restyling = (map: Map) => changing.has(map);

export function setFlavor(map: Map, region: string, flavor: Flavor): void {
  changing.add(map);
  map.once("style.load", () => changing.delete(map));
  map.setStyle(basemapStyle(region, flavor), {
    diff: false,
    transformStyle: (prev, next) => {
      if (!prev) return next;
      const mine = prev.layers.filter((l) => !next.layers.some((n) => n.id === l.id));
      const under = mine.filter((l) => (l.metadata as Record<string, unknown> | undefined)?.["fdmr:under"]);
      const over = mine.filter((l) => !under.includes(l));
      const ls = [...next.layers];
      let k = ls.findIndex((l) => l.id === "water");
      while (k >= 0 && k < ls.length && ls[k].id.startsWith("water")) k++;
      ls.splice(k < 0 ? ls.length : k, 0, ...under);
      const sources = { ...prev.sources, ...next.sources };
      return { ...next, sources, layers: [...ls, ...over] };
    },
  });
  map.once("style.load", () => {
    if (map.getLayer("flow")) map.setPaintProperty("flow", "circle-color", ["coalesce", ["get", "col"], PLAIN[flavor]]);
  });
}

export function createMap(
  container: HTMLElement,
  reach: Reach,
  region: string,
  flavor: Flavor = "dark",
  initialView?: { lon: number; lat: number; zoom: number },
): Map {
  const hasHashView = /[#&]view=/.test(location.hash);
  if (!hasHashView && initialView) viewTouched = true;
  const map = new Map({
    container,
    style: basemapStyle(region, flavor),
    // A view in the address (a shared link) wins; next a region's declared initial_view; otherwise fit the river.
    ...(hasHashView
      ? {}
      : initialView
        ? { center: [initialView.lon, initialView.lat] as [number, number], zoom: initialView.zoom }
        : { bounds: reach.bounds(), fitBoundsOptions: { padding: 40 } }),
    attributionControl: false,
    hash: "view", // the view lives in the address (#view=zoom/lat/lon), so a view can be shared
  });
  map.addControl(new AttributionControl({ compact: true }), "bottom-right");
  // Keep the view inside the region's basemap extract, so its edges never show.
  map.once("sourcedata", () => {
    const b = (map.getSource("protomaps") as { bounds?: [number, number, number, number] } | undefined)?.bounds;
    if (b) map.setMaxBounds([b[0], b[1], b[2], b[3]]);
  });
  map.addControl(new NavigationControl({ showCompass: false }), "top-right");
  // Once the visitor moves the map, the reaches loading later leave the view alone.
  map.on("movestart", (e) => {
    if ((e as { originalEvent?: Event }).originalEvent) viewTouched = true;
  });
  map.once("load", () => loadedMaps.add(map));
  map.on("load", () => {
    // No line for the river: its water shows as flow particles only, as every reach's does.
    const empty: GeoJSON.FeatureCollection = { type: "FeatureCollection", features: [] };
    map.addSource("flow", { type: "geojson", data: empty });
    map.addLayer({
      id: "flow",
      type: "circle",
      source: "flow",
      paint: {
        "circle-radius": ["interpolate", ["linear"], ["zoom"], 6, 0.8, 12, 2.5],
        "circle-color": ["coalesce", ["get", "col"], PLAIN[flavor]],
        // Plain water fades where it is slow; coloured by a field, every particle shows its colour.
        "circle-opacity": ["case", ["has", "col"], 0.95, ["interpolate", ["linear"], ["get", "s"], 0, 0.35, 1.5, 0.9]],
      },
    });
    map.addSource("pollutant", { type: "geojson", data: empty });
    map.addLayer({
      id: "pollutant",
      type: "circle",
      source: "pollutant",
      paint: {
        "circle-radius": ["interpolate", ["linear"], ["zoom"], 6, 1.6, 12, 4],
        "circle-color": pollutantColour(1),
        "circle-opacity": 0.9,
      },
    });
  });
  return map;
}

// The first view: the river, widened to each reach as it loads, unless the
// address held a view or the visitor has moved the map since.
let viewBounds: [number, number, number, number] | null = null;
let viewTouched = /[#&]view=/.test(location.hash);
// A view put in the address of a page already open (a link pasted into the same tab)
// arrives as a hashchange, not a new load: it wins too (#142). The map's own address
// updates use history.replaceState, which fires no hashchange, so they do not count.
addEventListener("hashchange", () => {
  if (/[#&]view=/.test(location.hash)) viewTouched = true;
});

/** Keep every popup clear of a panel over the map (#141): MapLibre keeps a popup inside
 * the map, but a panel laid over the map's foot hides part of it there. When a popup
 * opens (any overlay's: they all add a .maplibregl-popup to the map):
 * - hung below its point (a point near the top), it is cut to the room above the panel
 *   and scrolls within, since moving the map would push the point off the top;
 * - above its point, the map is moved up just enough that it ends above the panel. */
export function keepPopupsClear(map: Map, panel: () => Element | null): void {
  const GAP = 10;
  const check = (popup: Element) =>
    requestAnimationFrame(() => {
      const p = panel()?.getBoundingClientRect();
      const content = popup.querySelector<HTMLElement>(".maplibregl-popup-content");
      const r = popup.getBoundingClientRect();
      const top = map.getContainer().getBoundingClientRect().top;
      if (!p || !content || !r.height) return;
      const over = r.bottom + GAP - p.top;
      if (over <= 0) return;
      if (/maplibregl-popup-anchor-top/.test(popup.className)) {
        const room = p.top - GAP - content.getBoundingClientRect().top;
        content.style.boxSizing = "border-box"; // the cap includes the content's padding
        content.style.maxHeight = `${Math.max(80, room)}px`;
        content.style.overflowY = "auto";
        return;
      }
      // Never past the top of the map: a tall popup is shown from its top down.
      map.panBy([0, Math.min(over, r.top - top - GAP)], { duration: 250 });
    });
  new MutationObserver((changes) => {
    for (const c of changes) for (const n of c.addedNodes) if (n instanceof Element && n.classList.contains("maplibregl-popup")) check(n);
  }).observe(map.getContainer(), { childList: true });
}

/** Widen the first view to take in these points (drawing only). */
export function widenView(map: Map, lons: number[], lats: number[]): void {
  if (viewTouched || !lons.length) return;
  const b: [number, number, number, number] = [Math.min(...lons), Math.min(...lats), Math.max(...lons), Math.max(...lats)];
  if (!viewBounds) {
    const c = map.getBounds();
    viewBounds = [c.getWest(), c.getSouth(), c.getEast(), c.getNorth()];
  }
  viewBounds = [Math.min(viewBounds[0], b[0]), Math.min(viewBounds[1], b[1]), Math.max(viewBounds[2], b[2]), Math.max(viewBounds[3], b[3])];
  // Room at the top for the title and at the bottom for the controls.
  map.fitBounds(viewBounds, { padding: { top: 70, bottom: 190, left: 30, right: 30 }, duration: 0 });
}

const waterOpacity = new WeakMap<Map, number>();

/** Set the fill opacity of mesh water blankets (faint over bathymetry/contours), remembered for late-loading reaches.
 *  Flooded-island and lake pools (`pools-*`) keep full mapped-water visibility so particles never float on black land. */
export function setWaterFillOpacity(map: Map, opacity: number): void {
  waterOpacity.set(map, opacity);
  const layers = map.getStyle()?.layers;
  if (!layers) return;
  for (const l of layers) {
    if (/^mesh-/.test(l.id) && l.type === "fill") map.setPaintProperty(l.id, "fill-opacity", opacity);
  }
}

/** Draw a mesh reach's water (docs/format.md, 2D reaches) under the particles as one MultiPolygon feature. */
export function addMesh(map: Map, id: string, g: MeshGeometry): void {
  const add = () => {
    const src = `mesh-${id}`;
    if (map.getSource(src)) return;
    map.addSource(src, {
      type: "geojson",
      data: {
        type: "Feature",
        properties: {},
        geometry: {
          type: "MultiPolygon",
          coordinates: g.triangles.map(([a, b, c]) => [[[g.lon[a], g.lat[a]], [g.lon[b], g.lat[b]], [g.lon[c], g.lat[c]], [g.lon[a], g.lat[a]]]]),
        },
      },
    });
    map.addLayer(
      { id: src, type: "fill", source: src, paint: { "fill-color": "#1f3b5c", "fill-opacity": waterOpacity.get(map) ?? 0.45, "fill-antialias": false } },
      map.getLayer("flow") ? "flow" : undefined,
    );
  };
  whenLoaded(map, add);
}

/** Draw each pool's mapped water (docs/format.md, pools' `outline`) as water,
 * under the particles: a flooded island the basemap predates shows as land
 * there, and the particles that drift over its water would seem to be on it. */
export function addPoolWater(map: Map, id: string, g: NetworkGeometry): void {
  const rings = (g.pools ?? []).filter((p) => p.outline?.length);
  if (!rings.length) return;
  const add = () => {
    const src = `pools-${id}`;
    if (map.getSource(src)) return;
    map.addSource(src, {
      type: "geojson",
      data: {
        type: "FeatureCollection",
        features: rings.map((p) => ({
          type: "Feature",
          properties: { id: p.id },
          // Outlines are rings of a pool's water; even-odd filling of several rings is not
          // needed here, since each source outline is drawn as its own polygon.
          geometry: { type: "MultiPolygon", coordinates: p.outline!.map((r) => [[...r, r[0]]]) },
        })),
      },
    });
    map.addLayer(
      { id: src, type: "fill", source: src, paint: { "fill-color": "#1f3b5c", "fill-opacity": waterOpacity.get(map) ?? 0.45, "fill-antialias": false } },
      map.getLayer("flow") ? "flow" : undefined,
    );
  };
  whenLoaded(map, add);
}

/** Water no reach carries: its dots' grey. */
export const UNMODELLED = "#8a8f96";
/** Where the flood tide's water was (#110): from the least of it to the most. */
export const CATCHMENT: [string, string] = ["#fde68a", "#b91c1c"];

/** Water no reach carries (#117) as subtle hollow rings under the particles (opt-in via Display -> Show),
 *  so unmodelled salt ponds and isolated reservoirs are never mistaken for live moving water particles. */
export function addUnmodelledWater(map: Map, w: UnmodelledWater, visible = false): void {
  if (!w.points.length) return;
  const add = () => {
    if (map.getSource("unmodelled-water")) return;
    map.addSource("unmodelled-water", {
      type: "geojson",
      data: {
        type: "FeatureCollection",
        features: w.points.map(([lon, lat]) => ({ type: "Feature", properties: {}, geometry: { type: "Point", coordinates: [lon, lat] } })),
      },
    });
    map.addLayer(
      {
        id: "unmodelled-water",
        type: "circle",
        source: "unmodelled-water",
        layout: { visibility: visible ? "visible" : "none" },
        paint: {
          "circle-color": "rgba(0,0,0,0)",
          "circle-stroke-color": UNMODELLED,
          "circle-stroke-width": 1,
          "circle-stroke-opacity": 0.55,
          "circle-radius": ["interpolate", ["linear"], ["zoom"], 8, 1.4, 13, 3],
        },
      },
      map.getLayer("flow") ? "flow" : undefined,
    );
  };
  whenLoaded(map, add);
}

export function showUnmodelledWater(map: Map, on: boolean): void {
  whenLoaded(map, () => {
    if (map.getLayer("unmodelled-water")) {
      map.setLayoutProperty("unmodelled-water", "visibility", on ? "visible" : "none");
    }
  });
}

/** Where the flood's water was `lag` hours before it crossed the mouth (#110):
 * a dot at each node it was near, sized and shaded by the share there; null
 * hides it. Drawn under the particles. */
export function showCatchment(map: Map, g: MeshGeometry, c: Catchment | null, lag: number | null): void {
  const add = () => {
    const pairs = c && lag !== null ? (c.share?.[String(lag)] ?? []) : [];
    const top = Math.max(1e-9, ...pairs.map(([, s]) => s));
    const data: GeoJSON.FeatureCollection = {
      type: "FeatureCollection",
      features: pairs.map(([k, s]) => ({ type: "Feature", properties: { s: s / top }, geometry: { type: "Point", coordinates: [g.lon[k], g.lat[k]] } })),
    };
    const src = map.getSource("catchment") as GeoJSONSource | undefined;
    if (src) {
      src.setData(data);
      return;
    }
    map.addSource("catchment", { type: "geojson", data });
    map.addLayer(
      {
        id: "catchment", type: "circle", source: "catchment",
        paint: {
          "circle-color": ["interpolate", ["linear"], ["get", "s"], 0, CATCHMENT[0], 1, CATCHMENT[1]],
          "circle-opacity": 0.7,
          "circle-radius": ["interpolate", ["linear"], ["get", "s"], 0, 2, 1, 7],
        },
      },
      map.getLayer("flow") ? "flow" : undefined,
    );
  };
  whenLoaded(map, add);
}

/** The time scales' colours (#197): pale for a short time, dark for a long one. */
export const TIMESCALES: [string, string] = ["#dbeafe", "#1e3a8a"];

/** Which of a time-scale map's point fields is shown (`TimeScaleMaps`). */
export type TimeScaleField = "residence" | "exposure" | "return";

/** One tide's time-scale map from each reach that has one (#197): a dot at
 * each release point, shaded by `field`. Times from 6 hours (palest) to the
 * run's length (darkest) on a log scale; a residence time longer than the run
 * (null) is darkest, ringed. The return coefficient from 0 to 0.5 and over.
 * Null `tide` hides it. Drawn under the particles. */
export function showTimeScales(map: Map, maps: TimeScaleMaps[], tide: string | null, field: TimeScaleField): void {
  const col = field === "residence" ? 2 : field === "exposure" ? 3 : 4;
  const features: GeoJSON.Feature[] = [];
  for (const m of tide === null ? [] : maps) {
    const t = m.tides.find((x) => x.tide === tide);
    if (!t) continue;
    const top = Math.log(Math.max(t.run_days, 0.5) / 0.25);
    for (const p of t.points) {
      const v = p[col];
      if (v === null && field === "return") continue;
      const s = v === null ? 1 : field === "return" ? Math.min(1, v / 0.5) : Math.min(1, Math.max(0, Math.log(Math.max(v, 0.25) / 0.25) / top));
      features.push({ type: "Feature", properties: { s, more: v === null ? 1 : 0 }, geometry: { type: "Point", coordinates: [p[0] as number, p[1] as number] } });
    }
  }
  const add = () => {
    const data: GeoJSON.FeatureCollection = { type: "FeatureCollection", features };
    const src = map.getSource("timescales") as GeoJSONSource | undefined;
    if (src) {
      src.setData(data);
      return;
    }
    map.addSource("timescales", { type: "geojson", data });
    map.addLayer(
      {
        id: "timescales", type: "circle", source: "timescales",
        paint: {
          "circle-color": ["interpolate", ["linear"], ["get", "s"], 0, TIMESCALES[0], 1, TIMESCALES[1]],
          "circle-opacity": 0.8,
          "circle-radius": ["interpolate", ["linear"], ["zoom"], 8, 2.5, 13, 6],
          "circle-stroke-color": "#ffffff",
          "circle-stroke-width": ["case", ["==", ["get", "more"], 1], 1.2, 0],
        },
      },
      map.getLayer("flow") ? "flow" : undefined,
    );
  };
  whenLoaded(map, add);
}

/** A boundary connection is not an upstream modelled reach. Keyboard-accessible
 * markers say that explicitly without suggesting the real river is dry. */
export function addUnmodelledConnections(map: Map, water: DisplayWater): void {
  for (const c of water.file.unmodelled_connections ?? []) {
    if (![c.lon, c.lat].every(Number.isFinite)) continue;
    const button = document.createElement("button");
    button.type = "button";
    button.className = "unmodelled-connection";
    button.textContent = c.name;
    button.title = c.detail;
    button.setAttribute("aria-label", `${c.name}: ${c.detail}`);
    const content = document.createElement("p");
    content.textContent = `${c.name}: ${c.detail}`;
    const popup = new Popup({ offset: 12 }).setLngLat([c.lon, c.lat]).setDOMContent(content);
    // A native button supplies Enter/Space clicks. Handle the popup here so
    // opening coverage information cannot also place a pollutant on the map.
    button.addEventListener("click", (event) => {
      event.stopPropagation();
      if (popup.isOpen()) popup.remove(); else popup.addTo(map);
    });
    new Marker({ element: button }).setLngLat([c.lon, c.lat]).addTo(map);
  }
}

/** Draw a frame from the compute engine. Drawing only: placing positions on the lines. */
export function drawFrame(
  map: Map, reach: Reach, f: Frame, nets: NetworkPlace[] = [], meshes: MeshPlace[] = [],
  lines: ReadonlyMap<string, Reach> = new globalThis.Map(),
  displayWater?: DisplayWater,
  supportUnavailable = false,
  sink?: ParticleSink,
): { omitted: number; unmatchedParcels: number } {
  const support = { omitted: 0, unmatchedParcels: 0 };
  const flow = sink ? undefined : (map.getSource("flow") as GeoJSONSource | undefined);
  const pollutant = sink ? undefined : (map.getSource("pollutant") as GeoJSONSource | undefined);
  if (!sink && (!flow || !pollutant)) return support;
  const c = Math.round(f.certainty * 50) / 50;
  const rings = f.layer !== "contaminant";
  if (sink) sink.beginFrame(c, rings);
  const supported = (id: string, p: [number, number]) => !displayWater?.reaches.has(id) || displayWater.contains(p);
  const networkPoint = (net: NetworkPlace, e: number, fraction: number, lateral: number, seed: number, ambient = false): [number, number] | null => {
    if (!displayWater?.reaches.has(net.id) || e >= net.channels) {
      const p = net.place(e, fraction, lateral, net.halfWidth(e), seed);
      return supported(net.id, p) ? p : null;
    }
    // Only spread ambient markers over a wider bay when the mapped banks
    // can constrain them. Keep tracer positions and volume tiers unchanged.
    const span = ambient ? net.geometry.elements[e]?.ambient_width_m : undefined;
    const hw = span && span > 0 ? span / 2 : net.halfWidth(e);
    const centre = net.place(e, fraction);
    const left = net.place(e, fraction, -1, hw), right = net.place(e, fraction, 1, hw);
    const p = displayWater.channel(centre, left, right, lateral);
    if (p || !ambient) return p;
    // As on routed rivers, only a unique mapped line along this section
    // can support an ambient marker. A parcel keeps its model position.
    return displayWater.onStream(centre) ? centre : displayWater.streamCrossing(centre, left, right);
  };
  const pts: GeoJSON.Feature[] = [];
  // Each flow particle's colour from the layer (layers.ts), faded with certainty.
  const coloured = f.layer !== "plain" && f.layer !== "contaminant";
  // Plain water and water level show red where the water is over its flood stage (#48).
  const red = f.layer === "plain" || f.layer === "level";
  // Each reach's particles fade by that reach's own certainty (#60).
  const paint = (value?: Float32Array, certainty: number = f.certainty, over?: Uint8Array) => (i: number): string | undefined => {
    if (red && over && over[i] >= FLOOD_OVER) return fade(FLOOD_WATER, certainty);
    if (!coloured) return undefined;
    return colour(f.layer, value ? value[i] : NaN, certainty);
  };
  const emitFlow = (coords: [number, number], s: number, col: string | undefined, shape: ParticleShape = 0) => {
    if (sink) sink.pushFlow(coords[0], coords[1], s, col, shape);
    else pts.push({ type: "Feature", properties: { s, col }, geometry: { type: "Point", coordinates: coords } });
  };
  const emitParcel = (coords: [number, number], logC: number) => {
    if (!Number.isFinite(logC) || logC < MIN_VISIBLE_LOG_MGL) return;
    if (sink) sink.pushParcel(coords[0], coords[1], logC);
    else ps.push({ type: "Feature", properties: { c: logC }, geometry: { type: "Point", coordinates: coords } });
  };
  // The main river and every other river reach, the same way.
  const rivers: [Reach, Pick<Frame, "particleX" | "particleLateral" | "particleSpeed" | "parcelX" | "parcelConcentration" | "particleValue" | "particleFlood" | "certainty">][] = [
    [reach, f],
    ...f.lines.flatMap((lf) => (lines.has(lf.id) ? [[lines.get(lf.id)!, lf] as [Reach, typeof lf]] : [])),
  ];
  for (const [r, rf] of rivers) {
    if (!rf.particleX.length) continue;
    const col = paint(rf.particleValue, rf.certainty, rf.particleFlood);
    const banks = displayWater?.reaches.has(r.geometry.reach ?? "") ? displayWater : undefined;
    for (let i = 0; i < rf.particleX.length; i++) {
      const x = rf.particleX[i], hw = r.halfWidth(x), lateral = rf.particleLateral[i];
      if (supportUnavailable) { support.omitted++; continue; }
      let position: [number, number] | null;
      if (banks) {
        const centre = r.place(x);
        const left = r.place(x, -1, hw), right = r.place(x, 1, hw);
        position = banks.channel(centre, left, right, lateral);
        // Some narrow tributaries have only a mapped line. That establishes
        // location, never a width or a path across to a nearby branch.
        if (!position) position = banks.onStream(centre) ? centre : banks.streamCrossing(centre, left, right);
      } else {
        position = r.place(x, lateral, hw);
      }
      if (!position) { support.omitted++; continue; }
      emitFlow(position, rf.particleSpeed[i], col(i), volumeShapeFor("line", hw * 2));
    }
  }
  for (const nf of f.networks) {
    const net = nets.find((x) => x.id === nf.id);
    if (!net) continue;
    // Floodplain footprints are conditional. Plot once at each active cell
    // centre, including over normally dry land. Never spread these marks as
    // permanent pool particles or use them to relocate a contaminant.
    if (nf.wetGround?.length) {
      const groundCol = paint(nf.groundValue, nf.certainty);
      for (let j = 0; j < nf.wetGround.length; j++) {
        const p = net.geometry.pools?.[nf.wetGround[j]];
        if (p && isGroundCell(p) && Number.isFinite(p.lon) && Number.isFinite(p.lat)) {
          emitFlow([p.lon!, p.lat!], 0, groundCol(j), volumeShapeFor("pool", 0));
        }
      }
    }
    const netCol = paint(nf.particleValue, nf.certainty, nf.particleFlood);
    for (let i = 0; i < nf.particleElement.length; i++) {
      const e = nf.particleElement[i];
      if (net.hidden.has(e)) continue; // another reach shows that water
      if (e >= net.channels && isGroundCell(net.geometry.pools?.[e - net.channels])) continue;
      const lateral = ((i * 2654435761) % 1000) / 500 - 1;
      const inPool = Number.isFinite(nf.particlePool[2 * i]);
      // Pool coordinates are physical positions: only omit unsupported ambient
      // symbols. A channel's lateral rank is drawing-only, so fit it to its banks.
      const coordinates: [number, number] | null = inPool
        ? [nf.particlePool[2 * i], nf.particlePool[2 * i + 1]]
        : networkPoint(net, e, nf.particleFraction[i], lateral, i, true);
      if (supportUnavailable || !coordinates || (inPool && !supported(net.id, coordinates))) { support.omitted++; continue; }
      const shape = inPool ? volumeShapeFor("pool", 0) : volumeShapeFor("channel", net.halfWidth(e) * 2);
      emitFlow(coordinates, Math.abs(nf.velocity[e] ?? 0), netCol(i), shape);
    }
  }
  for (const mf of f.meshes) {
    const mesh = meshes.find((x) => x.id === mf.id);
    if (!mesh) continue;
    const meshCol = paint(mf.particleValue, mf.certainty);
    // At most one particle per PX_PER_MESH_PARTICLE of the screen the mesh's water covers:
    // zoomed out, the coast's thousands otherwise merge into one pale block (#176). The
    // same particles are kept each frame (every k-th), so they still flow.
    const { m2, lat } = mesh.area();
    const mpp = (40075016.686 * Math.cos((lat * Math.PI) / 180)) / (512 * 2 ** map.getZoom());
    const room = m2 / (mpp * mpp) / PX_PER_MESH_PARTICLE;
    const keepEvery = Math.max(1, Math.ceil(mf.particleTriangle.length / Math.max(1, room)));
    for (let i = 0; i < mf.particleTriangle.length; i += keepEvery) {
      const tri = mf.particleTriangle[i], w1 = mf.particleWeights[2 * i], w2 = mf.particleWeights[2 * i + 1];
      const coordinates = mesh.place(tri, w1, w2);
      if (supportUnavailable || !supported(mesh.id, coordinates)) { support.omitted++; continue; }
      const meshDepth = typeof mesh.depthAt === "function" ? mesh.depthAt(tri, w1, w2) : 12;
      emitFlow(coordinates, mf.particleSpeed[i], meshCol(i), volumeShapeFor("mesh", meshDepth));
    }
  }
  const ps: GeoJSON.Feature[] = [];
  for (const [r, rf] of rivers) {
    const n = rf.parcelX.length;
    const every = Math.max(1, Math.ceil(n / MAX_DRAWN_PARCELS));
    for (let i = 0; i < n; i += every) {
      const lateral = ((i * 2654435761) % 1000) / 500 - 1; // a steady spread across the channel
      const position = r.place(rf.parcelX[i], lateral, r.halfWidth(rf.parcelX[i]));
      if (!supported(r.geometry.reach ?? "", position)) support.unmatchedParcels++;
      emitParcel(position, Math.log10(Math.max(1e-9, rf.parcelConcentration[i] * 1000)));
    }
  }
  for (const nf of f.networks) {
    const net = nets.find((x) => x.id === nf.id);
    if (!net) continue;
    const m = nf.parcelElement.length;
    const each = Math.max(1, Math.ceil(m / MAX_DRAWN_PARCELS));
    for (let i = 0; i < m; i += each) {
      const lateral = ((i * 2654435761) % 1000) / 500 - 1;
      const e = nf.parcelElement[i], fraction = nf.parcelFraction[i];
      const bankPoint = networkPoint(net, e, fraction, lateral, i);
      if (!bankPoint) support.unmatchedParcels++;
      const coordinates = bankPoint ?? net.place(e, fraction, lateral, net.halfWidth(e), i);
      emitParcel(coordinates, Math.log10(Math.max(1e-9, nf.parcelConcentration[i] * 1000)));
    }
  }
  for (const mf of f.meshes) {
    const mesh = meshes.find((x) => x.id === mf.id);
    if (!mesh) continue;
    const m = mf.parcelTriangle.length;
    const each = Math.max(1, Math.ceil(m / MAX_DRAWN_PARCELS));
    for (let i = 0; i < m; i += each) {
      const coordinates = mesh.place(mf.parcelTriangle[i], mf.parcelWeights[2 * i], mf.parcelWeights[2 * i + 1]);
      if (!supported(mesh.id, coordinates)) support.unmatchedParcels++;
      emitParcel(coordinates, Math.log10(Math.max(1e-9, mf.parcelConcentration[i] * 1000)));
    }
  }
  if (sink) {
    sink.endFrame();
    return support;
  }
  flow!.setData({ type: "FeatureCollection", features: pts });
  pollutant!.setData({ type: "FeatureCollection", features: ps });
  if (c !== drawnCertainty || rings !== drawnRings) {
    drawnCertainty = c;
    drawnRings = rings;
    // Coloured by something else, the plume is drawn as rings in one strong
    // colour, so it is not lost over the field (spec 8.4).
    map.setPaintProperty("pollutant", "circle-color", rings ? "rgba(0,0,0,0)" : pollutantColour(c));
    map.setPaintProperty("pollutant", "circle-stroke-color", fade(RING, c));
    map.setPaintProperty("pollutant", "circle-stroke-width", rings ? 1.4 : 0);
  }
  return support;
}
