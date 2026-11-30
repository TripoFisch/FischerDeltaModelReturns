// The water against its flood stages (issue #48): drawing only. The model
// runner sets each stretch's water against its gauge's published stages and
// finds the land lower than the water beside a stretch over flood stage
// (flood.json); the compute engine says which category each stretch is in,
// and which land cells are lower than the water, at the moment shown. This
// draws the shore of each stretch in its category's colour, the gauges, and
// that land, labelled as what it is: land lower than the water, not a flood
// forecast.

import { Popup, type GeoJSONSource, type Map } from "maplibre-gl";
import type { FloodFile, FloodGauge, FloodLand } from "../compute-interface/format";
import { FLOOD_SHORE } from "./layers";
import { restyling, whenLoaded } from "./map";
import { paletteColour } from "./palette";

/** A stretch element's bank on one side (-1 left, 1 right), as (lon, lat) points; null where it is not drawn. */
export type BankLine = (element: number, side: -1 | 1) => [number, number][] | null;

const UNKNOWN = "#8a96a6";
export const LAND = "#3d8fd1";
const LAYERS = ["flood-land", "flood-banks", "flood-gauges"];
const empty: GeoJSON.FeatureCollection = { type: "FeatureCollection", features: [] };

/** The shore's colour expression from each feature's category (its feature state). */
const shoreColour = ["match", ["coalesce", ["feature-state", "c"], 0], -1, UNKNOWN, ...FLOOD_SHORE.flatMap((c, k) => [k, c]), UNKNOWN] as unknown as string;

export class FloodLayer {
  private banks: GeoJSON.Feature[] = [];
  private reaches = new Set<string>();
  private ready = false;
  private visible = false;
  private drawn: Int8Array | null = null;
  private landOn = new Set<number>();
  private landLoaded = false;
  /** Each gauge's own stretch element (flood.json `stretches` order), where it has one. */
  private gaugeAt: number[];

  constructor(private map: Map, readonly file: FloodFile, describe: (g: FloodGauge, category: number) => string) {
    this.gaugeAt = file.gauges.map((g) => file.stretches.findIndex((s) => s.gauge === g.id && s.distance_m === 0));
    // A new basemap style (map.ts setFlavor) keeps the sources but not their feature state: draw it all again.
    map.on("style.load", () => {
      this.drawn = null;
      this.landOn = new Set();
    });
    whenLoaded(map, () => {
      map.addSource("flood-land", { type: "geojson", data: empty });
      map.addLayer({
        id: "flood-land", type: "fill", source: "flood-land", layout: { visibility: "none" },
        paint: { "fill-color": LAND, "fill-opacity": ["case", ["boolean", ["feature-state", "on"], false], 0.5, 0], "fill-antialias": false },
      }, map.getLayer("flow") ? "flow" : undefined);
      map.addSource("flood-banks", { type: "geojson", data: empty });
      map.addLayer({
        id: "flood-banks", type: "line", source: "flood-banks", layout: { visibility: "none", "line-cap": "round" },
        paint: { "line-color": shoreColour, "line-width": ["interpolate", ["linear"], ["zoom"], 7, 1.5, 12, 4] },
      });
      map.addSource("flood-gauges", {
        type: "geojson",
        data: { type: "FeatureCollection", features: file.gauges.map((g, i) => ({ type: "Feature", id: i, properties: {}, geometry: { type: "Point", coordinates: [g.lon, g.lat] } })) },
      });
      map.addLayer({
        id: "flood-gauges", type: "circle", source: "flood-gauges", layout: { visibility: "none" },
        paint: { "circle-radius": 5, "circle-color": shoreColour, "circle-stroke-color": paletteColour("--ground"), "circle-stroke-width": 1.5 },
      });
      const popup = new Popup({ closeButton: true, maxWidth: "24rem" });
      map.on("click", "flood-gauges", (e) => {
        const f = e.features?.[0];
        if (!f) return;
        const g = file.gauges[Number(f.id)];
        popup.setLngLat([g.lon, g.lat]).setHTML(describe(g, this.gaugeCategory(Number(f.id), this.drawn))).addTo(map);
      });
      map.on("mouseenter", "flood-gauges", () => (map.getCanvas().style.cursor = "pointer"));
      map.on("mouseleave", "flood-gauges", () => (map.getCanvas().style.cursor = ""));
      this.ready = true;
      this.flush();
      this.show(this.visible);
    });
  }

