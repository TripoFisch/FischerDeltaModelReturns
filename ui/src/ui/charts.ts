// Chart overlays (#108): drawing only. The charted features of the region's
// approaches, read from NOAA's electronic navigational charts off-cycle by
// tools/enc.py (regions/<id>/charts.json, copied beside each cycle's index):
// the traffic separation scheme and precautionary area, anchorages, the main
// channel, wrecks and obstructions, and a marine sanctuary's boundary. Each
// feature names its chart cell; each cell its edition. Not for navigation.

import { Popup, type ExpressionSpecification, type Map } from "maplibre-gl";
import { whenLoaded } from "./map";
import type { Flavor } from "./map";
import { UNDER, underLabels } from "./seabed";

export interface ChartCell {
  name: string;
  title: string;
  scale: number;
  status: string;
  edition: number;
  update: number;
  edition_date: string;
  issued: string;
}

export interface Charts {
  sounding_datum: string;
  cells: ChartCell[];
  layers: Record<string, GeoJSON.FeatureCollection>;
  credits: { text: string; ref: string }[];
  notes: string;
}

export type ChartPart = "lanes" | "wrecks" | "sanctuary";
/** Which of charts.json's layers each toggle shows. */
const PARTS: Record<ChartPart, string[]> = { lanes: ["lanes", "anchorages", "channel"], wrecks: ["wrecks"], sanctuary: ["sanctuary"] };

// Charts draw traffic schemes and limits in magenta; so do we, a shade for each style.
export const CHART_INK: Record<Flavor, { magenta: string; danger: string; quiet: string; teal: string; halo: string; text: string }> = {
  dark: { magenta: "#e07bd0", danger: "#ff6a4d", quiet: "#c7cfd6", teal: "#84bec4", halo: "#10171a", text: "#f2f6f8" },
  light: { magenta: "#a0288f", danger: "#c2320f", quiet: "#4a5660", teal: "#2b7a82", halo: "#f2f6f8", text: "#10171a" },
};
const FONT = ["Noto Sans Regular"];
const cls = (...c: string[]) => ["in", ["get", "class"], ["literal", c]] as unknown as ExpressionSpecification;
const polygon = ["==", ["geometry-type"], "Polygon"] as unknown as ExpressionSpecification;
const point = ["==", ["geometry-type"], "Point"] as unknown as ExpressionSpecification;
const line = ["==", ["geometry-type"], "LineString"] as unknown as ExpressionSpecification;
const all = (...f: ExpressionSpecification[]) => ["all", ...f] as unknown as ExpressionSpecification;

/** Every layer this adds, by toggle, and their paint for each style. */
function layerSpecs(f: Flavor) {
  const k = CHART_INK[f];
  return {
    lanes: [
      // Areas, under the basemap's roads and names.
      { id: "chart-under-lane-zones", source: "chart-lanes", type: "fill", under: true, filter: all(polygon, cls("TSEZNE")), paint: { "fill-color": k.magenta, "fill-opacity": 0.28 } },
      { id: "chart-under-lanes", source: "chart-lanes", type: "fill", under: true, filter: all(polygon, cls("TSSLPT")), paint: { "fill-color": k.magenta, "fill-opacity": 0.08 } },
      { id: "chart-under-channel", source: "chart-channel", type: "fill", under: true, filter: all(polygon, cls("FAIRWY", "DRGARE")), paint: { "fill-color": k.quiet, "fill-opacity": 0.12 } },
      { id: "chart-lane-edges", source: "chart-lanes", type: "line", filter: all(cls("TSSLPT", "TSSBND", "TSELNE")), paint: { "line-color": k.magenta, "line-width": 1, "line-opacity": 0.8 } },
      { id: "chart-precautionary", source: "chart-lanes", type: "line", filter: cls("PRCARE"), paint: { "line-color": k.magenta, "line-width": 1.4, "line-dasharray": [3, 2] } },
      { id: "chart-channel-edges", source: "chart-channel", type: "line", filter: cls("FAIRWY", "DRGARE", "RECTRC", "NAVLNE", "DWRTPT"), paint: { "line-color": k.quiet, "line-width": 0.9, "line-dasharray": [4, 2] } },
      { id: "chart-anchorage-areas", source: "chart-anchorages", type: "line", filter: polygon, paint: { "line-color": k.magenta, "line-width": 1, "line-dasharray": [1, 2] } },
      { id: "chart-anchorage-points", source: "chart-anchorages", type: "circle", filter: point, paint: { "circle-radius": 4, "circle-color": k.halo, "circle-stroke-color": k.magenta, "circle-stroke-width": 1.6 } },
      // Each lane's direction of traffic, as the chart's arrows, and the names charted.
      {
        id: "chart-lane-labels", source: "chart-lanes", type: "symbol", filter: all(polygon, cls("TSSLPT", "PRCARE")), minzoom: 9,
        layout: { "text-field": ["coalesce", ["get", "OBJNAM"], ["get", "INFORM"], ""], "text-font": FONT, "text-size": 10, "text-max-width": 12, "text-optional": true },
        paint: { "text-color": k.magenta, "text-halo-color": k.halo, "text-halo-width": 1.4 },
      },
      {
        id: "chart-anchorage-labels", source: "chart-anchorages", type: "symbol", minzoom: 11,
        layout: { "text-field": ["coalesce", ["get", "OBJNAM"], ""], "text-font": FONT, "text-size": 10, "text-max-width": 10, "text-optional": true, "text-offset": [0, 1], "text-anchor": "top" },
        paint: { "text-color": k.magenta, "text-halo-color": k.halo, "text-halo-width": 1.4 },
      },
    ],
    wrecks: [
      {
        id: "chart-obstructions", source: "chart-wrecks", type: "line", filter: all(cls("OBSTRN"), ["!", point] as unknown as ExpressionSpecification),
        paint: { "line-color": k.quiet, "line-width": 0.8, "line-dasharray": [1, 1.5] },
      },
      {
        id: "chart-wrecks", source: "chart-wrecks", type: "circle", filter: point,
        paint: {
          "circle-radius": ["interpolate", ["linear"], ["zoom"], 8, 2.5, 13, 5],
          // Dangerous wrecks, and anything awash or showing, in the warning colour.
          "circle-color": ["case", ["any", ["==", ["get", "CATWRK"], 2], ["in", ["get", "WATLEV"], ["literal", [1, 2, 4, 5]]]], k.danger, ["==", ["get", "class"], "WRECKS"], k.quiet, k.halo],
          "circle-stroke-color": ["case", ["==", ["get", "class"], "WRECKS"], k.halo, k.quiet],
          "circle-stroke-width": 1.2,
        },
      },
    ],
    sanctuary: [
      { id: "chart-sanctuary", source: "chart-sanctuary", type: "line", paint: { "line-color": k.teal, "line-width": 1.6, "line-dasharray": [5, 2, 1, 2] } },
    ],
  } as Record<ChartPart, ({ id: string; source: string; type: string; under?: boolean; filter?: unknown; paint: Record<string, unknown>; layout?: Record<string, unknown>; minzoom?: number })[]>;
}

