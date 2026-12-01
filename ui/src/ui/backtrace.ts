// Where did this come from? (#196): drawing a backward trace on the map, and
// naming its sources. The compute engine answers with parcels in its own terms
// (a triangle and weights, a channel and a fraction) and sources by reach and
// junction; this places them in longitude and latitude. Drawing only.

import type { GeoJSONSource, Map } from "maplibre-gl";
import type { BackLag, BackSource } from "../compute-interface/messages";
import { whenLoaded } from "./map";
import type { MeshPlace } from "./mesh";
import type { NetworkPlace } from "./network";

/** The trace's colours: where the water was (a cool violet, apart from the plume's warm scale and the
 * flood's catchment), and the place traced from and its sources. */
export const BACK_WATER = "#8b5cf6";
export const BACK_SOURCE = "#f59e0b";
export const BACK_FROM = "#f8fafc";

/** Where a source is on the map, if it has a place: a network's junction or pool. */
export function sourcePlace(s: BackSource, nets: NetworkPlace[]): [number, number] | null {
  const n = nets.find((x) => x.id === s.reach);
  if (!n || s.kind !== "inflow") return null;
  if (s.node !== undefined) {
    const j = n.geometry.nodes.find((x) => x.id === s.node);
    return j ? [j.lon, j.lat] : null;
  }
  const q = (n.geometry.pools ?? []).findIndex((p) => p.id === s.pool);
  return q >= 0 ? n.place(n.channels + q, 0.5) : null;
}

/** A network junction's own name where the geometry gives one. */
export function junctionName(s: BackSource, nets: NetworkPlace[]): string | null {
  if (s.node === undefined) return null;
  return nets.find((x) => x.id === s.reach)?.geometry.nodes.find((x) => x.id === s.node)?.name ?? null;
}

/** Whether a junction is a flow boundary (a river or boundary flow comes in there). */
export function isBoundary(s: BackSource, nets: NetworkPlace[]): boolean {
  if (s.node === undefined) return false;
  return nets.find((x) => x.id === s.reach)?.geometry.nodes.find((x) => x.id === s.node)?.kind === "flow_boundary";
}

/** Draw the water traced back `lag` (null hides it all): a dot where each parcel was, the place traced
 * from, and each source with a place, sized by its share, labelled with `label`. Under the particles. */
export function showBacktrace(
  map: Map,
  lag: BackLag | null,
  from: [number, number] | null,
  nets: NetworkPlace[],
  meshes: MeshPlace[],
  label: (s: BackSource) => string,
): void {
  const add = () => {
    const water: GeoJSON.Feature[] = [];
    if (lag) {
      for (const m of lag.meshes) {
        const place = meshes.find((x) => x.id === m.id);
        if (!place) continue;
        for (let i = 0; i < m.triangle.length; i++) {
          water.push({ type: "Feature", properties: {}, geometry: { type: "Point", coordinates: place.place(m.triangle[i], m.weights[2 * i], m.weights[2 * i + 1]) } });
        }
      }
      for (const n of lag.networks) {
        const place = nets.find((x) => x.id === n.id);
        if (!place) continue;
        for (let i = 0; i < n.element.length; i++) {
          water.push({ type: "Feature", properties: {}, geometry: { type: "Point", coordinates: place.place(n.element[i], n.fraction[i], 0, 0, i) } });
        }
      }
    }
    const marks: GeoJSON.Feature[] = [];
    if (lag) {
      for (const s of lag.sources) {
        const at = sourcePlace(s, nets);
        if (at && s.share >= 0.005) {
          marks.push({ type: "Feature", properties: { s: s.share, label: label(s) }, geometry: { type: "Point", coordinates: at } });
        }
      }
    }
    if (lag && from) marks.push({ type: "Feature", properties: { s: -1, label: "" }, geometry: { type: "Point", coordinates: from } });
    const set = (id: string, features: GeoJSON.Feature[]) => {
      const data: GeoJSON.FeatureCollection = { type: "FeatureCollection", features };
      const src = map.getSource(id) as GeoJSONSource | undefined;
      if (src) src.setData(data);
      else map.addSource(id, { type: "geojson", data });
    };
    const fresh = !map.getSource("backtrace-water");
    set("backtrace-water", water);
    set("backtrace-marks", marks);
    if (!fresh) return;
    const under = map.getLayer("flow") ? "flow" : undefined;
    map.addLayer(
      { id: "backtrace-water", type: "circle", source: "backtrace-water", paint: { "circle-color": BACK_WATER, "circle-opacity": 0.55, "circle-radius": 2.5 } },
      under,
    );
    map.addLayer({
      id: "backtrace-marks", type: "circle", source: "backtrace-marks",
      paint: {
        "circle-color": ["case", ["<", ["get", "s"], 0], BACK_FROM, BACK_SOURCE],
        "circle-stroke-color": "#111827",
        "circle-stroke-width": 1.5,
        "circle-radius": ["case", ["<", ["get", "s"], 0], 6, ["interpolate", ["linear"], ["sqrt", ["get", "s"]], 0, 4, 1, 14]],
      },
    });
    map.addLayer({
      id: "backtrace-labels", type: "symbol", source: "backtrace-marks",
      layout: { "text-field": ["get", "label"], "text-size": 12, "text-offset": [0, 1.4], "text-anchor": "top", "text-font": ["Noto Sans Regular"] },
      paint: { "text-color": "#f8fafc", "text-halo-color": "#111827", "text-halo-width": 1.5 },
    });
  };
  whenLoaded(map, add);
}
