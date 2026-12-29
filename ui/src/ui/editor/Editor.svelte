<script lang="ts">
  import { mapFolder } from "../versions";
  // The model editor (#131): the model alone, as its lines, nodes and meshes,
  // with no basemap and no water moving. Every part that computes is a block
  // (docs/contract.md); pick one to change the law it uses for a process,
  // from those the maths register allows, or any value its descriptor
  // carries, each shown with its source. Edits are kept as a what-if
  // specification (docs/format.md, "Model edits"): anyone can download it, or
  // turn it into a patch to the region's data for a pull request; only the
  // owner, with a key kept in this browser, can send it to the runner, which
  // runs it beside the live forecast (#130, fdmr_runner.whatif). Events (a
  // dam's release set, an island's levee breached) are added here too: they
  // change no block, and run only as a what-if. Below the block (#178): a
  // channel's or a river stretch's own values, and a part carved out as a
  // block of its own, drawn with its cuts as interfaces, sent as what-ifs.
  import { onMount, untrack } from "svelte";
  import { Map as MapLibre, setWorkerUrl, type ExpressionSpecification, type GeoJSONSource } from "maplibre-gl";
  import mapWorkerUrl from "maplibre-gl/dist/maplibre-gl-worker.mjs?url";
  import "maplibre-gl/dist/maplibre-gl.css";
  import type { LineGeometry, MeshGeometry, NetworkGeometry } from "../../compute-interface/format";
  import { data, json, own, page, region, regionLink, settleRegion, sourceLink, t, type ModelVersion } from "../site";
  import { choices, editKey, features, islands as readIslands, isScenario, releaseReaches, whatIf, type Block, type Blocks, type Edit, type Feature, type Island, type ValueRow } from "./model";
  import { proposal } from "./patch";
  import { graph as toGraph, relax, type Graph } from "./schematic";
  import Schematic from "./Schematic.svelte";
  import QuickLook from "./QuickLook.svelte";
  import type { Quick } from "./quick";
  import Version from "../Version.svelte";
  import { handoffPlaces, interfaces, parseKey, partBounds, partKey, partShape, search, searchIndex, tomlNumber, type Found, type Handoff, type Iface, type PartRef, type Reach } from "./parts";
  import { describe, ifaceLabel, placeShort, type Every } from "./describe";
  import { carvedKeys, cutIfaces, cutNodes, cutPlaces, grow, okId, okValue, partsOf, partsText, PART_VALUES, type CarveEdit, type Parts, type PartValue } from "./carve";

  setWorkerUrl(mapWorkerUrl);

  let mapEl: HTMLDivElement;
  let map: MapLibre | null = null;
  let blocks = $state<Blocks | null>(null);
  let index = $state<{ cycle?: string; model_version?: ModelVersion; release?: string } | null>(null);
  let problem = $state<string | null>(null);
  let drawing = $state(true);
  let selected = $state<string | null>(null);
  let hover = $state<string | null>(null);
  let title = $state("");
  let saved = $state<string | null>(null);
  // Edits are kept in this browser, per region, once the region is settled.
  const store = () => `fdmr-model-edits-${region}`;
  let edits = $state<Record<string, Edit>>({});
  let editsLoaded = $state(false);
  // Geographic, or the schematic graph for dense parts.
  let layout = $state<"map" | "graph">("map");
  let schematic = $state<Graph | null>(null);
  let reaches: Reach[] = [];
  // Below the block (#177): the part picked, the interfaces between blocks, and the search.
  let part = $state<PartRef | null>(null);
  let ifaces = $state<Iface[]>([]);
  let kinds = $state<Record<string, { channels?: string; pools?: Record<string, string> }>>({});
  let found = $state<Found[]>([]);
  let searchIdx: Found[] = [];
  let query = $state("");
  let searchOpen = $state(false);
  let active = $state(0);
  let focus = $state<{ key: string; n: number } | null>(null);
  let hoverText = $state<string | null>(null);
  let every = $state<Every>({});
  // The owner's key for sending a what-if to the runner: kept in this browser only, never sent anywhere else.
  const KEY = "fdmr-owner-key";
  let ownerKey = $state(localStorage.getItem(KEY) ?? "");
  let keyOpen = $state(false);
  let keyDraft = $state("");
  let sending = $state<string | null>(null);
  let problems = $state<string[]>([]);
  // Events a what-if can add (#130): the reaches whose dam release can be set, and the islands whose levee can be breached.
  let releasable = $state<{ reach: string; gauge: string }[]>([]);
  let breachable = $state<Island[]>([]);
  // Number fields bind as numbers (null when blank), times as "YYYY-MM-DDTHH:MM" read as UTC.
  let release = $state<{ reach: string; flow: number | null; from: string; to: string }>({ reach: "", flow: null, from: "", to: "" });
  let breach = $state<{ island: string; at: string; width: number | null; invert: number | null }>({ island: "", at: "", width: null, invert: null });
  // The what-ifs the runner has published for this region (data/<region>/whatif/index.json), newest first.
  let runs = $state<{ id: string; title: string; finished?: string; edits?: number }[]>([]);
  // The what-if sent last from this browser, followed until it is done (its status is public, by its id).
  interface Job {
    id: string;
    statusUrl: string;
    title: string;
    status: string;
    started?: string;
    finished?: string;
    seconds?: number;
    published?: string;
    error?: string;
    outcomes?: { edit: string; made: boolean; how?: string; why?: string }[];
    checked?: string;
  }
  let job = $state<Job | null>(null);
  const JOB = () => `fdmr-whatif-job-${region}`;
  // The left column stops above the bar at the foot, however tall the bar grows.
  let footHeight = $state(108);
  const POLL_MS = 45_000; // the runner asks for a check every 30 to 60 s: a run that reaches the Delta takes up to an hour

  const regionBlocks = $derived(blocks?.regions[region]?.blocks ?? []);
  const block = $derived(regionBlocks.find((b) => b.id === selected) ?? null);
  const picked = $derived(part ? partKey(part) : null);
  const desc = $derived(part ? describe(part, reaches, ifaces, regionBlocks, blocks, t, kinds, every) : null);
  const labels = $derived(new Map(ifaces.map((i) => [i.id, ifaceLabel(i, t)])));
  const unjoined = $derived(ifaces.filter((i) => i.gap_km !== undefined || i.overlap_km !== undefined));
  // A block edited, or the reach whose dam release an event sets.
  const reachBlock = $derived(new Map(regionBlocks.filter((b) => b.reach).map((b) => [b.reach!, b.id])));
  const edited = $derived(new Set(Object.values(edits).flatMap((e) => (!isScenario(e) ? (e.change === "carve" ? [e.block, e.id] : [e.block]) : e.change === "dam-release" ? [reachBlock.get(e.reach) ?? ""] : []))));
  // Carving (#178): the carves kept as edits, and the one being drafted, grown part by part from the drawer.
  const DRAFT = "(new block)";
  let draft = $state<{ block: string; parts: Parts | null; id: string; title: string; manning: number | null; dispersion: number | null }>(
    { block: "", parts: null, id: "", title: "", manning: null, dispersion: null });
  const carves = $derived(Object.values(edits).filter((e): e is CarveEdit => e.change === "carve"));
  const parentReach = (b: string) => regionBlocks.find((x) => x.id === b)?.reach;
  const drafted = $derived<CarveEdit[]>(draft.parts ? [{ block: draft.block, change: "carve", id: draft.id || DRAFT, title: draft.title, parts: draft.parts, values: {} }] : []);
  const carveIds = $derived([...carves.map((c) => c.id), ...drafted.map((c) => c.id)]);
  // The region's own interfaces (its handoffs), before the carves' cuts are added.
  let baseIfaces: Iface[] = [];
  let baseFeats: Feature[] = [];
  const count = $derived(Object.keys(edits).length);

  // The palette's instrument colours: the model in Dolphin grey on Obsidian,
  // the block picked in Reticle Glow, a block edited in Cadmium.
  // Interfaces in Dolphin 100, their joins in Dolphin 300, a join whose ends do not meet in Cadmium Signal.
  const C = { ground: "#10171a", line: "#8e99a0", node: "#525d64", mesh: "#84bec4", pick: "#97c798", edit: "#fa742a", iface: "#e3e8eb", join: "#b4bec4", warn: "#d4501e", carve: "#f0c419" };
  const FONT = ["Noto Sans Regular"];
  const extent = new Map<string, [number, number, number, number]>();
  // Room for the left column, the drawer and the bar at the foot.
  const PAD = { top: 40, bottom: 150, left: 400, right: 60 };
  /** Room for the panels on this screen: on a phone the left column is hidden, and the drawer takes the foot. */
  const pad = () => (innerWidth > 760 ? { ...PAD, right: Math.min(470, innerWidth / 3) } : { top: 40, bottom: Math.min(360, innerHeight / 2), left: 20, right: 20 });
  function pickBlock(id: string) {
    selected = id;
    part = null;
    const b = extent.get(id);
    if (map && b) map.fitBounds(b, { padding: pad(), maxZoom: 12, duration: 600 });
  }
  /** Pick a part (#177): it and its block, and bring it into view in either layout. */
  function pickPart(p: PartRef, zoom = true) {
    part = p;
    selected = p.type === "interface" ? null : (reaches.find((r) => r.id === p.reach)?.block ?? null);
    if (!zoom) return;
    focus = { key: partKey(p), n: (focus?.n ?? 0) + 1 };
    const b = partBounds(p, reaches, ifaces);
    if (map && b && layout === "map") {
      const span = Math.max(b[2] - b[0], b[3] - b[1]);
      map.fitBounds(span < 1e-4 ? [b[0] - 0.01, b[1] - 0.01, b[2] + 0.01, b[3] + 0.01] : b, { padding: pad(), maxZoom: p.type === "node" ? 13.5 : 13, duration: 600 });
    }
  }
  function pickFound(f: Found) {
    searchOpen = false;
    if (f.part) pickPart(f.part);
    else if (f.block) pickBlock(f.block);
  }
  function searchKey(e: KeyboardEvent) {
    if (e.key === "ArrowDown") active = Math.min(found.length - 1, active + 1);
    else if (e.key === "ArrowUp") active = Math.max(0, active - 1);
    else if (e.key === "Escape") searchOpen = false;
    else if (e.key === "Enter" && found[active]) pickFound(found[active]);
    else return;
    e.preventDefault();
  }
  $effect(() => {
    found = search(searchIdx, query);
    active = 0;
  });
  function unpick() {
    selected = null;
    part = null;
  }
  const BASE = own("");

  // With a part picked, its block is drawn only a shade lighter, so the part itself stands out in Reticle Glow.
  function colourBy(normal: string): ExpressionSpecification {
    return ["case", ["==", ["get", "block"], selected ?? ""], part ? C.join : C.pick, ["in", ["get", "block"], ["literal", carveIds]], C.carve,
      ["in", ["get", "block"], ["literal", [...edited]]], C.edit, normal] as unknown as ExpressionSpecification;
  }
  function restyle() {
    if (!map?.getLayer("lines")) return;
    map.setPaintProperty("lines", "line-color", colourBy(C.line));
    map.setPaintProperty("mesh-wire", "line-color", colourBy(C.mesh));
    map.setPaintProperty("pools", "line-color", colourBy(C.mesh));
    map.setPaintProperty("nodes", "circle-color", colourBy(C.node));
    map.setPaintProperty("mesh-wire", "line-opacity", ["case", ["==", ["get", "block"], selected ?? ""], 0.75, 0.32] as unknown as ExpressionSpecification);
  }
  $effect(() => {
    void selected;
    void edited;
    void part;
    void carveIds;
    restyle();
  });
  // The carves (#178): their parts drawn as blocks of their own, and their cuts as interfaces, in both views.
  $effect(() => {
    void drawing;
    const all = [...carves, ...drafted];
    untrack(() => {
      const taken = carvedKeys(all, reaches, parentReach);
      ifaces = [...baseIfaces, ...cutIfaces(all, reaches, parentReach)];
      (map?.getSource("ifaces") as GeoJSONSource | undefined)?.setData({ type: "FeatureCollection", features: ifaceMarks(ifaces) });
      (map?.getSource("model") as GeoJSONSource | undefined)?.setData({ type: "FeatureCollection",
        features: baseFeats.map((f) => (f.properties.key && taken.has(f.properties.key) ? { ...f, properties: { ...f.properties, block: taken.get(f.properties.key)! } } : f)) });
      if (schematic) {
        schematic = null;
        if (layout === "graph") showGraph();
      }
    });
  });
  /** Each interface's marks: a point where it is (its label there), the line it runs along, and the join drawn from the giving reach's end. */
  function ifaceMarks(list: Iface[]): GeoJSON.Feature[] {
    const marks: GeoJSON.Feature[] = [];
    for (const i of list) {
      const flagged = i.gap_km !== undefined || i.overlap_km !== undefined;
      const place = placeShort(i.place);
      const label = (flagged ? "⚠ " : "") + ifaceLabel(i, t) + (place ? `\n${place}` : "");
      for (const m of i.marks) {
        const props = { iface: i.id, flagged, label: m.export ? `${ifaceLabel(i, t)}: ${m.export}` : label };
        marks.push({ type: "Feature", geometry: { type: "Point", coordinates: m.at }, properties: { ...props, what: "mark" } });
        if (m.geometry.type === "MultiLineString") marks.push({ type: "Feature", geometry: m.geometry, properties: { ...props, what: "line" } });
        if (m.join) marks.push({ type: "Feature", geometry: { type: "LineString", coordinates: m.join }, properties: { ...props, what: "join" } });
      }
    }
    return marks;
  }
  // The part picked, drawn over the model.
  $effect(() => {
    const shape = part ? partShape(part, reaches, ifaces) : null;
    (map?.getSource("picked") as GeoJSONSource | undefined)?.setData({ type: "FeatureCollection", features: shape ? [{ type: "Feature", geometry: shape, properties: {} }] : [] });
  });
  $effect(() => {
    if (editsLoaded) localStorage.setItem(store(), JSON.stringify(edits));
  });

  onMount(async () => {
    // The region first (from the address or the path), then only its own files.
    const b = await json<Blocks>(own("blocks.json"));
    settleRegion(Object.keys(b?.regions ?? {}));
    edits = JSON.parse(localStorage.getItem(store()) ?? "{}");
    editsLoaded = true;
    const ix = await json<{ cycle: string; model_version: ModelVersion; release?: string; reaches: { id: string; kind?: string; dims?: number }[]; handoffs?: Handoff[]; places?: string }>(data(`${mapFolder(region)}/index.json`));
    blocks = b;
    index = ix;
    resumeJob();
    const regionToml = await text(`region-data/${region}/region.toml`);
    void loadEvents(ix, regionToml);
    if (!b || !b.regions[region]) {
      problem = t("editor_no_blocks");
      return;
    }
    if (!ix) {
      problem = t("editor_no_cycle");
      return;
    }
    const byReach = new Map(b.regions[region].blocks.filter((x) => x.reach).map((x) => [x.reach!, x.id]));
    const geoms = await Promise.all(ix.reaches.map(async (r) => [r, await json<LineGeometry | NetworkGeometry | MeshGeometry>(data(`${mapFolder(region)}/geometry/${r.id}.json`))] as const));
    // The kind of place each network's channels and pools are (places.json, #32), where published.
    if (ix.places) kinds = (await json<{ reaches?: typeof kinds }>(data(`${mapFolder(region)}/${ix.places}`)))?.reaches ?? {};
    const feats: Feature[] = [];
    for (const [r, g] of geoms) if (g && byReach.has(r.id)) feats.push(...features(byReach.get(r.id)!, r.id, r.kind ?? "", g));
    reaches = geoms.filter(([r, g]) => g && byReach.has(r.id)).map(([r, g]) => ({ id: r.id, block: byReach.get(r.id)!, kind: r.kind ?? "", g: g! }));
    // The interfaces between blocks (#177): the region's handoffs, as index.json publishes them.
    baseIfaces = interfaces(ix.handoffs ?? [], reaches, handoffPlaces(regionToml ?? ""), b.regions[region].blocks);
    ifaces = baseIfaces;
    baseFeats = feats;
    searchIdx = searchIndex(reaches, ifaces, b.regions[region].blocks, { block: t("editor_search_block"), channel: t("editor_search_channel"), node: t("editor_search_node"), pool: t("editor_search_pool"), iface: t("editor_search_iface") });
    found = search(searchIdx, query);
    void loadEvery(b.regions[region].blocks);
    // Each block's extent, to fit the view to it when it is picked, and the whole model's.
    for (const [r, g] of geoms) {
      const id = byReach.get(r.id);
      if (!g || !id) continue;
      const pts: number[][] = "lon" in g ? g.lon.map((x, i) => [x, g.lat[i]]) : "nodes" in g ? g.nodes.map((n) => [n.lon, n.lat]) : g.lines.flat();
      const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
      if (xs.length) extent.set(id, [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)]);
    }
    const all = [...extent.values()];
    const whole: [number, number, number, number] | undefined = all.length
      ? [Math.min(...all.map((b) => b[0])), Math.min(...all.map((b) => b[1])), Math.max(...all.map((b) => b[2])), Math.max(...all.map((b) => b[3]))]
      : undefined;
    const marks = ifaceMarks(ifaces);
    map = new MapLibre({
      container: mapEl,
      style: { version: 8, glyphs: `${BASE}basemap/assets/fonts/{fontstack}/{range}.pbf`, sources: {}, layers: [{ id: "ground", type: "background", paint: { "background-color": C.ground } }] },
      bounds: whole,
      fitBoundsOptions: { padding: innerWidth > 760 ? PAD : { top: 150, bottom: 140, left: 10, right: 10 } },
      attributionControl: false,
    });
    map.on("load", () => {
      const m = map!;
      m.addSource("model", { type: "geojson", data: { type: "FeatureCollection", features: feats } });
      m.addSource("ifaces", { type: "geojson", data: { type: "FeatureCollection", features: marks } });
      m.addSource("picked", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
      const isPart = (...p: string[]) => ["in", ["get", "part"], ["literal", p]] as unknown as ExpressionSpecification;
      const what = (w: string) => ["==", ["get", "what"], w] as unknown as ExpressionSpecification;
      const warn = (normal: string) => ["case", ["get", "flagged"], C.warn, normal] as unknown as ExpressionSpecification;
      const zoomed = (a: number, b: number) => ["interpolate", ["linear"], ["zoom"], 7, a, 12, b] as unknown as ExpressionSpecification;
      m.addLayer({ id: "mesh-fill", type: "fill", source: "model", filter: isPart("mesh", "pool"), paint: { "fill-color": C.mesh, "fill-opacity": 0.04 } });
      m.addLayer({ id: "mesh-wire", type: "line", source: "model", filter: isPart("mesh"), paint: { "line-color": C.mesh, "line-width": 0.4, "line-opacity": 0.32 } });
      m.addLayer({ id: "pools", type: "line", source: "model", filter: isPart("pool"), paint: { "line-color": C.mesh, "line-width": 1 } });
      m.addLayer({
        id: "lines", type: "line", source: "model", filter: isPart("river", "channel", "canal"), layout: { "line-join": "round", "line-cap": "round" },
        paint: {
          "line-color": C.line,
          "line-width": ["interpolate", ["linear"], ["zoom"], 7, ["match", ["get", "part"], "river", 1.6, 0.9], 12, ["match", ["get", "part"], "river", 3, 2]] as unknown as ExpressionSpecification,
          "line-dasharray": ["match", ["get", "part"], "canal", ["literal", [2, 1]], ["literal", [1, 0]]] as unknown as ExpressionSpecification,
        },
      });
      m.addLayer({ id: "nodes", type: "circle", source: "model", filter: isPart("node"), paint: { "circle-color": C.node, "circle-radius": zoomed(1, 3) } });
      // Every pool as a ring where it lies, so the ones with no mapped outline can be seen and picked too.
      m.addLayer({ id: "pool-points", type: "circle", source: "model", filter: isPart("pool-point"), paint: { "circle-color": C.mesh, "circle-opacity": 0.25, "circle-radius": zoomed(3.5, 7), "circle-stroke-color": C.mesh, "circle-stroke-width": 1.2 } });
      // The interfaces (#177): joins dashed, lines along a mesh's edge, and a mark with its label at each.
      m.addLayer({ id: "iface-joins", type: "line", source: "ifaces", filter: what("join"), paint: { "line-color": warn(C.join), "line-width": 1.6, "line-dasharray": [3, 2] } });
      m.addLayer({ id: "iface-lines", type: "line", source: "ifaces", filter: what("line"), layout: { "line-cap": "round" }, paint: { "line-color": warn(C.iface), "line-width": 3, "line-opacity": 0.85 } });
      m.addLayer({ id: "picked-fill", type: "fill", source: "picked", filter: ["==", ["geometry-type"], "Polygon"] as unknown as ExpressionSpecification, paint: { "fill-color": C.pick, "fill-opacity": 0.35 } });
      m.addLayer({ id: "picked-line", type: "line", source: "picked", filter: ["!=", ["geometry-type"], "Point"] as unknown as ExpressionSpecification, layout: { "line-cap": "round", "line-join": "round" }, paint: { "line-color": C.pick, "line-width": 5 } });
      m.addLayer({ id: "picked-point", type: "circle", source: "picked", filter: ["==", ["geometry-type"], "Point"] as unknown as ExpressionSpecification, paint: { "circle-color": C.pick, "circle-radius": 8, "circle-stroke-color": C.ground, "circle-stroke-width": 2 } });
      m.addLayer({ id: "iface-points", type: "circle", source: "ifaces", filter: what("mark"), paint: { "circle-color": warn(C.iface), "circle-radius": zoomed(4.5, 7), "circle-stroke-color": C.ground, "circle-stroke-width": 1.5 } }, "picked-fill");
      m.addLayer({
        id: "iface-labels", type: "symbol", source: "ifaces", filter: what("mark"),
        layout: { "text-field": ["get", "label"], "text-font": FONT, "text-size": 11, "text-offset": [0.8, 0], "text-anchor": "left", "text-max-width": 18, "text-optional": true },
        paint: { "text-color": warn(C.iface), "text-halo-color": C.ground, "text-halo-width": 1.5 },
      });
      // A wide, invisible line over the thin ones, so a channel is easy to pick.
      m.addLayer({ id: "hit", type: "line", source: "model", filter: isPart("river", "channel", "canal"), paint: { "line-color": "#000", "line-opacity": 0, "line-width": 12 } }, "iface-joins");
      restyle();
      drawing = false;
      // The part under the pointer: an interface first, then a junction, a pool, a channel or element, and a mesh last.
      const order = ["iface-points", "iface-lines", "nodes", "pool-points", "hit", "iface-joins", "pools", "mesh-fill"];
      const at = (pt: { x: number; y: number }) => {
        const fs = m.queryRenderedFeatures([[pt.x - 5, pt.y - 5], [pt.x + 5, pt.y + 5]], { layers: order });
        fs.sort((a, b) => order.indexOf(a.layer.id) - order.indexOf(b.layer.id));
        const pr = (fs[0]?.properties ?? {}) as { block?: string; key?: string; iface?: string };
        const p: PartRef | null = pr.iface ? { type: "interface", id: pr.iface } : pr.key ? parseKey(pr.key) : null;
        return { block: pr.block ?? null, part: p, text: p ? partText(p, pr.block) : pr.block ? blockName(pr.block) : null };
      };
      m.on("click", (e) => {
        const hit = at(e.point);
        if (hit.part) pickPart(hit.part, false);
        else {
          part = null;
          selected = hit.block;
        }
      });
      m.on("mousemove", (e) => {
        const hit = at(e.point);
        hover = hit.block;
        hoverText = hit.text;
        m.getCanvas().style.cursor = hit.text ? "pointer" : "";
      });
      // A part picked before the map was ready: draw it now (the effect that draws it runs again).
      if (part) part = { ...part };
    });
  });

  /** What a network's block sets once for every channel, where its geometry gives no channel its own (Rhine–Meuse:
   * one Manning's n, one dispersion length): from its descriptor, or the section of the region's file it names. */
  async function loadEvery(list: Block[]) {
    const out: Every = {};
    for (const r of reaches) {
      const blk = list.find((x) => x.id === r.block);
      if (!blk || !("nodes" in r.g)) continue;
      const num = (name: string) => blk.values.find((v) => v.name === name && typeof v.value === "number")?.value as number | undefined;
      const e: Every[string] = { manning: num("manning"), dispersion_m: num("dispersion_m") };
      const holder = blk.values.find((v) => v.file?.endsWith(".toml") && v.at && /\bdispersion_m\b/.test(v.summary ?? ""));
      if (e.dispersion_m === undefined && holder?.file && holder.at) {
        const file = await text(holder.file.replace(/^regions\//, "region-data/"));
        if (file) e.dispersion_m = tomlNumber(file, holder.at, "dispersion_m");
      }
      out[r.id] = e;
    }
    every = out;
  }

  /** A part's short name, for the pointer's label. */
  function partText(p: PartRef, block?: string): string {
    if (p.type === "interface") return labels.get(p.id) ?? p.id;
    const g = reaches.find((x) => x.id === p.reach)?.g;
    const of = block ? `${blockName(block)}: ` : "";
    if (p.type === "channel" && g && "nodes" in g) return of + t("editor_part_channel", { id: g.elements[p.index]?.id ?? "" });
    if (p.type === "node") return of + t("editor_part_node", { id: p.id });
    if (p.type === "pool") return of + p.id.replace(/_/g, " ");
    return of + t("editor_part_element", { i: p.index + 1 });
  }

  // --- Edits ----------------------------------------------------------------------------------

  function setLaw(b: Block, process: string, published: string, to: string) {
    const e: Edit = { block: b.id, change: "law", process, published, to };
    const k = editKey(e);
    const next = { ...edits };
    if (to === published) delete next[k];
    else next[k] = e;
    edits = next;
  }
  function lawNow(b: Block, process: string, published: string): string {
    const e = edits[`${b.id}/law/${process}`];
    return e && e.change === "law" ? e.to : published;
  }

  /** How a value is edited: a number, a word, a switch, or JSON for anything with parts. */
  function shape(v: ValueRow): "number" | "text" | "bool" | "json" {
    if (typeof v.value === "number") return "number";
    if (typeof v.value === "string") return "text";
    if (typeof v.value === "boolean") return "bool";
    return "json";
  }
  const shown = (x: unknown) => (typeof x === "string" ? x : JSON.stringify(x, null, 1));
  function valueNow(b: Block, v: ValueRow): unknown {
    const e = edits[`${b.id}/value/${v.name}`];
    return e && e.change === "value" ? e.to : v.value;
  }
  let jsonProblem = $state<Record<string, string>>({});
  function setValue(b: Block, v: ValueRow, raw: string) {
    const k = `${b.id}/value/${v.name}`;
    let to: unknown = raw;
    const s = shape(v);
    if (s === "number") {
      to = raw.trim() === "" ? null : Number(raw);
      if (Number.isNaN(to)) return;
    } else if (s === "bool") {
      to = raw === "true";
    } else if (s === "json") {
      try {
        to = raw.trim() === "" ? v.value : JSON.parse(raw);
        jsonProblem = { ...jsonProblem, [k]: "" };
      } catch {
        jsonProblem = { ...jsonProblem, [k]: t("editor_bad_json") };
        return;
      }
    }
    const next = { ...edits };
    if (JSON.stringify(to) === JSON.stringify(v.value)) delete next[k];
    else next[k] = { block: b.id, change: "value", name: v.name, file: v.file, at: v.at, sources: v.sources, published: v.value ?? v.summary ?? null, to };
    edits = next;
  }
  function setSupplied(b: Block, port: string, quantity: string, published: string, to: string) {
    const e: Edit = { block: b.id, change: "port", port, quantity, published, to };
    const k = editKey(e);
    const next = { ...edits };
    if (to.trim() === published) delete next[k];
    else next[k] = { ...e, to: to.trim() };
    edits = next;
  }
  const suppliedNow = (b: Block, port: string, q: string, published: string) => {
    const e = edits[`${b.id}/port/${port}/${q}`];
    return e && e.change === "port" ? e.to : published;
  };
  // --- Part of a block (#178) ------------------------------------------------------------------
  /** The part picked, as a what-if names it, and its block (a channel of a network, or a river element as its stretch). */
  const here = $derived.by(() => {
    if (!part || !desc?.block) return null;
    const parts = partsOf(part, reaches);
    const blk = regionBlocks.find((b) => b.id === desc.block);
    return parts && blk ? { parts, block: blk.id, network: "channels" in parts } : null;
  });
  const partNames = (network: boolean): PartValue[] => (Object.keys(PART_VALUES) as PartValue[]).filter((n) => (network ? PART_VALUES[n].network : PART_VALUES[n].river));
  const partKeyOf = (block: string, parts: Parts, name: PartValue) => editKey({ block, change: "part", parts, name, to: 0 });
  function partNow(block: string, parts: Parts, name: PartValue): number | null {
    const e = edits[partKeyOf(block, parts, name)];
    return e && e.change === "part" ? e.to : null;
  }
  function setPart(block: string, parts: Parts, name: PartValue, raw: string) {
    const k = partKeyOf(block, parts, name);
    const next = { ...edits };
    const v = raw.trim() === "" ? null : Number(raw);
    if (v === null) delete next[k];
    else if (okValue(name, v)) next[k] = { block, change: "part", parts, name, to: v };
    else return;
    edits = next;
  }
  const inDraft = (h: { parts: Parts; block: string }) =>
    draft.block === h.block && !!draft.parts && ("channels" in h.parts && "channels" in draft.parts ? draft.parts.channels.includes(h.parts.channels[0])
      : "stretch" in h.parts && "stretch" in draft.parts ? draft.parts.stretch.from_m <= h.parts.stretch.from_m && h.parts.stretch.to_m <= draft.parts.stretch.to_m : false);
  function toDraft(h: { parts: Parts; block: string }) {
    const parts = grow(draft.block === h.block ? draft.parts : null, h.parts);
    draft = { ...draft, block: h.block, parts: "channels" in parts && !parts.channels.length ? null : parts };
  }
  function clearDraft() {
    draft = { block: "", parts: null, id: "", title: "", manning: null, dispersion: null };
  }
  /** Where the draft is cut: its junctions shared with the rest, or its stretch's ends. */
  const draftCuts = $derived.by(() => {
    const r = reaches.find((x) => x.id === parentReach(draft.block));
    if (!r || !draft.parts) return [];
    if ("channels" in draft.parts && "nodes" in r.g) {
      const g = r.g;
      return cutNodes(g, draft.parts.channels).map((n) => g.nodes.find((x) => x.id === n)?.name ?? String(n));
    }
    if ("stretch" in draft.parts && !("nodes" in r.g) && !("triangles" in r.g)) return cutPlaces(r.g, draft.parts.stretch.from_m, draft.parts.stretch.to_m).map((x) => `${+(x / 1000).toFixed(2)} km`);
    return [];
  });
  const draftOk = $derived(!!draft.parts && okId(draft.id) && !regionBlocks.some((b) => b.id === draft.id) && !carves.some((c) => c.id === draft.id) && draftCuts.length > 0
    && (draft.manning === null || okValue("manning", draft.manning)) && (draft.dispersion === null || okValue("dispersion_factor", draft.dispersion)));
  function addCarve() {
    if (!draftOk || !draft.parts) return;
    const values: CarveEdit["values"] = {};
    if (draft.manning !== null && "channels" in draft.parts) values.manning = draft.manning;
    if (draft.dispersion !== null) values.dispersion_factor = draft.dispersion;
    const e: Edit = { block: draft.block, change: "carve", id: draft.id, title: draft.title.trim(), parts: draft.parts, values };
    edits = { ...edits, [editKey(e)]: e };
    clearDraft();
  }

  function undo(k: string) {
    const next = { ...edits };
    delete next[k];
    edits = next;
  }
  function save() {
    if (!blocks) return;
    const spec = whatIf(region, title.trim() || t("editor_untitled"), blocks, { cycle: index?.cycle, model_version: index?.model_version, release: index?.release }, Object.values(edits));
    const name = `whatif-${region}-${stamp()}.json`;
    download(name, JSON.stringify(spec, null, 1) + "\n", "application/json");
    saved = t("editor_saved", { name });
  }
  function showGraph() {
    if (!schematic && reaches.length) {
      const g = toGraph(reaches, ifaces);
      // A carved part's channels are its own block's (#178).
      const taken = carvedKeys([...carves, ...drafted], reaches, parentReach);
      for (const e of g.edges) if (e.key && taken.has(e.key)) e.block = taken.get(e.key)!;
      relax(g);
      schematic = g;
    }
    layout = "graph";
    if (part) focus = { key: partKey(part), n: (focus?.n ?? 0) + 1 };
  }
  function showMap() {
    layout = "map";
    const b = part ? partBounds(part, reaches, ifaces) : null;
    if (map && b) map.fitBounds(b, { padding: pad(), maxZoom: 13, duration: 0 });
  }
  /** One of the region's own settings files (region-data/), as text. */
  async function text(p: string): Promise<string | null> {
    try {
      const r = await fetch(own(p), { cache: "no-store" });
      return r.ok ? await r.text() : null;
    } catch {
      return null;
    }
  }
  function download(name: string, text: string, type: string) {
    const url = URL.createObjectURL(new Blob([text], { type }));
    const a = document.createElement("a");
    a.href = url;
    a.download = name;
    a.click();
    URL.revokeObjectURL(url);
  }
  const stamp = () => new Date().toISOString().slice(0, 16).replace(/[:]/g, "");
  async function propose() {
    if (!blocks) return;
    const read = async (p: string) => {
      try {
        const r = await fetch(own(p), { cache: "no-store" });
        return r.ok ? await r.text() : null;
      } catch {
        return null;
      }
    };
    const out = await proposal(title.trim() || t("editor_untitled"), region, blocks, Object.values(edits), read);
    const name = `whatif-${region}-${stamp()}.patch`;
    download(name, out.text, "text/x-diff");
    saved = t("editor_proposed", { name, n: out.applied, m: out.manual.length });
  }
  // --- Events (#130) ---------------------------------------------------------------------------
  /** What the region lets a what-if do to it: its release reaches (region.toml) and its islands (islands.toml). */
  async function loadEvents(ix: { cycle?: string; handoffs?: Handoff[] } | null, rt: string | null) {
    const [it, list] = await Promise.all([
      text(`region-data/${region}/islands.toml`),
      json<{ whatifs?: { id: string; title: string; finished?: string; edits?: number }[] }>(data("whatif/index.json")),
    ]);
    releasable = rt ? releaseReaches(rt) : [];
    breachable = it ? readIslands(it) : [];
    runs = list?.whatifs ?? [];
    const from = (ix?.cycle ?? new Date().toISOString()).slice(0, 16);
    release = { reach: releasable[0]?.reach ?? "", flow: null, from, to: "" };
    breach = { island: breachable[0]?.id ?? "", at: from, width: null, invert: null };
  }
  /** A time typed as UTC (datetime-local, read as UTC) in the specification's form. */
  const utc = (v: string) => (v ? `${v.slice(0, 16)}Z` : "");
  const given = (v: number | null | undefined) => (typeof v === "number" && Number.isFinite(v) ? v : undefined);
  function addRelease() {
    const flow = given(release.flow);
    if (!release.reach || !release.from || flow === undefined || flow < 0 || flow > 20_000) return;
    const e: Edit = { change: "dam-release", reach: release.reach, flow_m3s: flow, from: utc(release.from), to: release.to ? utc(release.to) : null };
    edits = { ...edits, [editKey(e)]: e };
  }
  function addBreach() {
    if (!breach.island || !breach.at) return;
    const w = given(breach.width), z = given(breach.invert);
    const e: Edit = { change: "levee-breach", island: breach.island, at: utc(breach.at), ...(w !== undefined && w > 0 ? { width_m: w } : {}), ...(z !== undefined ? { invert_m: z } : {}) };
    edits = { ...edits, [editKey(e)]: e };
  }
  const islandName = (id: string) => breachable.find((i) => i.id === id)?.name ?? id;
  const breachIsland = $derived(breachable.find((i) => i.id === breach.island));

  // --- Sending to the runner (#130, docs/format.md "Model edits") -------------------------------
  // POST the specification with the owner's key as a bearer token; the runner queues it and says where its status is.
  const ENDPOINT = own("runner/whatif");
  async function send() {
    if (!blocks || !ownerKey) return;
    const spec = whatIf(region, title.trim() || t("editor_untitled"), blocks, { cycle: index?.cycle, model_version: index?.model_version, release: index?.release }, Object.values(edits));
    sending = t("editor_sending");
    problems = [];
    try {
      const r = await fetch(ENDPOINT, { method: "POST", headers: { "Content-Type": "application/json", Authorization: `Bearer ${ownerKey}` }, body: JSON.stringify(spec) });
      const body = (await r.json().catch(() => ({}))) as { id?: string; status?: string; status_url?: string; error?: string; problems?: string[] };
      if (r.status === 202 && body.id) {
        sending = null;
        follow({ id: body.id, statusUrl: body.status_url ?? `runner/whatif/${body.id}`, title: spec.title, status: body.status ?? "queued" });
      } else if (r.status === 400) {
        sending = t("editor_send_invalid");
        problems = body.problems?.length ? body.problems : [body.error ?? String(r.status)];
      } else if (r.status === 401 || r.status === 403) sending = t("editor_send_refused");
      else if (r.status === 404 || r.status === 405) sending = t("editor_send_not_yet");
      else if (r.status === 411 || r.status === 413) sending = t("editor_send_too_big");
      else if (r.status === 429) sending = t("editor_send_busy");
      else sending = t("editor_send_failed", { status: r.status });
    } catch {
      sending = t("editor_send_unreached");
    }
  }
  // The emulator's rough answer at once (#193): the same edits, nothing queued or run.
  let quick = $state<Quick | null>(null);
  async function quickLook() {
    if (!ownerKey) return;
    sending = t("editor_quick_asking");
    problems = [];
    quick = null;
    try {
      const r = await fetch(own(`runner/whatif/quick/${region}`), { method: "POST", headers: { "Content-Type": "application/json", Authorization: `Bearer ${ownerKey}` }, body: JSON.stringify({ edits: Object.values(edits) }) });
      const body = (await r.json().catch(() => ({}))) as Quick;
      if (r.status === 200) {
        sending = null;
        quick = body;
      } else if (r.status === 401 || r.status === 403) sending = t("editor_send_refused");
      else if (r.status === 404 || r.status === 405) sending = t("editor_quick_none");
      else sending = t("editor_quick_cannot", { why: body.error ?? String(r.status) });
    } catch {
      sending = t("editor_send_unreached");
    }
  }
  let pollTimer: ReturnType<typeof setTimeout> | null = null;
  /** Follow a what-if sent: kept in this browser, so a reload carries on following it. */
  function follow(j: Job) {
    job = j;
    localStorage.setItem(JOB(), JSON.stringify(j));
    if (pollTimer) clearTimeout(pollTimer);
    if (j.status === "queued" || j.status === "running") pollTimer = setTimeout(check, POLL_MS);
  }
  async function check() {
    pollTimer = null;
    if (!job) return;
    const r = await fetch(own(job.statusUrl), { cache: "no-store" }).catch(() => null);
    if (r?.status === 404) {
      follow({ ...job, status: "lost" });
      return;
    }
    const s = r?.ok ? ((await r.json().catch(() => null)) as Record<string, unknown> | null) : null;
    if (!s) {
      follow(job); // not reached this time: ask again later
      return;
    }
    const str = (k: string) => (typeof s[k] === "string" ? (s[k] as string) : undefined);
    follow({
      ...job,
      status: str("status") ?? job.status,
      started: str("started"),
      finished: str("finished"),
      seconds: typeof s.seconds === "number" ? s.seconds : undefined,
      published: str("published"),
      error: str("error"),
      outcomes: Array.isArray(s.edits) ? (s.edits as Job["outcomes"]) : job.outcomes,
      checked: new Date().toISOString().slice(11, 16),
    });
    if (job?.status === "done") {
      const list = await json<{ whatifs?: { id: string; title: string; finished?: string; edits?: number }[] }>(data("whatif/index.json"));
      runs = list?.whatifs ?? runs;
    }
  }
  function resumeJob() {
    try {
      const j = JSON.parse(localStorage.getItem(JOB()) ?? "null") as Job | null;
      if (j?.id && j.statusUrl) {
        job = j;
        if (j.status === "queued" || j.status === "running") void check();
      }
    } catch {
      localStorage.removeItem(JOB());
    }
  }
  function dismissJob() {
    if (pollTimer) clearTimeout(pollTimer);
    job = null;
    localStorage.removeItem(JOB());
  }
  /** The map, opened on a what-if's file set. */
  const whatifLink = (id: string) => `${page("")}&whatif=${encodeURIComponent(id)}`;
  function saveKey() {
    ownerKey = keyDraft.trim();
    if (ownerKey) localStorage.setItem(KEY, ownerKey);
    else localStorage.removeItem(KEY);
    keyDraft = "";
    keyOpen = false;
  }
  const blockName = (id: string) => regionBlocks.find((b) => b.id === id)?.name ?? id;
  const when = (iso: string) => iso.replace("T", " ").replace(/Z$/, " UTC");
  const editText = (e: Edit) =>
    e.change === "dam-release" ? t("editor_edit_release", { flow: e.flow_m3s.toLocaleString("en-US"), from: when(e.from), to: e.to ? when(e.to) : t("editor_release_to_end") })
    : e.change === "levee-breach" ? t("editor_edit_breach", { at: when(e.at) }) + (e.width_m !== undefined || e.invert_m !== undefined ? ` (${[e.width_m !== undefined ? `${e.width_m} m wide` : "", e.invert_m !== undefined ? `bottom ${e.invert_m} m` : ""].filter(Boolean).join(", ")})` : "")
    : e.change === "law" ? t("editor_edit_law", { process: e.process, from: e.published, to: e.to })
    : e.change === "value" ? t("editor_edit_value", { name: e.name })
    : e.change === "part" ? t("editor_edit_part", { part: partsText(e.parts), name: t(`editor_part_value_${e.name}`), to: e.to })
    : e.change === "carve" ? t("editor_edit_carve", { part: partsText(e.parts), id: e.id })
    : t("editor_edit_port", { port: e.port, q: e.quantity, to: e.to });
</script>

<div class="editor-shell">
  <nav class="editor-navigation" aria-label="Sturgeon navigation">
    <a href={page("")}>{t("editor_to_map")}</a>
    <a href={page("validation/")}>{t("review_nav")}</a>
    <a href="/sturgeon/">{t("sturgeon_nav")}</a>
    <a href={page("help/")}>{t("help_title")}</a>
    <a href="https://tripofisch.com/privacy/" rel="privacy-policy" title={t("privacy_about")}>{t("privacy_nav")}</a>
  </nav>
<div class="editor">
  <div class="map" bind:this={mapEl} class:hidden={layout === "graph"}></div>
  {#if layout === "graph" && schematic}
    <Schematic graph={schematic} {selected} {picked} {edited} carved={new Set(carveIds)} colours={C} {labels} {focus} right={(selected || part) && innerWidth > 760 ? Math.min(450, innerWidth / 3) : 0}
      onpick={(b, p) => (p ? pickPart(p, false) : ((part = null), (selected = b)))} onhover={(text) => (hoverText = text)} />
  {/if}

  <div class="left" style:bottom={`${footHeight + 22}px`}>
  <header class="card">
    <h1>{t("editor_title")}</h1>
    <p>{t("editor_intro")}</p>
    <nav aria-label="Regions">
      {#each Object.entries(blocks?.regions ?? {}) as [id, r]}
        <a href={regionLink(id)} class:on={id === region}>{r.name.split(",")[0]}</a>
      {/each}
    </nav>
    <div class="layout" role="radiogroup" aria-label={t("editor_layout")}>
      <button role="radio" aria-checked={layout === "map"} class:on={layout === "map"} onclick={showMap}>{t("editor_layout_map")}</button>
      <button role="radio" aria-checked={layout === "graph"} class:on={layout === "graph"} disabled={drawing} onclick={showGraph}>{t("editor_layout_graph")}</button>
    </div>
    {#if index?.release || index?.model_version}<p class="release"><Version release={index.release} version={index.model_version} /></p>{/if}
    <div class="search">
      <input type="search" bind:value={query} placeholder={t("editor_search_placeholder")} aria-label={t("editor_search_placeholder")} disabled={drawing}
        role="combobox" aria-expanded={searchOpen && found.length > 0} aria-controls="editor-found" aria-autocomplete="list"
        onfocus={() => (searchOpen = true)} oninput={() => (searchOpen = true)} onkeydown={searchKey} />
      {#if searchOpen && query.trim()}
        {#if found.length}
          <ul class="found" id="editor-found" role="listbox">
            {#each found as f, i}
              <li role="option" aria-selected={i === active}>
                <button class:on={i === active} onclick={() => pickFound(f)} onmouseenter={() => (active = i)}>{f.label}<small>{f.what}</small></button>
              </li>
            {/each}
          </ul>
        {:else if !drawing}
          <p class="hint none">{t("editor_search_none")}</p>
        {/if}
      {/if}
    </div>
    {#if problem}<p class="problem">{problem}</p>{:else if drawing}<p>{t("editor_drawing")}</p>{:else if layout === "graph"}<p>{t("editor_graph_note")}</p>{/if}
    {#if unjoined.length}
      <p class="unjoined">⚠ {t("editor_unjoined", { n: unjoined.length })}
        {#each unjoined as i, k}<button class="link" onclick={() => pickPart({ type: "interface", id: i.id })}>{i.from} → {i.to}</button>{k < unjoined.length - 1 ? ", " : ""}{/each}</p>
    {/if}
  </header>

  <nav class="list card" aria-label={t("editor_blocks")}>
    <h2>{t("editor_blocks")}</h2>
    <ul>
      {#each regionBlocks as b (b.id)}
        <li>
          <button class:on={selected === b.id} class:edited={edited.has(b.id)} class:hover={hover === b.id} onclick={() => pickBlock(b.id)}>
            {b.name ?? b.id}<small>{t(`editor_type_${b.type}`) !== `editor_type_${b.type}` ? t(`editor_type_${b.type}`) : b.type}</small>
          </button>
        </li>
      {/each}
    </ul>
    {#if ifaces.length}
      <h2 class="ifaces">{t("editor_ifaces", { n: ifaces.length })}</h2>
      <p class="hint">{t("editor_ifaces_hint")}</p>
      <ul>
        {#each ifaces as i (i.id)}
          <li>
            <button class:on={picked === `iface:${i.id}`} class:flag={i.gap_km !== undefined || i.overlap_km !== undefined} onclick={() => pickPart({ type: "interface", id: i.id })}>
              {i.gap_km !== undefined || i.overlap_km !== undefined ? "⚠ " : ""}{i.from} → {i.to}<small>{t(`editor_iface_${i.kind}_short`)}</small>
            </button>
          </li>
        {/each}
      </ul>
    {/if}
  </nav>

  {#if draft.parts}
    <section class="carve card" aria-label={t("editor_carve")}>
      <h2>{t("editor_carve")}</h2>
      <p class="hint">{t("editor_carve_hint", { block: blockName(draft.block) })}</p>
      <p><b>{partsText(draft.parts)}</b></p>
      <p class="hint">{draftCuts.length ? t("editor_carve_cuts", { cuts: draftCuts.join(", ") }) : t("editor_carve_no_cuts")}</p>
      <div class="form">
        <label>{t("editor_carve_id")}<input type="text" bind:value={draft.id} placeholder="lek-reach" /></label>
        <label>{t("editor_carve_title")}<input type="text" bind:value={draft.title} maxlength="120" /></label>
        {#if "channels" in draft.parts}<label>{t("editor_part_value_manning")}<input type="number" step="any" min={PART_VALUES.manning.min} max={PART_VALUES.manning.max} bind:value={draft.manning} /></label>{/if}
        <label>{t("editor_part_value_dispersion_factor")}<input type="number" step="any" min={PART_VALUES.dispersion_factor.min} max={PART_VALUES.dispersion_factor.max} bind:value={draft.dispersion} placeholder="1" /></label>
        <button onclick={addCarve} disabled={!draftOk}>{t("editor_carve_add")}</button>
        <button onclick={clearDraft}>{t("editor_carve_clear")}</button>
      </div>
      <p class="hint">{t("editor_carve_note")}</p>
    </section>
  {/if}

  {#if releasable.length || breachable.length || runs.length}
    <section class="events card" aria-label={t("editor_events")}>
      {#if releasable.length || breachable.length}
        <h2>{t("editor_events")}</h2>
        <p class="hint">{t("editor_events_hint")}</p>
      {/if}
      {#if releasable.length}
        <details>
          <summary>{t("editor_release")}</summary>
          <div class="form">
            <label>{t("editor_release_reach")}
              <select bind:value={release.reach}>{#each releasable as r}<option value={r.reach}>{blockName(reachBlock.get(r.reach) ?? r.reach)} ({r.gauge})</option>{/each}</select></label>
            <label>{t("editor_release_flow")}<input type="number" min="0" max="20000" step="any" bind:value={release.flow} /></label>
            <label>{t("editor_release_from")}<input type="datetime-local" bind:value={release.from} /></label>
            <label>{t("editor_release_to")}<input type="datetime-local" bind:value={release.to} /></label>
            <button onclick={addRelease} disabled={given(release.flow) === undefined || !release.from}>{t("editor_release_add")}</button>
          </div>
          <p class="hint">{t("editor_release_note")}</p>
        </details>
      {/if}
      {#if breachable.length}
        <details>
          <summary>{t("editor_breach")}</summary>
          <div class="form">
            <label>{t("editor_breach_island")}
              <select bind:value={breach.island}>{#each breachable as i}<option value={i.id}>{i.name}</option>{/each}</select></label>
            <label>{t("editor_breach_at")}<input type="datetime-local" bind:value={breach.at} /></label>
            <label>{t("editor_breach_width")}<input type="number" min="1" step="any" bind:value={breach.width} placeholder={breachIsland?.width_m !== undefined ? String(breachIsland.width_m) : ""} /></label>
            <label>{t("editor_breach_invert")}<input type="number" step="any" bind:value={breach.invert} placeholder={breachIsland?.invert_m !== undefined ? String(breachIsland.invert_m) : ""} /></label>
            <button onclick={addBreach} disabled={!breach.at}>{t("editor_breach_add")}</button>
          </div>
          <p class="hint">{t("editor_breach_note")}</p>
        </details>
      {/if}
      {#if runs.length}
        <h2>{t("editor_runs")}</h2>
        <ul class="runs">
          {#each runs.slice(0, 5) as w (w.id)}
            <li><a href={whatifLink(w.id)}>{w.title || w.id}</a>{#if w.finished}<small>{when(w.finished)}</small>{/if}</li>
          {/each}
        </ul>
      {/if}
    </section>
  {/if}
  </div>

  {#if hoverText}
    <p class="hovering">{hoverText}</p>
  {:else if hover && hover !== selected}
    <p class="hovering">{blockName(hover)}</p>
  {/if}

  {#if block || desc}
    <aside class="drawer" aria-label={desc?.title ?? block?.name ?? block?.id} style:bottom={`${footHeight + 22}px`}>
      <button class="close" onclick={unpick} aria-label={t("editor_close")}>×</button>
      {#if desc}
        <section class="part">
          <p class="kicker">{t(part?.type === "interface" ? "editor_iface_picked" : "editor_part_picked")}</p>
          <h2>{desc.title}</h2>
          <p class="meta">{desc.sub}</p>
          <dl class="rows">
            {#each desc.rows as r}
              <div class:missing={r.missing} class:warn={r.warn}>
                <dt>{r.label}</dt>
                <dd>
                  {#if r.links?.length}{#each r.links as l}<button class="chip" onclick={() => pickPart(l.part)}>{l.text}</button>{/each}{/if}
                  {#if r.value}<span>{r.value}</span>{/if}
                </dd>
              </div>
            {/each}
          </dl>
          {#if here}
            {@const h = here}
            <div class="partedit">
              <h3>{t("editor_part_edit")}</h3>
              <p class="hint">{t(h.network ? "editor_part_edit_hint" : "editor_part_edit_hint_river", { part: partsText(h.parts) })}</p>
              {#each partNames(h.network) as name (name)}
                {@const now = partNow(h.block, h.parts, name)}
                <div class="value" class:changed={now !== null}>
                  <label for={`part-${name}`}>{t(`editor_part_value_${name}`)}</label>
                  <input id={`part-${name}`} type="number" step="any" min={PART_VALUES[name].min} max={PART_VALUES[name].max} value={now ?? ""}
                    placeholder={name === "dispersion_factor" ? "1" : ""} onchange={(e) => setPart(h.block, h.parts, name, (e.target as HTMLInputElement).value)} />
                </div>
              {/each}
              <button class="carvebtn" onclick={() => toDraft(h)}>{t(inDraft(h) ? "editor_carve_take_out" : "editor_carve_put_in")}</button>
            </div>
          {:else}
            <p class="hint">{t("editor_part_readonly")}</p>
          {/if}
        </section>
      {/if}
      {#if block}
        {#if desc}
          <details class="whole">
            <summary>{t("editor_part_block", { name: block.name ?? block.id })}</summary>
            {@render blockBody(block)}
          </details>
        {:else}
          {@render blockBody(block)}
        {/if}
      {/if}
    </aside>
  {/if}

  {#snippet blockBody(block: Block)}
      <h2>{block.name ?? block.id}</h2>
      <p class="meta">{block.type}, {block.dims}D{block.kind ? `, ${block.kind}` : ""}.
        <a href={sourceLink(block.file).href}>{block.file}</a></p>
      {#if block.note}<p class="meta">{block.note}</p>{/if}

      <h3>{t("editor_maths")}</h3>
      <p class="hint">{t("editor_maths_hint")}</p>
      {#each block.laws as row (row.process)}
        {@const opts = choices(blocks!, block, row)}
        {@const now = lawNow(block, row.process, row.name)}
        {@const law = opts.find((o) => o.name === now)}
        <div class="law" class:changed={now !== row.name}>
          <div class="lawhead">
            <span class="process">{row.process}</span>
            {#if opts.length > 1}
              <select value={now} onchange={(e) => setLaw(block, row.process, row.name, (e.target as HTMLSelectElement).value)} aria-label={row.process}>
                {#each opts as o}<option value={o.name}>{o.name}{o.name === row.name ? ` (${t("editor_published")})` : ""}</option>{/each}
              </select>
            {:else}
              <span class="only">{now}</span>
            {/if}
          </div>
          {#if law?.what}<p class="what">{law.what}</p>{/if}
          {#if blocks!.laws[now]?.external}<p class="what">{t("editor_external", { model: blocks!.laws[now].external ?? "" })}</p>{/if}
          {#if law?.refs?.length}
            <p class="src">{#each law.refs as r}<a href={sourceLink(`ref:${r}`).href}>{r}</a>{/each}</p>
          {/if}
          {#if opts.length === 1}<p class="hint">{t("editor_one_law")}</p>{/if}
          {#if now !== row.name}<p class="dep">{t("editor_law_changed", { from: row.name })}</p>{/if}
        </div>
      {/each}

      <h3>{t("editor_settings")}</h3>
      <p class="hint">{t("editor_settings_hint")}</p>
      {#each block.values as v (v.name)}
        {@const k = `${block.id}/value/${v.name}`}
        {@const now = valueNow(block, v)}
        {@const s = shape(v)}
        <div class="value" class:changed={!!edits[k]}>
          <label for={k}>{v.name}{v.unit && v.unit !== "1" ? ` (${v.unit})` : ""}</label>
          {#if v.note}<p class="what">{v.note}</p>{/if}
          {#if s === "number"}
            <input id={k} type="number" step="any" value={now as number} onchange={(e) => setValue(block, v, (e.target as HTMLInputElement).value)} />
          {:else if s === "text"}
            <input id={k} type="text" value={now as string} onchange={(e) => setValue(block, v, (e.target as HTMLInputElement).value)} />
          {:else if s === "bool"}
            <input id={k} type="checkbox" checked={now as boolean} onchange={(e) => setValue(block, v, String((e.target as HTMLInputElement).checked))} />
          {:else}
            {#if v.value === undefined && v.summary}<p class="what">{v.summary}</p>{/if}
            <textarea id={k} rows={Math.min(8, shown(now ?? "").split("\n").length + 1)} placeholder={t("editor_json_placeholder")}
              onchange={(e) => setValue(block, v, (e.target as HTMLTextAreaElement).value)}>{now === undefined ? "" : shown(now)}</textarea>
            {#if jsonProblem[k]}<p class="problem">{jsonProblem[k]}</p>{/if}
          {/if}
          <p class="src">
            {t("editor_source")}
            {#each v.sources as src}{@const l = sourceLink(src)}{#if l.href}<a href={l.href}>{l.label}</a>{:else}<span>{l.label}</span>{/if}{/each}
            {#if v.file}<span class="at">{v.file.split("/").pop()}{v.at ? ` [${v.at}]` : ""}</span>{/if}
          </p>
          {#if edits[k]}<p class="dep">{t("editor_departs")} <button class="link" onclick={() => undo(k)}>{t("editor_undo")}</button></p>{/if}
        </div>
      {/each}

      {#if block.ports.some((p) => p.supplied && Object.keys(p.supplied).length)}
        <h3>{t("editor_boundaries")}</h3>
        <p class="hint">{t("editor_boundaries_hint")}</p>
        {#each block.ports.filter((p) => p.supplied && Object.keys(p.supplied).length) as p (p.id)}
          <div class="port">
            <p class="porthead"><b>{p.id}</b> {p.note ?? p.joins}</p>
            {#each Object.entries(p.supplied!) as [q, src]}
              {@const k = `${block.id}/port/${p.id}/${q}`}
              <div class="supplied" class:changed={!!edits[k]}>
                <label for={k}>{q}</label>
                <input id={k} type="text" value={suppliedNow(block, p.id, q, src)} onchange={(e) => setSupplied(block, p.id, q, src, (e.target as HTMLInputElement).value)} />
              </div>
            {/each}
          </div>
        {/each}
      {/if}
  {/snippet}

  <footer class="bar card" bind:clientHeight={footHeight}>
    <div class="count">
      {#if count}
        <b>{t("editor_count", { n: count })}</b>
        <ul class="edits">
          {#each Object.entries(edits) as [k, e] (k)}
            <li>
              {#if !isScenario(e)}<button class="link" onclick={() => pickBlock(e.block)}>{blockName(e.block)}</button>{:else if e.change === "dam-release"}<button class="link" onclick={() => pickBlock(reachBlock.get(e.reach) ?? e.reach)}>{blockName(reachBlock.get(e.reach) ?? e.reach)}</button>{:else}<b>{islandName(e.island)}</b>{/if}: {editText(e)}
              <button class="x" onclick={() => undo(k)} aria-label={t("editor_undo")}>×</button>
            </li>
          {/each}
        </ul>
      {:else}
        <b>{t("editor_none")}</b>
      {/if}
    </div>
    <div class="save">
      <input type="text" bind:value={title} placeholder={t("editor_title_placeholder")} aria-label={t("editor_title_placeholder")} />
      <button class="go" disabled={!count} onclick={save}>{t("editor_save")}</button>
      <button disabled={!count} onclick={propose}>{t("editor_propose")}</button>
      {#if ownerKey}<button class="send" disabled={!count} onclick={send}>{t("editor_send")}</button>
        <button disabled={!count} onclick={quickLook} title={t("editor_quick_hint")}>{t("editor_quick")}</button>{/if}
      {#if count}<button onclick={() => (edits = {})}>{t("editor_clear")}</button>{/if}
    </div>
    {#if quick}<QuickLook answer={quick} onclose={() => (quick = null)} />{/if}
    {#if job}
      <div class="job" aria-live="polite">
        <p>
          <b>{t("editor_job", { title: job.title, id: job.id })}</b>
          {#if job.status === "queued"}{t("editor_job_queued")}
          {:else if job.status === "running"}{t("editor_job_running", { started: job.started ? when(job.started) : "" })}
          {:else if job.status === "done"}{t("editor_job_done", { min: job.seconds !== undefined ? Math.max(1, Math.round(job.seconds / 60)) : "?" })} <a href={whatifLink(job.id)}>{t("editor_job_open")}</a>
          {:else if job.status === "failed"}{t("editor_job_failed", { error: job.error ?? "" })}
          {:else if job.status === "lost"}{t("editor_job_lost")}
          {:else}{job.status}{/if}
          {#if job.checked && (job.status === "queued" || job.status === "running")}<small>{t("editor_job_checked", { at: job.checked })}</small>{/if}
          <button class="link" onclick={dismissJob}>{t("editor_job_dismiss")}</button>
        </p>
        {#if job.outcomes?.length && job.status !== "queued" && job.status !== "running"}
          <ul class="outcomes">
            {#each job.outcomes as o}<li class:not={!o.made}><b>{o.made ? t("editor_job_made") : t("editor_job_not_made")}</b> {o.edit}{o.how || o.why ? `: ${o.how ?? o.why}` : ""}</li>{/each}
          </ul>
        {/if}
      </div>
    {/if}
    {#if problems.length}
      <div class="problems" role="alert">
        <p>{sending}</p>
        <ul>{#each problems as p}<li>{p}</li>{/each}</ul>
      </div>
    {/if}
    <p class="note">
      {(problems.length ? null : sending) ?? saved ?? (ownerKey ? t("editor_run_note_owner") : t("editor_run_note"))}
      {#if !keyOpen}
        <button class="link" onclick={() => (keyOpen = true)}>{ownerKey ? t("editor_key_change") : t("editor_key_owner")}</button>
      {:else}
        <span class="key">
          <input type="password" bind:value={keyDraft} placeholder={t("editor_key_placeholder")} aria-label={t("editor_key_placeholder")} autocomplete="off" />
          <button onclick={saveKey}>{keyDraft.trim() || !ownerKey ? t("editor_key_keep") : t("editor_key_forget")}</button>
          <button class="link" onclick={() => (keyOpen = false)}>{t("editor_close")}</button>
        </span>
      {/if}
    </p>
  </footer>
</div>
</div>

<style>
  :global(html, body, #app) { margin: 0; height: 100%; font-family: system-ui, sans-serif; color: var(--ink); background: var(--ground); }
  .editor-shell { height: 100%; display: flex; flex-direction: column; }
  .editor-navigation { flex: none; display: flex; flex-wrap: wrap; gap: 0.5rem 1rem; padding: 0.65rem 0.9rem; background: var(--ground); border-bottom: 1px solid var(--dolphin-600); }
  .editor-navigation a { margin: 0; text-decoration: underline; }
  .editor { position: relative; flex: 1; min-height: 0; overflow: hidden; }
  .map { position: absolute; inset: 0; }
  .map.hidden { visibility: hidden; }
  .layout { display: inline-flex; gap: 0; margin: 0.5rem 0 0.2rem; border: 1px solid var(--dolphin-500); border-radius: 6px; overflow: hidden; }
  .layout button { font: inherit; font-size: 0.8rem; background: transparent; color: var(--ink); border: 0; padding: 0.25rem 0.7rem; cursor: pointer; }
  .layout button.on { background: var(--chosen); }
  .key { display: inline-flex; gap: 0.4rem; align-items: center; margin-left: 0.6rem; }
  .events { align-self: flex-start; width: 17rem; box-sizing: border-box; flex: 0 1 auto; min-height: 0; overflow-y: auto; overflow-x: hidden; }
  .events h2 { font-size: 0.8rem; font-weight: 600; color: var(--ink-muted); margin: 0.2rem 0 0.3rem; }
  .events details { margin: 0.35rem 0; }
  .events summary { cursor: pointer; font-size: 0.85rem; }
  .events .form { display: grid; gap: 0.35rem; margin: 0.45rem 0 0.2rem; font-size: 0.8rem; }
  .events .form label { display: grid; gap: 0.15rem; }
  .events .form input, .events .form select { width: 100%; min-width: 0; box-sizing: border-box; font: inherit; background: var(--ground); color: var(--ink); border: 1px solid var(--dolphin-500); border-radius: 4px; padding: 0.2rem 0.35rem; }
  .events .form button { justify-self: start; }
  .runs { list-style: none; padding: 0; margin: 0.3rem 0 0; font-size: 0.8rem; }
  .runs li { display: flex; gap: 0.5rem; align-items: baseline; padding: 0.12rem 0; }
  .runs small { color: var(--ink-muted, inherit); opacity: 0.7; }
  .job { font-size: 0.82rem; margin: 0.3rem 0; }
  .job p { margin: 0; }
  .job small { opacity: 0.7; margin-left: 0.4rem; }
  .outcomes, .problems ul { margin: 0.25rem 0 0.3rem; padding-left: 1.1rem; font-size: 0.8rem; }
  .outcomes li.not b { color: #fa742a; }
  .problems { font-size: 0.82rem; margin: 0.3rem 0; }
  .problems p { margin: 0; }
  .problems ul { color: #fa742a; }
  .key input { width: 14rem; font: inherit; font-size: 0.8rem; background: var(--dolphin-600); color: var(--ink); border: 1px solid var(--dolphin-500); border-radius: 4px; padding: 0.2rem 0.4rem; }
  button.send { border-color: var(--cadmium-signal); }
  .card { background: var(--ground-veil); border: 1px solid var(--dolphin-600); border-radius: 8px; padding: 0.7rem 0.9rem; }
  .left { position: absolute; top: 12px; left: 12px; bottom: 130px; width: 22rem; display: flex; flex-direction: column; gap: 10px; pointer-events: none; }
  .left > * { pointer-events: auto; }
  h1 { font-size: 1.15rem; margin: 0 0 0.3rem; }
  header p { margin: 0 0 0.5rem; font-size: 0.82rem; line-height: 1.4; color: var(--ink-muted); }
  nav a { color: var(--link-on-dark); font-size: 0.82rem; margin-right: 0.8rem; text-decoration: none; }
  nav a.on { color: var(--ink); border-bottom: 2px solid var(--phosphor-gridline); }
  nav a:hover { text-decoration: underline; }
  .release { --version-link: var(--link-on-dark); font-size: 0.78rem !important; margin: 0.4rem 0 0 !important; }
  .problem { color: var(--warn-on-dark) !important; }
  .list { min-height: min(9rem, 100%); flex: 0 1 auto; overflow-y: auto; align-self: flex-start; max-width: 17rem; }
  .list h2, .drawer h3 { font-size: 0.8rem; font-weight: 600; color: var(--ink-muted); margin: 0 0 0.4rem; }
  .list ul { list-style: none; margin: 0; padding: 0; }
  .list button { width: 100%; text-align: left; font: inherit; font-size: 0.82rem; color: var(--ink); background: transparent; border: 0; border-left: 3px solid transparent; padding: 0.25rem 0.5rem; cursor: pointer; display: flex; justify-content: space-between; gap: 0.5rem; }
  .list button small { color: var(--ink-muted); font-size: 0.72rem; white-space: nowrap; }
  .list button:hover, .list button.hover { background: var(--dolphin-600); }
  .list button.on { border-left-color: var(--reticle-glow); background: rgba(151, 199, 152, 0.12); }
  .list button.edited { border-left-color: var(--cadmium-signal-light); }
  .hovering { position: absolute; left: 50%; top: 14px; transform: translateX(-50%); background: var(--ground-veil); padding: 0.3rem 0.7rem; border-radius: 6px; font-size: 0.85rem; margin: 0; pointer-events: none; }
  .drawer { position: absolute; top: 12px; right: 12px; width: min(27rem, calc(100% - 24px)); overflow-y: auto; background: var(--ground-veil-strong); border: 1px solid var(--dolphin-600); border-radius: 8px; padding: 0.9rem 1rem 1.2rem; }
  .drawer h2 { font-size: 1.1rem; margin: 0 2rem 0.3rem 0; }
  .drawer h3 { margin-top: 1.3rem; }
  .close { position: absolute; top: 0.5rem; right: 0.6rem; font-size: 1.3rem; background: none; border: 0; color: var(--ink-muted); cursor: pointer; }
  .meta { font-size: 0.78rem; color: var(--ink-muted); margin: 0 0 0.3rem; overflow-wrap: anywhere; }
  .meta a, .src a, .job a, .runs a { color: var(--link-on-dark); }
  .hint { font-size: 0.76rem; color: var(--ink-muted); margin: 0 0 0.5rem; line-height: 1.4; }
  .law, .value, .supplied { border-left: 3px solid var(--dolphin-600); padding: 0.35rem 0 0.35rem 0.6rem; margin: 0 0 0.5rem; }
  .law.changed, .value.changed, .supplied.changed { border-left-color: var(--cadmium-signal-light); }
  .lawhead { display: flex; align-items: center; gap: 0.6rem; flex-wrap: wrap; }
  .process { font-weight: 600; font-size: 0.86rem; min-width: 6rem; }
  .only { font-size: 0.84rem; }
  select, input[type="text"], input[type="number"], textarea { font: inherit; font-size: 0.82rem; background: var(--dolphin-600); color: var(--ink); border: 1px solid var(--dolphin-500); border-radius: 4px; padding: 0.25rem 0.4rem; max-width: 100%; box-sizing: border-box; }
  input[type="text"], input[type="number"], textarea { width: 100%; }
  textarea { font-family: ui-monospace, monospace; font-size: 0.74rem; resize: vertical; }
  label { display: block; font-weight: 600; font-size: 0.84rem; margin-bottom: 0.2rem; }
  .what { font-size: 0.78rem; color: var(--ink-muted); margin: 0.2rem 0 0.3rem; line-height: 1.4; }
  .src { font-size: 0.74rem; color: var(--ink-muted); margin: 0.3rem 0 0; display: flex; flex-wrap: wrap; gap: 0.2rem 0.6rem; }
  .src .at { color: var(--dolphin-400); }
  .dep { font-size: 0.76rem; color: var(--cadmium-signal-light); margin: 0.3rem 0 0; }
  .port { margin: 0 0 0.8rem; }
  .porthead { font-size: 0.78rem; color: var(--ink-muted); margin: 0 0 0.3rem; }
  .porthead b { color: var(--ink); }
  .supplied { display: grid; grid-template-columns: 7rem 1fr; align-items: center; gap: 0.5rem; }
  .supplied label { margin: 0; font-weight: 500; }
  .bar { position: absolute; left: 12px; right: 12px; bottom: 12px; display: grid; grid-template-columns: 1fr auto; gap: 0.3rem 1.2rem; align-items: start; }
  .count { font-size: 0.85rem; max-height: 4.6rem; overflow-y: auto; }
  .edits { list-style: none; margin: 0.2rem 0 0; padding: 0; font-size: 0.78rem; color: var(--ink-muted); }
  .save { display: flex; gap: 0.5rem; align-items: center; }
  .save input { width: 16rem; }
  button.go, .save button { font: inherit; font-size: 0.85rem; background: var(--control); color: var(--ink); border: 1px solid var(--control-edge); border-radius: 6px; padding: 0.35rem 0.9rem; cursor: pointer; }
  button.go { background: var(--chosen); border-color: var(--chosen-edge); }
  button:disabled { opacity: 0.45; cursor: default; }
  .note { grid-column: 1 / -1; margin: 0; font-size: 0.76rem; color: var(--ink-muted); }
  .link { font: inherit; background: none; border: 0; padding: 0; color: var(--link-on-dark); cursor: pointer; text-decoration: underline; }
  .x { background: none; border: 0; color: var(--ink-muted); cursor: pointer; }
  button:focus-visible, a:focus-visible, select:focus-visible, input:focus-visible, textarea:focus-visible { outline: 2px solid var(--chosen-edge); outline-offset: 1px; }
  .search { position: relative; margin: 0.45rem 0 0.2rem; }
  .search input { width: 100%; box-sizing: border-box; font: inherit; font-size: 0.84rem; background: var(--dolphin-600); color: var(--ink); border: 1px solid var(--dolphin-500); border-radius: 6px; padding: 0.3rem 0.5rem; }
  .found { position: absolute; z-index: 3; left: 0; right: 0; top: calc(100% + 2px); list-style: none; margin: 0; padding: 0.2rem 0; background: var(--ground); border: 1px solid var(--dolphin-500); border-radius: 6px; max-height: 18rem; overflow-y: auto; }
  .found button { width: 100%; text-align: left; font: inherit; font-size: 0.82rem; color: var(--ink); background: transparent; border: 0; padding: 0.3rem 0.6rem; cursor: pointer; display: flex; justify-content: space-between; gap: 0.6rem; }
  .found button small { color: var(--ink-muted); font-size: 0.72rem; text-align: right; }
  .found button.on { background: var(--dolphin-600); }
  .hint.none { margin: 0.3rem 0 0; }
  .unjoined { color: var(--warn-on-dark) !important; font-size: 0.78rem !important; margin: 0.4rem 0 0 !important; }
  .unjoined .link { color: var(--warn-on-dark); }
  .list h2.ifaces { margin-top: 0.8rem; }
  .list button.flag { color: var(--warn-on-dark); }
  .part { border-bottom: 1px solid var(--dolphin-600); padding-bottom: 0.6rem; margin-bottom: 0.6rem; }
  .kicker { font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--reticle-glow); margin: 0 0 0.2rem; }
  .rows { margin: 0.5rem 0; display: grid; gap: 0.15rem; }
  .rows > div { display: grid; grid-template-columns: 9.5rem 1fr; gap: 0.6rem; font-size: 0.8rem; padding: 0.22rem 0; border-top: 1px solid rgba(53, 64, 71, 0.6); }
  .rows dt { color: var(--ink-muted); }
  .rows dd { margin: 0; overflow-wrap: anywhere; line-height: 1.4; }
  .rows .missing dd { color: var(--dolphin-400); font-style: italic; }
  .rows .warn dd { color: var(--warn-on-dark); }
  .chip { font: inherit; font-size: 0.76rem; background: var(--dolphin-600); color: var(--link-on-dark); border: 1px solid var(--dolphin-500); border-radius: 4px; padding: 0 0.35rem; margin: 0 0.3rem 0.2rem 0; cursor: pointer; }
  .whole > summary { cursor: pointer; font-size: 0.86rem; color: var(--ink-muted); margin: 0.2rem 0 0.6rem; }
  @media (max-width: 760px) {
    .list { display: none; }
    .bar { grid-template-columns: 1fr; }
    .drawer { top: auto; max-height: 45%; box-sizing: border-box; background: var(--ground); }
    .save { flex-wrap: wrap; }
    .rows > div { grid-template-columns: 7.5rem 1fr; }
    .left { width: calc(100% - 24px); }
    header p:not(.problem):not(.unjoined) { display: none; }
  }
</style>