/** Add the chart layers (hidden). `describe` writes a clicked feature's popup. */
export function addCharts(map: Map, charts: Charts, flavor: Flavor, describe: (p: Record<string, unknown>, cell: ChartCell | undefined) => string, added: () => void = () => {}): void {
  whenLoaded(map, () => {
    if (map.getSource("chart-lanes")) return;
    for (const [id, fc] of Object.entries(charts.layers)) map.addSource(`chart-${id}`, { type: "geojson", data: fc });
    const before = underLabels(map);
    for (const specs of Object.values(layerSpecs(flavor))) {
      for (const s of specs) {
        if (!map.getSource(s.source)) continue;
        const { under, ...spec } = s;
        map.addLayer({ ...spec, metadata: under ? UNDER : undefined, layout: { ...(spec.layout ?? {}), visibility: "none" } } as never, under ? before : undefined);
      }
    }
    const popup = new Popup({ closeButton: true, maxWidth: "22rem" });
    const clickable = ["chart-wrecks", "chart-obstructions", "chart-anchorage-points", "chart-anchorage-areas", "chart-under-lanes", "chart-under-lane-zones", "chart-precautionary", "chart-under-channel", "chart-sanctuary"];
    map.on("click", (e) => {
      const ids = clickable.filter((id) => map.getLayer(id) && map.getLayoutProperty(id, "visibility") === "visible");
      if (!ids.length) return;
      const pad = 4;
      const f = map.queryRenderedFeatures([[e.point.x - pad, e.point.y - pad], [e.point.x + pad, e.point.y + pad]], { layers: ids })[0];
      if (!f) return;
      const p = f.properties as Record<string, unknown>;
      popup.setLngLat(e.lngLat).setHTML(describe(p, charts.cells.find((c) => c.name === p.cell))).addTo(map);
    });
    for (const id of ["chart-wrecks", "chart-anchorage-points"]) {
      map.on("mouseenter", id, () => (map.getCanvas().style.cursor = "pointer"));
      map.on("mouseleave", id, () => (map.getCanvas().style.cursor = ""));
    }
    added();
  });
}

/** Show or hide one toggle's layers. */
export function showCharts(map: Map, part: ChartPart, on: boolean, flavor: Flavor): void {
  for (const s of layerSpecs(flavor)[part]) if (map.getLayer(s.id)) map.setLayoutProperty(s.id, "visibility", on ? "visible" : "none");
}

/** Which toggles this region's charts can fill. */
export function chartParts(charts: Charts): ChartPart[] {
  return (Object.keys(PARTS) as ChartPart[]).filter((p) => PARTS[p].some((l) => charts.layers[l]?.features.length));
}

/** The chart colours for a map style. */
export function restyleCharts(map: Map, flavor: Flavor): void {
  for (const specs of Object.values(layerSpecs(flavor))) {
    for (const s of specs) {
      if (!map.getLayer(s.id)) continue;
      for (const [k, v] of Object.entries(s.paint)) map.setPaintProperty(s.id, k as never, v as never);
    }
  }
}