  /** A gauge's category now: its own stretch element's, else its own measured level's. */
  private gaugeCategory(i: number, cats: Int8Array | null): number {
    const k = this.gaugeAt[i];
    if (k >= 0 && cats) return cats[k];
    return this.file.gauges[i].measured?.category ?? -1;
  }

  /** Add the banks of a reach's stretches, once its geometry is known. */
  addReach(reach: string, bank: BankLine): void {
    if (this.reaches.has(reach)) return;
    this.reaches.add(reach);
    this.file.stretches.forEach((s, i) => {
      if (s.reach !== reach) return;
      for (const side of [-1, 1] as const) {
        const line = bank(s.element, side);
        if (line && line.length > 1) this.banks.push({ type: "Feature", id: i * 2 + (side > 0 ? 1 : 0), properties: {}, geometry: { type: "LineString", coordinates: line } });
      }
    });
    this.flush();
  }

  private flush(): void {
    if (!this.ready) return;
    (this.map.getSource("flood-banks") as GeoJSONSource | undefined)?.setData({ type: "FeatureCollection", features: this.banks });
    this.drawn = null; // set every state again on the next frame
  }

  /** The land overlay's boxes for the cells this cycle ever shows (flood.json `land.cells`). */
  setLand(land: FloodLand): void {
    const cells = this.file.land?.cells ?? [];
    const features: GeoJSON.Feature[] = cells.map((c, j) => {
      const [, , , , w, s, e, n] = land.cells[c.cell];
      return { type: "Feature", id: j, properties: {}, geometry: { type: "Polygon", coordinates: [[[w, s], [e, s], [e, n], [w, n], [w, s]]] } };
    });
    whenLoaded(this.map, () => {
      (this.map.getSource("flood-land") as GeoJSONSource | undefined)?.setData({ type: "FeatureCollection", features });
      this.landLoaded = true;
      this.landOn.clear();
    });
  }

  /** Whether the land overlay has cells to show this cycle, and needs its file. */
  get hasLand(): boolean {
    return !!this.file.land?.cells.length;
  }

  /** Each stretch's category and the land lower than the water, at the moment shown. */
  draw(cats: Int8Array, land: Uint32Array): void {
    if (!this.ready || restyling(this.map)) return;
    const was = this.drawn;
    this.file.stretches.forEach((_, i) => {
      if (was && was[i] === cats[i]) return;
      for (const id of [i * 2, i * 2 + 1]) this.map.setFeatureState({ source: "flood-banks", id }, { c: cats[i] });
    });
    this.file.gauges.forEach((_, i) => this.map.setFeatureState({ source: "flood-gauges", id: i }, { c: this.gaugeCategory(i, cats) }));
    this.drawn = Int8Array.from(cats);
    if (!this.landLoaded) return;
    const now = new Set(land);
    for (const j of this.landOn) if (!now.has(j)) this.map.setFeatureState({ source: "flood-land", id: j }, { on: false });
    for (const j of now) if (!this.landOn.has(j)) this.map.setFeatureState({ source: "flood-land", id: j }, { on: true });
    this.landOn = now;
  }

  show(on: boolean): void {
    this.visible = on;
    if (!this.ready) return;
    for (const id of LAYERS) if (this.map.getLayer(id)) this.map.setLayoutProperty(id, "visibility", on ? "visible" : "none");
  }
}
