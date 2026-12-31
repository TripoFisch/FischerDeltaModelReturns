<script lang="ts">
  // The page: map, timeline and controls. Display only: every number shown
  // comes from the compute engine through the interface (specification 4.2).
  import { onDestroy, onMount } from "svelte";
  import type { Map } from "maplibre-gl";
  import { connect } from "../compute-interface/connect";
  import type { BackSource, BackTrace, Frame, Layer, MassBalance, Phases, Ready, SubstanceFrame, Words } from "../compute-interface/messages";
  import { BACK_SOURCE, BACK_WATER, isBoundary, junctionName, showBacktrace } from "./backtrace";
  import text from "../../../text/en.json";
  import type { Catchment, TimeScaleMaps, FloodFile, FloodGauge, FloodLand, Handoff, Index, LineGeometry, MeshGeometry, NetworkGeometry, UnmodelledWater, WhatIfAbout } from "../compute-interface/format";
  import { Reach, linePart } from "./reach";
  import { addMesh, addPoolWater, addUnmodelledWater, addUnmodelledConnections, showCatchment, showTimeScales, showUnmodelledWater, type TimeScaleField, BASE, createMap, drawFrame, keepPopupsClear, PLAIN, setFlavor, setWaterFillOpacity, widenView, type Flavor } from "./map";
  import { ParticleCanvas } from "./particleCanvas";
  import { DisplayWater } from "./displayWater";
  import { mappedBanks } from "./mappedBanks";
  import { interfaceGaps, type InterfaceGap } from "./interfaceSupport";
  import { addSeabed, depthAt, MODEL_BED_COLOUR, restyleSeabed, seabedLegend, showSeabed, type DepthHere, type SeabedInfo, type SeabedPart } from "./seabed";
  import { addCharts, chartParts, restyleCharts, showCharts, type ChartCell, type ChartPart, type Charts } from "./charts";
  import { MeshPlace } from "./mesh";
  import { FLOOD_SHORE, legend } from "./layers";
  import { forecastStatus } from "./forecastStatus";
  import { tidalInputs } from "./tidalNotice";
  import { availableAt, tidalWindow, type TidalWindow } from "../compute-interface/tidal";
  import { regionWord } from "./regionText";
  import { NetworkPlace, ownPart } from "./network";
  import { FloodLayer, LAND as FLOOD_LAND, type ChannelLine } from "./flood";
  import { addOverlays, drawIsohaline, isohalineAt, showOverlay, STRUCTURE_COLOUR, type Overlays, type Station, type Structure } from "./overlays";
  import Version from "./Version.svelte";
  import WhatIfMenu from "./WhatIfMenu.svelte";
  import { deltaQuality, solverOnly, mapFolder, requireSolver, chooseVersion, ownLayers, versionFolder, versionKey, type ModelVersionEntry, type Versions } from "./versions";
  import { certaintyTrack, SPEEDS } from "./timeline";
  import { FramePainter } from "./framePainter";

  const params = new URLSearchParams(location.search);
  // A direct map link may omit the query. The build supplies the same region
  // ID used in the page's heading and links, including the Bay route alias.
  const region = params.get("region") || document.querySelector<HTMLMetaElement>('meta[name="fdmr-region"]')?.content || "sf-bay-delta";
  // A what-if's own file set (#130), from ?whatif=<id>: beside the live forecast, read the same way.
  const whatifId = /^[0-9]{8}T[0-9]{4}Z-[0-9a-f]{6}$/.test(params.get("whatif") ?? "") ? params.get("whatif") : null;
  // Absolute, because the compute engine's worker resolves URLs from its own script's folder.
  const cycleRoot = new URL(whatifId ? `data/${region}/whatif/${whatifId}/current` : `data/${region}/${mapFolder(region)}`, location.href).href;
  /** The folder of the model version shown (#172): the cycle's own for its default, else versions/<id>/ in it. Set once its index is read. */
  let cycle = cycleRoot;
  /** The model versions this cycle publishes, the one shown, and one asked for that it does not publish (versions.ts). */
  let versions = $state<Versions | null>(null);
  let versionShown = $state<ModelVersionEntry | null>(null);
  let versionMissing = $state<string | null>(null);
  /** Show another model version: remembered for the region, and the page opened again on it. */
  function setVersion(id: string) {
    keep(versionKey(region), id);
    const q = new URLSearchParams(location.search);
    if (q.has("version")) {
      q.delete("version");
      location.search = q.toString();
    } else location.reload();
  }
  let whatif = $state<WhatIfAbout | null>(null);
  /** The release and build that made this cycle (index.json, #171). */
  let releaseName = $state<string | null>(null);
  let issueNote = $state("");
  let tidal = $state.raw<TidalWindow | null>(null);
  let tideInputs = $state("");
  let tideFields = $state.raw<string[]>([]);
  let tideSeen = $state<number | null>(null);
  let qualityNote = $state("");
  let modelVersion = $state<Index["model_version"] | null>(null);
  let displayWater: DisplayWater | undefined;
  let waterSupportState = $state<"loading" | "ready" | "unavailable" | null>(null);
  let supportMismatch = $state(false);
  let wetGround = $state(0);
  let missingInterfaces = $state<InterfaceGap[]>([]);
  const FLOW_PARTICLES = 900;
  const NOW_SPEEDUP = 900; // in "Now", 1 s on screen shows 15 min of the water's motion

  let mapEl: HTMLDivElement;
  let map: Map;
  let particleCanvas: ParticleCanvas | undefined;
  let reach: Reach;
  const engine = connect();

  let ready = $state<Ready | null>(null);
  let error = $state<string | null>(null);
  type Mode = "now" | "past" | "next";
  let mode = $state<Mode>("now");
  let words = $state<Words>("model_history");
  let playing = $state(false);
  let hoursPerSecond = $state(2);
  let t = $state(0);
  let balance = $state<MassBalance | null>(null);
  let fickianM = $state<number | null>(null);
  const LAYERS: Layer[] = ["plain", "contaminant", "speed", "temperature", "salinity", "mixing", "sediment", "level", "depth"];
  let layer = $state<Layer>("plain");
  const key = (k: string) => (text as Record<string, string>)[k] ?? k;
  /** A control's tooltip by its key, or none where the text has none. */
  const tip = (k: string): string | undefined => (text as Record<string, string>)[k];
  function setLayer(l: Layer) {
    layer = l;
    engine.send({ type: "layer", layer: l });
  }
  /** The depth layer shown where a mesh publishes layers (index into ready.depthLayers), or null for the depth mean. */
  let depth = $state<number | null>(null);
  function setDepth(d: number | null) {
    depth = d;
    engine.send({ type: "depth", depth: d });
  }
  /** The Bay's currents the flow particles move in (#111): 1 the depth mean, 2 the surface, 3 near the bed. */
  let currents = $state(1);
  function setCurrents(v: number) {
    currents = v;
    engine.send({ type: "view", view: v });
  }
  /** Where the flood's water came from (#110): the mesh, its catchment, and the lag shown (h), or null when hidden. */
  let catchment = $state<{ g: MeshGeometry; c: Catchment } | null>(null);
  let catchmentLag = $state<number | null>(null);
  const catchmentNote = $derived(
    catchment && catchmentLag !== null
      ? text.catchment_note.replace("{floods}", String(catchment.c.floods)).replace("{beyond}", String(Math.round(100 * (catchment.c.beyond_open_sea?.[String(catchmentLag)] ?? 0))))
      : null,
  );
  /** Residence and exposure times by tide, as maps (#197): each reach's that publishes them, and the one shown ("tide:field"), or "" for none. */
  let timeScaleMaps = $state<{ reach: string; m: TimeScaleMaps }[]>([]);
  let timeScaleShown = $state("");
  const timeScaleTides = $derived([...new Set(timeScaleMaps.flatMap((x) => x.m.tides.map((t) => t.tide)))]);
  const timeScaleFields: TimeScaleField[] = ["exposure", "residence", "return"];
  const timeScaleNote = $derived.by(() => {
    const [tide, field] = timeScaleShown.split(":");
    if (!tide) return null;
    const runs = timeScaleMaps
      .map((x) => ({ reach: x.reach, t: x.m.tides.find((y) => y.tide === tide) }))
      .filter((x) => x.t)
      .map((x) => text.timescales_map_run.replace("{reach}", reachName(x.reach)).replace("{when}", (x.t?.release ?? "").replace("T", " ").replace("Z", " UTC")).replace("{days}", String(x.t?.run_days)))
      .join("; ");
    return key(`timescales_map_note_${field}`).replace("{tide}", key(`timescales_map_tide_${tide}`)).replace("{runs}", runs);
  });
  function addTimeScales(reach: string, m: TimeScaleMaps | null | undefined) {
    if (m?.tides?.length) timeScaleMaps = [...timeScaleMaps.filter((x) => x.reach !== reach), { reach, m }];
  }
  function setTimeScales(v: string) {
    timeScaleShown = v;
    const [tide, field] = v.split(":");
    if (map) showTimeScales(map, timeScaleMaps.map((x) => x.m), tide || null, (field || "exposure") as TimeScaleField);
  }
  function setCatchmentLag(lag: number | null) {
    catchmentLag = lag;
    if (map && catchment) showCatchment(map, catchment.g, catchment.c, lag);
  }
  /** Places to start a spill at sea (#114), from the cycle's spills.json. */
  let spillSites = $state<{ name: string; lon: number; lat: number; source: string }[]>([]);
  function placeAtSite(i: number) {
    const s = spillSites[i];
    siteNote = null;
    if (!s) return;
    for (const m of meshes) {
      const at = m.locate(s.lon, s.lat);
      if (at) {
        draft = { x: 0, lon: s.lon, lat: s.lat, mesh: { id: m.id, ...at } };
        placing = false;
        return;
      }
    }
    siteNote = meshesLoaded < meshesWanted ? text.spill_site_loading : text.spill_site_off_note;
  }
  /** The mesh reaches loaded so far, of those the cycle has: a sea site no mesh holds is beyond this cycle's water. */
  let networksLoaded = $state(0);
  let meshesLoaded = $state(0);
  let meshesWanted = $state(0);
  let siteNote = $state<string | null>(null);
  const siteOff = $derived.by(() => {
    if (meshesLoaded < meshesWanted) return spillSites.map(() => false);
    return spillSites.map((s) => !meshes.some((m) => m.locate(s.lon, s.lat)));
  });
  /** The release run again from each quarter of a tide (#114), once asked for. */
  let phases = $state<Phases | null>(null);
  let phasesRunning = $state(false);
  function comparePhases() {
    phasesRunning = true;
    phases = null;
    engine.send({ type: "phases", hours: 48 });
  }
  $effect(() => {
    if (phases) phasesRunning = false;
  });
  /** Where did this come from? (#196): picking the place, the trace once it is back, and the lag shown. */
  let tracing = $state(false);
  let traceBusy = $state(false);
  let traceNote = $state<string | null>(null);
  let backtrace = $state.raw<BackTrace | null>(null);
  let backFrom = $state<{ lon: number; lat: number } | null>(null);
  let backLag = $state(0);
  /** How far back a trace goes, days: the issue's two weeks, or as far as the published flows go. */
  const TRACE_DAYS = 14;
  function startTracing() {
    closeTrace(); // the last trace's water off the map
    playing = false;
    tracing = true;
    placing = false;
    if (narrow && menuOpen) setMenu(false, false);
  }
  function traceFrom(at: { lon: number; lat: number; network?: { id: string; element: number; fraction: number }; mesh?: { id: string; triangle: number; w1: number; w2: number } }) {
    tracing = false;
    traceBusy = true;
    backtrace = null;
    backFrom = { lon: at.lon, lat: at.lat };
    engine.send({ type: "backtrace", t, days: TRACE_DAYS, network: at.network ? { ...at.network } : undefined, mesh: at.mesh ? { ...at.mesh } : undefined });
  }
  function closeTrace() {
    backtrace = null;
    backFrom = null;
    tracing = false;
    traceNote = null;
    if (map) showBacktrace(map, null, null, nets, meshes, sourceWords);
  }
  function showLag(i: number) {
    backLag = i;
    if (map && backtrace) showBacktrace(map, backtrace.lags[i] ?? null, backFrom ? [backFrom.lon, backFrom.lat] : null, nets, meshes, sourceWords);
  }
  const reachName = (id: string) => regionWord(region, `reach_${id}`) ?? id;
  /** An area of a trace in words: a bay, inside the mouth, a mesh outside it, a reach. */
  function backArea(a: BackTrace["lags"][number]["areas"][number]["area"]): string {
    if (a.bay) return text.timescales_area_bay.replace("{bay}", a.bay);
    if (a.mouth) return text.timescales_area_mouth.replace("{mouth}", a.mouth);
    if (a.outside) return text.back_area_outside.replace("{reach}", reachName(a.reach ?? "")).replace("{mouth}", a.outside);
    return text.back_area_reach.replace("{reach}", reachName(a.reach ?? ""));
  }
  /** A source in words: a river by its reach, a junction by its name, the sea. */
  function sourceWords(s: BackSource): string {
    if (s.kind === "sea") return nets.some((n) => n.id === s.reach) ? text.back_source_sea_network.replace("{reach}", reachName(s.reach)) : text.back_source_sea;
    if (s.river) return text.back_source_river.replace("{river}", reachName(s.river));
    if (s.pool) return text.back_source_pool.replace("{pool}", s.pool);
    const name = junctionName(s, nets) ?? text.back_source_junction.replace("{id}", String(s.node));
    return (isBoundary(s, nets) ? text.back_source_boundary : text.back_source_land).replace("{where}", name).replace("{reach}", reachName(s.reach));
  }
  const pct = (x: number) => (x > 0 && x < 0.001 ? "<0.1%" : `${(100 * x).toFixed(x < 0.1 ? 1 : 0)}%`);
  const ago = (h: number) => (h < 48 ? text.back_hours_ago.replace("{h}", h.toFixed(0)) : text.back_days_ago.replace("{d}", (h / 24).toFixed(1)));
  /** What a release does in the water (#111): 0 as its substance does, 1 dissolves, 2 floats, 3 sinks. */
  let behaves = $state(0);
  // Phones get the depth mean only (decided 27 Nov 2026, #111): the views' files are too heavy there.
  const phone = typeof matchMedia !== "undefined" && matchMedia("(max-width: 700px), (pointer: coarse)").matches;
  // The display menu (#176): a drawer at the side, a sheet from the foot on a
  // narrow screen. Open or hidden is kept between visits, as is each group's
  // folding; at first it is open where there is room for it.
  const MENU_KEY = "fdmr-menu-open";
  const HEADER_KEY = "fdmr-header-open";
  const GROUPS_KEY = "fdmr-menu-groups";
  const narrow = typeof matchMedia !== "undefined" && matchMedia("(max-width: 700px)").matches;
  function stored(k: string): string | null {
    try {
      return localStorage.getItem(k);
    } catch {
      return null;
    }
  }
  function keep(k: string, v: string) {
    try {
      localStorage.setItem(k, v);
    } catch {
      // a browser that keeps nothing still shows the menu
    }
  }
  let menuOpen = $state(stored(MENU_KEY) === null ? !narrow : stored(MENU_KEY) === "1");
  let headerOpen = $state(stored(HEADER_KEY) === null ? !narrow : stored(HEADER_KEY) === "1");
  function setHeader(open: boolean) {
    headerOpen = open;
    keep(HEADER_KEY, open ? "1" : "0");
  }
  let menuButton = $state<HTMLButtonElement | null>(null);
  function setMenu(open: boolean, remember = true) {
    menuOpen = open;
    if (remember) keep(MENU_KEY, open ? "1" : "0");
  }
  type Group = "pollutant" | "model" | "whatifs" | "water" | "show" | "seabed" | "charts" | "style";
  const groupOpen = $state<Record<Group, boolean>>({ pollutant: true, model: true, whatifs: false, water: true, show: true, seabed: true, charts: false, style: false });
  try {
    Object.assign(groupOpen, JSON.parse(stored(GROUPS_KEY) ?? "{}"));
  } catch {
    // an unreadable record leaves the groups as they start
  }
  function setGroup(g: Group, open: boolean) {
    groupOpen[g] = open;
    keep(GROUPS_KEY, JSON.stringify(groupOpen));
  }
  /** The help page (a key to every setting), at one setting's entry. */
  const helpPage = (entry = "") => `help/?region=${encodeURIComponent(region)}${entry ? `#${entry}` : ""}`;
  /** The "i" opened, by its id: a note shown in place of a paragraph. */
  let openInfo = $state<string | null>(null);
  function onKey(e: KeyboardEvent) {
    if (e.key !== "Escape" || e.defaultPrevented) return;
    if (openInfo) {
      openInfo = null;
    } else if (menuOpen) {
      setMenu(false);
      menuButton?.focus();
    }
  }
  /** Start placing a release; on a narrow screen the sheet steps aside for the map, without being remembered. */
  function startPlacing() {
    if (tracing) closeTrace();
    placing = true;
    siteNote = null;
    if (narrow && menuOpen) setMenu(false, false);
  }
  /** The time strip's height and the whole foot's (with a release being placed), px: the menu and the map's own controls keep clear of them. */
  let stripH = $state(0);
  let dockH = $state(0);
  let overlays = $state<Overlays | null>(null);
  let showX2 = $state(false);
  let showStations = $state(false);
  let showStructures = $state(false);
  let showLandmarks = $state(true); // on at first: they say where things are
  let hasUnmodelled = $state(false);
  let showUnmodelled = $state(false);
  function toggleUnmodelled(on: boolean) {
    showUnmodelled = on;
    if (map) showUnmodelledWater(map, on);
  }
  const x2 = $derived(overlays?.isohalines.find((h) => h.id === "x2") ?? null);
  const x2Now = $derived(x2 ? isohalineAt(x2, t) : null);
  const x2Label = (km: number) => `X2 · ${km.toFixed(1)} km`;
  /** How X2 matched the stations' over the past days, for its "i". */
  const x2Check = $derived.by(() => {
    const c = x2?.check;
    if (c?.mean_difference_km == null) return null;
    const days = c.days.filter((d) => d.km !== null && d.model_km != null).length;
    return text.x2_check.replace("{mean}", Math.abs(c.mean_difference_km).toFixed(1)).replace("{largest}", (c.largest_difference_km ?? 0).toFixed(1)).replace("{days}", String(days));
  });
  function toggle(kind: "x2" | "stations" | "structures" | "landmarks", on: boolean) {
    if (kind === "x2") showX2 = on;
    else if (kind === "stations") showStations = on;
    else if (kind === "structures") showStructures = on;
    else showLandmarks = on;
    if (map) showOverlay(map, kind, on);
    if (kind === "x2" && on && map && x2) drawIsohaline(map, x2, t, x2Label);
  }
  const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
  const UNIT: Record<string, string> = { degC: "°C", "uS/cm": "µS/cm", "mg/L": "mg/L", NTU: "NTU", FNU: "FNU", "m3/s": "m³/s", psu: "psu", "m/s": "m/s" };
  const n0 = (x: number) => Math.round(x).toLocaleString("en-US");
  /** A flow in m³/s, with cubic feet per second beside it, as the agencies report it. */
  const flow = (q: number) => `<b>${n0(q)}</b> m³/s (${n0(q / 0.028316846592)} cfs)`;
  /** Water held, in million m³, with thousand acre-feet beside it. */
  const held = (v: number) => `<b>${n0(v / 1e6)}</b> million m³ (${n0(v / 1233.48184 / 1000)} thousand acre-feet)`;
  const day = (s: number) => new Date(s * 1000).toLocaleDateString(undefined, { month: "short", day: "numeric", timeZone: ready?.timezone ?? "UTC" });
  /** A dam's, pumping plant's or gate's popup: what it releases, pumps or lets through, and a gate's position. */
  function describeStructure(s: Structure): string {
    const rows = Object.entries(s.readings).map(([p, r]) => {
      const unit = overlays!.units[p];
      const v = unit === "m3/s" ? flow(r.v) : unit === "m3" ? held(r.v) : `<b>${r.v}</b> ${unit ?? ""}`;
      const age = s.daily ? text.structure_daily.replace("{day}", day(r.t)) : `${Math.max(0, Math.round((Date.now() / 1000 - r.t) / 3600))} h`;
      return `<tr><td>${esc(key(`reading_${p}`))}</td><td>${v}</td><td class="age">${age}</td></tr>`;
    });
    let state = "";
    if (s.state) {
      state = `<p class="state"><b>${s.state.open ? text.gate_open : text.gate_closed}</b> · ${text.gate_from_flow}${s.state.changed_at ? ` · ${text.gate_since} ${fmt(s.state.changed_at)}` : ""}</p>`;
    }
    const note = s.model_note ? `<p>${esc(key(`model_note_${s.model_note}`))}</p>` : "";
    return `<div class="station"><b>${esc(s.name)}</b> <span class="site">${esc(s.site)}</span>${state}<table>${rows.join("") || `<tr><td>${text.station_no_readings}</td></tr>`}</table>${note}<p>${s.estimate ? text.virtual_source : text.structure_source}</p></div>`;
  }
  /** A station's popup: each reading, the model's value beside it where it has one, and how old it is. */
  function describe(s: Station): string {
    const rows = Object.entries(s.readings).map(([p, r]) => {
      const u = UNIT[overlays!.units[p]] ?? overlays!.units[p] ?? "";
      const v = (x: number) => (Math.abs(x) >= 100 ? x.toFixed(0) : x.toPrecision(3));
      const model = r.model !== undefined ? ` <span class="model">${text.station_model} ${v(r.model)}</span>` : "";
      const age = Math.max(0, Math.round((Date.now() / 1000 - r.t) / 3600));
      return `<tr><td>${esc(key(`reading_${p}`))}</td><td><b>${v(r.v)}</b> ${u}${model}</td><td class="age">${age < 1 ? text.station_just_now : `${age} h`}</td></tr>`;
    });
    const src = key(`source_${s.source}`);  // the station's own source, as published (#66, #89)
    const model = s.model_reach ? (key(`model_${s.model_reach}`) !== `model_${s.model_reach}` ? key(`model_${s.model_reach}`) : text.model_river) : text.station_no_model;
    return `<div class="station"><b>${esc(s.name)}</b> <span class="site">${esc(s.site)}</span><table>${rows.join("") || `<tr><td>${text.station_no_readings}</td></tr>`}</table><p>${text.station_measured}: ${esc(src)}. ${text.station_modelled}: ${esc(model)}.</p></div>`;
  }
  // Flood stages (flood.json, #48): channel guides by category, gauges and land lower than water.
  let floodFile = $state<FloodFile | null>(null);
  let floodLayer: FloodLayer | null = null;
  let showFlood = $state(true);
  let landNow = $state(0);
  const banks = new globalThis.Map<string, ChannelLine>();
  /** A reach's mapped channel guides: drawing only, not surveyed banks. */
  function addBanks(id: string, bank: ChannelLine) {
    banks.set(id, bank);
    floodLayer?.addReach(id, bank);
  }
  // Keep every mapped bend. Offset samples of nominal channel width made
  // invented banks that cut across land, crossed one another and missed bends.
  const riverBank = (r: Reach): ChannelLine => (k) => linePart(r.geometry.lines[k] ?? []);
  const networkBank = (n: NetworkPlace): ChannelLine => (k) => {
    if (n.hidden.has(k) || k >= n.channels) return null;
    const [a, b] = ownPart(n.cut.get(k));
    return linePart(n.geometry.lines[k], a, b);
  };
  function loadLand() {
    const f = floodFile;
    if (!f || !floodLayer?.hasLand || !f.land) return;
    const file = f.land.file;
    f.land = { ...f.land, file: "" }; // fetched once
    if (file) fetch(`${cycle}/${file}`).then((r) => r.json()).then((l: FloodLand) => floodLayer?.setLand(l)).catch((e) => console.warn("flood land not shown:", e));
  }
  // The basemap's style, kept between visits.
  let flavor = $state<Flavor>(localStorage.getItem("fdmr-map-style") === "light" ? "light" : "dark");
  function setStyle(f: Flavor) {
    flavor = f;
    localStorage.setItem("fdmr-map-style", f);
    particleCanvas?.setPlainColor(PLAIN[f]);
    if (!map) return;
    setFlavor(map, region, f);
    map.once("style.load", () => {
      restyleSeabed(map, f);
      restyleCharts(map, f);
      const faint = seabed !== null && (seabedOn.relief || seabedOn.shade || seabedOn.isobaths);
      setWaterFillOpacity(map, faint ? 0.12 : 0.45);
    });
  }
  // The seabed (#107): its parts, each a toggle, and the depth where the pointer is.
  // Subsurface topology shading and depth contour markings start on so channels and shoals show beneath the flows.
  const SEABED_KEY = "fdmr-seabed-on";
  let seabed = $state<SeabedInfo | null>(null);
  const seabedOn = $state<Record<SeabedPart, boolean>>({ relief: false, shade: true, isobaths: true, model_bed: false });
  try {
    const savedSeabed = JSON.parse(stored(SEABED_KEY) ?? "null");
    if (savedSeabed && typeof savedSeabed === "object") {
      for (const k of ["relief", "shade", "isobaths", "model_bed"] as SeabedPart[]) {
        if (typeof savedSeabed[k] === "boolean") seabedOn[k] = savedSeabed[k];
      }
    }
  } catch {
    // an unreadable record keeps the default shading and depth contours
  }
  let depthHere = $state<DepthHere | null | undefined>(undefined);
  function toggleSeabed(part: SeabedPart, on: boolean, remember = true) {
    seabedOn[part] = on;
    if (remember) keep(SEABED_KEY, JSON.stringify(seabedOn));
    if (!map) return;
    showSeabed(map, part, on);
    // The model's water is drawn faint over the bottom, so the shading and depth contours show through.
    const faint = seabedOn.relief || seabedOn.shade || seabedOn.isobaths;
    setWaterFillOpacity(map, faint ? 0.12 : 0.45);
  }
  let reading = 0;
  function readDepth(lon: number, lat: number) {
    if (!seabed || !(seabedOn.relief || seabedOn.shade || seabedOn.isobaths)) return;
    const mine = ++reading;
    depthAt(region, seabed, lon, lat).then((d) => mine === reading && (depthHere = d)).catch(() => {});
  }
  const m1 = (v: number) => (Math.abs(v) >= 100 ? v.toFixed(0) : v.toFixed(1));
  function depthText(d: DepthHere): string {
    const s = seabed!;
    const datum = s.datum;
    let out = d.depth >= 0 ? text.seabed_readout.replace("{depth}", m1(d.depth)).replace("{datum}", datum) : text.seabed_readout_dries.replace("{height}", m1(-d.depth)).replace("{datum}", datum);
    const r = s.readout;
    if (r.to_chart_datum_m !== undefined && r.chart_datum && d.depth + r.to_chart_datum_m >= 0 && d.depth < 300) {
      out += ` (${text.seabed_readout_chart.replace("{depth}", m1(d.depth + r.to_chart_datum_m)).replace("{chart}", r.chart_datum).replace("{where}", r.where ?? "")})`;
    }
    if (d.source) out += ` · ${text.seabed_readout_source.replace("{source}", d.source.title).replace("{pixel}", d.pixel_m < 10 ? d.pixel_m.toFixed(1) : d.pixel_m.toFixed(0))}`;
    return out;
  }
  function describeBed(p: Record<string, number>): string {
    const way = p.diff > 0 ? text.seabed_deeper : text.seabed_shallower;
    return `<div class="station">${text.seabed_model_bed_popup.replace("{model}", m1(p.model)).replace("{survey}", m1(p.survey)).replace("{diff}", m1(Math.abs(p.diff))).replace("{way}", way)}</div>`;
  }
  // Chart overlays (#108).
  let charts = $state<Charts | null>(null);
  const chartOn = $state<Record<ChartPart, boolean>>({ lanes: false, wrecks: false, sanctuary: false });
  function toggleChart(part: ChartPart, on: boolean) {
    chartOn[part] = on;
    if (map) showCharts(map, part, on, flavor);
  }
  function describeChart(p: Record<string, unknown>, cell: ChartCell | undefined): string {
    const cls = String(p.class);
    const name = (p.OBJNAM ?? p.INFORM ?? "") as string;
    const rows: string[] = [];
    const row = (k: string, v: string) => rows.push(`<tr><td>${esc(k)}</td><td>${v}</td></tr>`);
    const datum = charts?.sounding_datum ?? "";
    if (typeof p.VALSOU === "number") row(text.chart_depth_over, `<b>${m1(p.VALSOU)}</b> ${text.chart_below.replace("{datum}", datum)}`);
    if (typeof p.DRVAL1 === "number" && cls === "DRGARE") row(text.chart_dredged, `<b>${m1(p.DRVAL1)}</b> ${text.chart_below.replace("{datum}", datum)}`);
    for (const k of ["CATWRK", "CATOBS", "WATLEV", "QUASOU", "TECSOU", "CATACH", "TRAFIC", "RESTRN"]) if (p[`${k}_text`]) row(key(`chart_attr_${k}`), esc(String(p[`${k}_text`])));
    if (typeof p.ORIENT === "number") row(key("chart_attr_ORIENT"), `${p.ORIENT}°`);
    if (p.SORDAT) row(text.chart_surveyed, esc(String(p.SORDAT)));
    const from = cell
      ? text.chart_from.replace("{cell}", cell.name).replace("{title}", esc(cell.title)).replace("{scale}", cell.scale.toLocaleString("en-US")).replace("{edition}", String(cell.edition)).replace("{update}", String(cell.update)).replace("{issued}", cell.issued)
      : esc(String(p.source ?? ""));
    return `<div class="station"><b>${esc(key(`chart_class_${cls}`))}</b>${name && name !== cls ? ` <span class="site">${esc(name)}</span>` : ""}<table>${rows.join("")}</table><p>${from}</p></div>`;
  }
  function toggleFlood(on: boolean) {
    showFlood = on;
    floodLayer?.show(on);
    if (on) loadLand();
  }
  const m2 = (x: number) => x.toFixed(2);
  /** A flood gauge's popup: its published stages, where they come from, and the water there now. */
  function describeFlood(g: FloodGauge, now: number): string {
    const unit = g.stages_ft ? " ft" : " m";
    const rows = Object.entries(g.stages_m).map(([c, v]) =>
      `<tr><td>${esc(key(`flood_stage_${c}`))}</td><td><b>${g.stages_ft ? +g.stages_ft[c].toFixed(2) : m2(v)}</b>${unit}${g.stages_ft ? ` (${m2(v)} m)` : ""}</td></tr>`);
    const src = `${esc(key(`source_${g.source}`))}${g.url ? ` · <a href="${esc(g.url)}" target="_blank" rel="noopener">${esc(g.read ?? "")}</a>` : ""}`;
    const stage = (x: { stage_m: number | null }) => (x.stage_m === null ? text.flood_popup_below_rating : `${m2(x.stage_m)} m`);
    const models = g.model.map((m) => {
      const how = m.how === "rating" ? text.flood_popup_how_rating : text.flood_popup_how_level;
      const peak = m.peak ? ` · ${text.flood_popup_peak}: ${m.peak.beyond_rating ? text.flood_popup_beyond + " " : ""}${m2(m.peak.stage_m)} m, ${esc(key(`flood_cat_${m.peak.category}`))}, ${fmt(m.peak.t)}` : "";
      return `<p>${text.flood_popup_model} (${esc(key(`model_${m.reach}`) !== `model_${m.reach}` ? key(`model_${m.reach}`) : m.reach)}; ${how}): ${stage(m.now)}${peak}</p>`;
    });
    const measured = g.measured ? `<p>${text.flood_popup_measured} ${fmt(g.measured.t)}: ${m2(g.measured.level_m)} m, ${esc(key(`flood_cat_${g.measured.category}`))}</p>` : "";
    const meaning = g.meaning ? `<p>${esc(g.meaning)}</p>` : "";
    return `<div class="station"><b>${esc(g.name)}</b> <span class="site">${esc(g.id)}</span>
      <p class="state"><b>${esc(key(`flood_cat_${now}`))}</b></p>
      <table>${rows.join("")}</table>${g.datum ? `<p>${text.flood_popup_on} ${esc(g.datum)}</p>` : ""}${meaning}
      ${models.join("") || (g.measured ? "" : `<p>${text.flood_popup_no_model}</p>`)}${measured}
      <p>${text.flood_popup_source}: ${src}</p></div>`;
  }
  let netFlow = $state(false);
  function setFlow(net: boolean) {
    netFlow = net;
    engine.send({ type: "flow", net });
  }
  const nets: NetworkPlace[] = [];
  /** Other river reaches (tributaries from their dams), by id. */
  const lineReaches = new globalThis.Map<string, Reach>();
  const meshes: MeshPlace[] = [];
  let placing = $state(false);
  let draft = $state<{
    x: number;
    lon: number;
    lat: number;
    network?: { id: string; element: number; fraction: number };
    mesh?: { id: string; triangle: number; w1: number; w2: number };
    line?: { id: string; x: number };
  } | null>(null);
  let mass = $state(100);
  let continuousHours = $state(0);
  /** An ongoing outfall (spec 3.3, #130): a steady discharge from the release's start to the timeline's end, its amount per hour. */
  let ongoing = $state(false);
  let halfLifeHours = $state<number | null>(null);
  let kdLPerKg = $state<number | null>(null);
  /** The substance to release (#32): a library id, or "" for a plain tracer. */
  let substanceId = $state("");
  let amount = $state<number | null>(null);
  /** Cleanup of an oil (#32): a containment boom where it is released, and skimmers. */
  let boom = $state(false);
  let skim = $state(false);
  let skimRated = $state(100);
  let skimDelay = $state<number | null>(null);
  /** A rate by its name, as shown: an uptake's areal rate, m/yr; any other, per day. */
  function rateOf(k: string, v: number): string {
    if (k.startsWith("uptake_")) {
      const place = ready?.library?.place_types.find((p) => `uptake_${p.id}` === k)?.name ?? k;
      return `${text.rate_uptake.replace("{place}", place)} ${v.toFixed(1)} m/yr`;
    }
    const label = key(`rate_${k}`) !== `rate_${k}` ? key(`rate_${k}`) : text.rate_breakdown;
    return `${label} ${v >= 0.01 ? v.toFixed(2) : v.toPrecision(2)}/d`;
  }
  /** The part of the released substance shown (its `engine` number). */
  let part = $state(0);
  let substance = $state<SubstanceFrame | null>(null);
  const chosen = $derived(ready?.library?.substances.find((s) => s.id === substanceId) ?? null);
  const releasedDef = $derived(ready?.library?.substances.find((s) => s.id === substance?.id) ?? null);
  function showPart(k: number) {
    part = k;
    engine.send({ type: "part", part: k });
  }
  /** A flow, m³/s, to two figures below 10 and whole above. */
  const m3s = (q: number) => (q >= 10 ? Math.round(q).toLocaleString("en-US") : q.toPrecision(2));
  /** An amount in its unit: kg as kg or tonnes, a count in powers of ten. */
  function amountOf(v: number, unit: string): string {
    if (unit === "count") return v > 0 ? `${(v / 10 ** Math.floor(Math.log10(v))).toFixed(1)} × 10^${Math.floor(Math.log10(v))}` : "0";
    if (unit === "m3") return `${v.toFixed(1)} m³`;
    return v >= 10_000 ? `${(v / 1000).toFixed(1)} t` : `${v.toFixed(1)} kg`;
  }

  let busy = false;
  let pending = 0; // the request whose frame frees the play loop
  let last = 0;

  /** Send a request the play loop waits on; only its own frame moves the clock. */
  function request(r: Parameters<typeof engine.send>[0]): void {
    busy = true;
    pending = engine.send(r);
  }

  /** A length of time, s: in hours under two days, else in days (#197). */
  const span = (s: number) => (s < 2 * 86400 ? `${(s / 3600).toFixed(s < 36000 ? 1 : 0)} h` : `${(s / 86400).toFixed(1)} days`);
  /** The words for a time scales area (#197). */
  const areaWords = (a: { mouth?: string; bay?: string; reach?: string }) =>
    a.mouth ? text.timescales_area_mouth.replace("{mouth}", a.mouth) : a.bay ? text.timescales_area_bay.replace("{bay}", a.bay) : text.timescales_area_reach.replace("{reach}", a.reach ?? "");

  const fmt = (s: number) =>
    new Date(s * 1000).toLocaleString(undefined, { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit", timeZone: ready?.timezone ?? "UTC", timeZoneName: "short" }); // the region's own clock (#67)

  const tideField = $derived(({ temperature: "temperature", salinity: "salinity", sediment: "ssc",
    mixing: "ri_e", depth: "depth" } as Partial<Record<Layer, string>>)[layer]);
  const timeLabel = $derived(!tidal ? text[words] : ready && t === ready.now && ready.end > t ? text.forecast_start :
    words === "rough_guide" ? text.forecast_rough : text[words]);
  const tideVisible = $derived(availableAt(tidal, t, tideSeen === t));
  const tideRange = $derived.by(() => {
    if (!tidal || !ready) return "";
    const bounds = tidal.last < ready.end
      ? text.tidal_forecast_window.replace("{river}", fmt(ready.end)).replace("{tide}", fmt(tidal.last))
      : text.tidal_forecast_same.replace("{end}", fmt(ready.end));
    const offset = Number.isFinite(tidal.issue) && tidal.issue !== ready.now
      ? " " + text.tidal_issue.replace("{time}", fmt(tidal.issue)) : "";
    return bounds + offset;
  });
  const tideExpired = $derived(tidal && Number.isFinite(tidal.last)
    ? text.tidal_expired.replace("{time}", fmt(tidal.last)) : "");
  const tideNotice = $derived(!tidal || !ready ? "" : t > tidal.last ? tideExpired : tideVisible ? tideRange : text.tidal_gap);
  // Keep a selected point tied to the time actually drawn, including after a seek.
  const tideReleaseBlocked = (id?: string) => !!tidal && id === tidal.id && (!tideVisible || t >= tidal.last);
  const tidalDraft = $derived(!!tidal && draft?.network?.id === tidal.id);
  const releaseEnd = $derived(!ready ? 0 : tidalDraft && tidal ? Math.min(ready.end, tidal.last) : ready.end);
  const overrun = $derived(tidalDraft && !ongoing && continuousHours > 0 && t + continuousHours * 3600 > releaseEnd);
  const ongoingTitle = $derived(tidalDraft ? text.tidal_ongoing : text.release_ongoing);
  const ongoingNote = $derived(tidalDraft ? text.tidal_ongoing_note : text.release_ongoing_note);

  const drawn = new Set<string>();
  const painter = new FramePainter<Frame>((f) => {
    if (map && reach) {
      const noBanks = waterSupportState === "loading" || waterSupportState === "unavailable";
      const s = drawFrame(map, reach, f, nets, meshes, lineReaches, displayWater, noBanks, particleCanvas);
      supportMismatch = s.omitted > 0 || s.unmatchedParcels > 0;
      wetGround = f.networks.reduce((total, nf) => total + (nf.wetGround?.length ?? 0), 0);
    }
  });
  onDestroy(() => {
    painter.close();
    particleCanvas?.close();
  });
  function onFrame(f: Frame) {
    // A frame the engine sent of its own accord, or one answering an older
    // request, is drawn but does not move the clock or free the loop.
    if (f.seq === pending) {
      busy = false;
      t = f.t;
    } else if (f.seq === undefined && !busy) {
      t = f.t;
    }
    // When the water first showed, and each mesh's (#133): performance marks, for measuring the load.
    if (!drawn.has("")) { drawn.add(""); performance.mark("fdmr-first-frame"); }
    for (const m of f.meshes) if (!drawn.has(m.id) && m.particleTriangle.length) { drawn.add(m.id); performance.mark(`fdmr-mesh-${m.id}`); }
    balance = f.massBalance;
    fickianM = f.fickianM;
    substance = f.substance ?? null;
    if (tidal) tideSeen = f.networks.some(n => n.id === tidal?.id) ? f.t : null;
    words = f.words;
    painter.set(f);
    if (map && showX2 && x2) drawIsohaline(map, x2, f.t, x2Label);
    if (f.flood && floodLayer) {
      floodLayer.draw(f.flood.categories, f.flood.land);
      landNow = f.flood.land.length;
    }
  }

  const MIN_MODEL_STEP_MS = 33; // cap worker advance/drift cadence to ~30 Hz while camera pan/zoom renders natively
  function tick(ms: number) {
    if (ready && !busy) {
      const elapsedMs = last ? ms - last : MIN_MODEL_STEP_MS;
      if (elapsedMs >= MIN_MODEL_STEP_MS) {
        const dt = last ? Math.min(0.12, elapsedMs / 1000) : 0;
        last = ms;
        if (mode === "now") {
          request({ type: "drift", dt: dt * NOW_SPEEDUP }); // "Now" holds the moment and lets the water drift
        } else if (playing) {
          const to = Math.min(ready.end, t + dt * hoursPerSecond * 3600);
          if (to >= ready.end) playing = false;
          request({ type: "advance", to });
        }
      }
    } else if (!last) {
      last = ms;
    }
    requestAnimationFrame(tick);
  }

  function setMode(m: Mode) {
    mode = m;
    playing = m === "next";
    if (!ready) return;
    const to = m === "past" ? ready.start : ready.now;
    t = to; // so the play loop starts from here
    request({ type: "seek", t: to });
  }

  /** Play from wherever the dot is (pause if playing). From "Now" it plays the
   * forecast on from now; at the end of the timeline it starts again from the
   * beginning. */
  function togglePlay() {
    if (!ready) return;
    if (playing) {
      playing = false;
      return;
    }
    let from = t;
    if (from >= ready.end) {
      from = ready.start;
      t = from;
      request({ type: "seek", t: from });
    } else if (mode === "now") {
      request({ type: "seek", t: from }); // leave the drift where the dot is
    }
    mode = from >= ready.now ? "next" : "past";
    playing = true;
  }

  // The timeline's days (midnight in the region's own time zone), for the ticks
  // and dates over the slider: one tick a day, labels thinned to fit.
  let timeW = $state(0);
  const dayTicks = $derived.by(() => {
    if (!ready) return [] as { t: number; pct: number; day: string; month: string }[];
    const r = ready;
    const span = r.end - r.start;
    if (span <= 0) return [];
    const ymd = new Intl.DateTimeFormat("en-CA", { timeZone: r.timezone ?? "UTC", year: "numeric", month: "2-digit", day: "2-digit" });
    const out: { t: number; pct: number; day: string; month: string }[] = [];
    let prev = ymd.format(new Date(r.start * 1000));
    // Step by the quarter hour from a whole hour: every zone's midnight falls on one.
    for (let s = Math.ceil(r.start / 900) * 900; s <= r.end; s += 900) {
      const d = ymd.format(new Date(s * 1000));
      if (d !== prev) {
        prev = d;
        const date = new Date(s * 1000);
        out.push({
          t: s,
          pct: ((s - r.start) / span) * 100,
          day: date.toLocaleDateString(undefined, { day: "numeric", timeZone: r.timezone ?? "UTC" }),
          month: date.toLocaleDateString(undefined, { month: "short", timeZone: r.timezone ?? "UTC" }),
        });
      }
    }
    return out;
  });
  // Every n-th day labelled, so labels keep about 30 px apart.
  const labelEvery = $derived(dayTicks.length && timeW ? Math.max(1, Math.ceil((dayTicks.length * 30) / timeW)) : 1);

  // The slider's track, shaded by certainty: full colour for model history, fading
  // through the forecast (specification 3.4; timeline.ts).
  const track = (r: Ready) => certaintyTrack(r.start, r.end, r.now, r.step, r.certainty);
  const forecastAhead = $derived(ready !== null && ready.end > ready.now);

  function scrub(e: Event) {
    if (!ready) return;
    const to = Number((e.target as HTMLInputElement).value);
    if (tidal) {
      siteNote = null;
      traceNote = null;
    }
    mode = to > ready.now ? "next" : "past";
    playing = false;
    busy = true;
    t = to;
    request({ type: "seek", t: to });
  }

  // Without a forecast there is no future to play into, so a release made in
  // "Now" starts this far back and plays forward to now.
  const NO_FORECAST_LOOKBACK = 3 * 24 * 3600;
  // A click this far from any water, m, places no release.
  const MAX_SNAP_M = 3000;

  /** Hours from where a release would start to the timeline's end (an ongoing outfall's). */
  function ongoingHours(): number {
    if (!ready) return 0;
    const from = mode === "now" ? (forecastAhead ? ready.now : Math.max(ready.start, ready.now - NO_FORECAST_LOOKBACK)) : t;
    const hours = Math.max(0, (releaseEnd - from) / 3600);
    return tidalDraft ? Math.round(hours * 100) / 100 : Math.round(hours);
  }

  function release() {
    if (!draft || !ready || overrun || tideReleaseBlocked(draft.network?.id)) return;
    const back = mode === "now" && !forecastAhead;
    const start = back ? Math.max(ready.start, ready.now - NO_FORECAST_LOOKBACK) : mode === "now" ? ready.now : t;
    if (mode === "now") {
      t = start; // so the play loop starts from here, not from the old "now"
      request({ type: "seek", t: start });
    }
    // Ongoing: to the end of the timeline, the amount given per hour.
    const duration = ongoing ? Math.max(0, releaseEnd - start) : Math.max(0, continuousHours) * 3600;
    const per = ongoing ? duration / 3600 : 1;
    request({
      type: "release",
      x: draft.x,
      // A plain copy: a reactive proxy cannot be sent to the worker.
      network: draft.network ? $state.snapshot(draft.network) : undefined,
      mesh: draft.mesh ? $state.snapshot(draft.mesh) : undefined,
      line: draft.line ? $state.snapshot(draft.line) : undefined,
      start,
      duration,
      mass: mass * per,
      halfLife: halfLifeHours ? halfLifeHours * 3600 : null,
      kd: kdLPerKg && kdLPerKg > 0 ? kdLPerKg : null,
      ...(chosen ? { substance: chosen.id, amount: (amount && amount > 0 ? amount : chosen.amount.default) * per } : {}),
      view: phone ? 1 : behaves,
      ...(chosen?.cleanup ? { boom, ...(skim ? { skim: { rated_m3_h: Math.max(0, skimRated), delay_h: skimDelay === null ? null : Math.max(0, skimDelay) } } : {}) } : {}),
    });
    if (chosen && substance?.id !== chosen.id) part = 0;
    draft = null;
    if (layer !== "contaminant") setLayer("contaminant"); // the plume's own colours (spec 3.5)
    setGroup("pollutant", true); // its account, at the top of the menu
    if (mode === "now") {
      mode = back ? "past" : "next";
      playing = true;
    }
  }

  onMount(async () => {
    // Keep the geographic title supplied by a regional entry page.
    if (!document.querySelector('link[rel="canonical"]')) document.title = text.title;
    engine.onReply((r) => {
      if (r.type === "ready") {
        // Channels a mesh reach tracks (index.json handoffs) are left to it.
        const ix = fetch(`${cycle}/index.json`).then((x) => x.json() as Promise<Index>);
        const joins = ix.then((x) => x.handoffs ?? []);
        // A declared shoreline must load before affected ambient symbols are
        // drawn. Failure is visible; it cannot silently restore land particles.
        const waterSupport = ix.then(async (x) => {
          if (!x.display_water) return;
          waterSupportState = "loading";
          try {
            const response = await fetch(`${cycle}/${x.display_water}`);
            if (!response.ok) throw new Error(`Display water HTTP ${response.status}`);
            displayWater = new DisplayWater(await response.json());
            addUnmodelledConnections(map, displayWater);
            if (r.networks.length) {
              const reaches = r.networks.filter((id) => displayWater!.reaches.has(id));
              const segments = reaches.length ? await mappedBanks(displayWater.poolBankSegments()) : new Float64Array();
              engine.send({ type: "pool-banks", reaches, segments });
            }
            waterSupportState = "ready";
          } catch (e) {
            waterSupportState = "unavailable";
            console.warn("display water unavailable:", e);
          }
          painter.refresh();
        });
        // What is drawn over the water: X2 and the stations (overlays.json).
        ix.then((x) => (x.overlays ? fetch(`${cycle}/${x.overlays}`).then((o) => o.json()) : null))
          .then((o: Overlays | null) => {
            if (!o) return;
            overlays = o;
            // Once drawn, show whichever the visitor has already switched on.
            addOverlays(map, o, describe, describeStructure, () => {
              showOverlay(map, "x2", showX2);
              showOverlay(map, "stations", showStations);
              showOverlay(map, "structures", showStructures);
              showOverlay(map, "landmarks", showLandmarks);
              if (showX2 && x2) drawIsohaline(map, x2, t, x2Label);
            });
          })
          .catch((e) => console.warn("overlays not shown:", e)); // the water is shown whether or not its overlays load
        // Places to start a spill at sea (spills.json, #114), likewise.
        ix.then((x) => (x.spills ? fetch(`${cycle}/${x.spills}`).then((o) => o.json()) : null))
          .then((sp: { sites: { name: string; lon: number; lat: number; source: string }[] } | null) => {
            if (sp) spillSites = sp.sites;
          })
          .catch((e) => console.warn("spill sites not shown:", e));
        // Water no reach carries, as opt-in hollow rings (unmodelled_water.json, #117).
        ix.then((x) => (x.unmodelled_water ? fetch(`${cycle}/${x.unmodelled_water}`).then((o) => o.json()) : null))
          .then((w: UnmodelledWater | null) => {
            if (w && w.points.length) {
              hasUnmodelled = true;
              addUnmodelledWater(map, w, showUnmodelled);
            }
          })
          .catch((e) => console.warn("unmodelled water not shown:", e));
        // The charts' features (charts.json, #108), likewise.
        ix.then((x) => (x.charts ? fetch(`${cycle}/${x.charts}`).then((o) => o.json()) : null))
          .then((c: Charts | null) => {
            if (!c) return;
            charts = c;
            addCharts(map, c, flavor, describeChart, () => (Object.keys(chartOn) as ChartPart[]).forEach((k) => showCharts(map, k, chartOn[k], flavor)));
          })
          .catch((e) => console.warn("charts not shown:", e));
        // The water against its flood stages (flood.json, #48), likewise.
        ix.then((x) => (x.flood ? fetch(`${cycle}/${x.flood}`).then((o) => o.json()) : null))
          .then((fl: FloodFile | null) => {
            if (!fl) return;
            floodFile = fl;
            floodLayer = new FloodLayer(map, fl, describeFlood);
            for (const [id, b] of banks) floodLayer.addReach(id, b);
            floodLayer.show(showFlood);
            if (showFlood) loadLand();
          })
          .catch((e) => console.warn("flood stages not shown:", e));
        for (const id of r.lines) {
          fetch(`${cycle}/geometry/${id}.json`)
            .then((x) => x.json())
            .then((g: LineGeometry) => {
              const r = new Reach(g);
              lineReaches.set(id, r);
              painter.refresh();
              addBanks(id, riverBank(r));
            });
        }
        for (const id of r.networks) {
          Promise.all([fetch(`${cycle}/geometry/${id}.json`).then((x) => x.json()), joins, waterSupport]).then(([g, hs]: [NetworkGeometry, Handoff[], void]) => {
            const mine = hs.filter((h) => h.from === id && r.meshes.length);
            // Not drawn: channels a mesh tracks, and channels whose water the river handing over draws (#189).
            const drawnBy = hs.filter((h) => h.to === id).flatMap((h) => h.hidden ?? []);
            const place = new NetworkPlace(id, g, [...mine.flatMap((h) => h.owned ?? []), ...drawnBy], mine.flatMap((h) => h.cuts ?? []));
            addPoolWater(map, id, g);
            nets.push(place);
            networksLoaded++;
            painter.refresh();
            addBanks(id, networkBank(place));
          });
          // Its residence and exposure times by tide, where it publishes them (#197): shown on request.
          ix.then((x) => x.reaches.find((e) => e.id === id)?.timescales)
            .then((f) => (f ? fetch(`${cycle}/${id}/${f}`).then((o) => o.json()) : null))
            .then((m: TimeScaleMaps | null) => addTimeScales(id, m))
            .catch((e) => console.warn("time scales not shown:", e));
        }
        meshesWanted = r.meshes.length;
        for (const id of r.meshes) {
          Promise.all([fetch(`${cycle}/geometry/${id}.json`).then((x) => x.json()), waterSupport])
            .then(([g]: [MeshGeometry, void]) => {
              addMesh(map, id, g);
              meshes.push(new MeshPlace(id, g));
              painter.refresh();
              meshesLoaded++;
              widenView(map, g.lon, g.lat);
              // Its exchange at the mouth, where it publishes one (#110): the flood's catchment, shown on request.
              ix.then((x) => x.reaches.find((e) => e.id === id)?.exchange)
                .then((f) => (f ? fetch(`${cycle}/${id}/${f}`).then((o) => o.json()) : null))
                .then((ex: { catchment?: Catchment; timescales?: TimeScaleMaps } | null) => {
                  if (ex?.catchment?.floods) catchment = { g, c: ex.catchment };
                  addTimeScales(id, ex?.timescales);
                })
                .catch((e) => console.warn("exchange not shown:", e));
            });
        }
        ready = r;
        t = r.now;
      } else if (r.type === "frame") onFrame(r);
      else if (r.type === "phases") phases = r;
      else if (r.type === "backtrace") {
        // Each lag as it comes (nearest first): the one shown follows them out to three days, the last few tides.
        const follow = !backtrace || backLag === backtrace.lags.length - 1;
        traceBusy = !r.done;
        backtrace = r;
        const upTo = Math.max(0, r.lags.filter((l) => l.hours <= 72).length - 1);
        showLag(follow ? Math.min(upTo, r.lags.length - 1) : backLag);
      }
      else if (r.request === "backtrace") {
        traceBusy = false;
        closeTrace();
        tracing = true;
        traceNote = r.message;
      } else error = r.message;
    });
    try {
      const response = await fetch(`${cycle}/index.json`, { cache: "no-store" });
      if (solverOnly(region) && !response.ok) {
        throw new Error("The Sturgeon Delta run is unavailable. The map will not switch to DSM2.");
      }
      let index = await response.json() as Index;
      // The model version shown (#172): asked for, remembered, else the region's default (versions.ts).
      requireSolver(region, index);
      if (!solverOnly(region) && !whatifId && index.versions?.list?.length) {
        versions = index.versions;
        const choice = chooseVersion(index.versions, params.get("version"), stored(versionKey(region)));
        versionMissing = choice.missing;
        if (choice.entry && choice.entry.id !== (index.version ?? index.versions.default)) {
          const folder = versionFolder(cycleRoot, choice.entry);
          const other = await fetch(`${folder}/index.json`, { cache: "no-store" }).then((r) => (r.ok ? (r.json() as Promise<Index>) : null)).catch(() => null);
          if (other) {
            cycle = folder;
            index = other;
          } else versionMissing = choice.entry.id; // listed, but not there to read: the default stands
        }
        versionShown = versions.list.find((v) => v.id === (index.version ?? versions!.default)) ?? null;
      }
      whatif = index.whatif ?? null;
      issueNote = forecastStatus(index);
      const linked = index.reaches.find(r => r.network && r.kind === "1d-tidal-network");
      tidal = tidalWindow(linked);
      if (linked) {
        // Keep geometry, dates and the worker on the index that supplied this clock.
        if (index.cycle && /^\d{8}T\d{4}Z$/.test(index.cycle)) cycle = cycle.replace(/\/current\/?$/, "/" + index.cycle);
        tideFields = linked.quality_fields ?? [];
        const zone = index.timezone ?? "UTC";
        const clock = new Intl.DateTimeFormat(undefined, { timeZone: zone, month: "short", day: "numeric",
          hour: "2-digit", minute: "2-digit", timeZoneName: "short" });
        tideInputs = tidalInputs(linked, s => clock.format(s * 1000));
      }
      releaseName = index.release ?? null;
      modelVersion = index.model_version ?? null;
      qualityNote = deltaQuality(index.reaches.find((r) => r.id === "delta")?.quality_fields ?? []);
      missingInterfaces = interfaceGaps(index);
      const main = (index.reaches.find((x) => x.kind === "river-routing") ?? index.reaches[0]).id;
      const geometry = (await fetch(`${cycle}/geometry/${main}.json`).then((r) => r.json())) as LineGeometry;
      reach = new Reach(geometry);
      map = createMap(mapEl, reach, region, flavor, index.initial_view);
      particleCanvas = new ParticleCanvas(map, PLAIN[flavor]);
      if (index.seabed && (seabedOn.relief || seabedOn.shade || seabedOn.isobaths)) {
        setWaterFillOpacity(map, 0.12);
      }
      // Redraw the same model frame at the new zoom, including when paused.
      // This changes only the existing display thinning, never solver state.
      map.on("zoomend", () => painter.refresh());
      map.on("load", () => painter.refresh());
      // Every overlay's popup kept clear of the controls at the foot (#141).
      keepPopupsClear(map, () => document.querySelector(".dock"));
      // The seabed, where the region has one built (basemap/<region>.seabed.*):
      // asked for only where the index says so, so a region without one shows no 404 (#165).
      if (index.seabed) addSeabed(map, BASE, region, flavor, describeBed)
        .then((info) => {
          seabed = info;
          if (info) (Object.keys(seabedOn) as SeabedPart[]).forEach((k) => toggleSeabed(k, seabedOn[k], false));
          else setWaterFillOpacity(map, 0.45);
        })
        .catch((e) => {
          setWaterFillOpacity(map, 0.45);
          console.warn("seabed not shown:", e);
        });
      let pending = 0;
      map.on("mousemove", (e) => {
        if (pending) return;
        pending = requestAnimationFrame(() => (pending = 0));
        readDepth(e.lngLat.lng, e.lngLat.lat);
      });
      map.on("click", (e) => readDepth(e.lngLat.lng, e.lngLat.lat));
      addBanks(main, riverBank(reach));
      map.on("click", (e) => {
        if (tracing) {
          // Where did this come from? (#196): open water of a mesh where clicked, else the nearest
          // channel of a network or edge of a mesh. The rivers above are not traced back yet.
          for (const m of meshes) {
            const at = m.locate(e.lngLat.lng, e.lngLat.lat);
            if (at) return traceFrom({ lon: e.lngLat.lng, lat: e.lngLat.lat, mesh: { id: m.id, ...at } });
          }
          let best = Infinity;
          let pick: Parameters<typeof traceFrom>[0] | null = null;
          for (const net of nets) {
            const n = net.nearest(e.lngLat.lng, e.lngLat.lat);
            if (n.metres < best) {
              best = n.metres;
              const [lon, lat] = net.place(n.element, n.fraction);
              pick = { lon, lat, network: { id: net.id, element: n.element, fraction: n.fraction } };
            }
          }
          for (const m of meshes) {
            const n = m.nearest(e.lngLat.lng, e.lngLat.lat);
            if (n.metres < best) {
              best = n.metres;
              const [lon, lat] = m.place(n.triangle, n.w1, n.w2);
              pick = { lon, lat, mesh: { id: m.id, triangle: n.triangle, w1: n.w1, w2: n.w2 } };
            }
          }
          const river = Math.min(reach.nearest(e.lngLat.lng, e.lngLat.lat).metres, ...[...lineReaches.values()].map((l) => l.nearest(e.lngLat.lng, e.lngLat.lat).metres));
          if (pick && best <= MAX_SNAP_M && best <= river) {
            if (tidal && pick.network?.id === tidal.id && !tideVisible) {
              traceNote = text.tidal_gap;
              return;
            }
            return traceFrom(pick);
          }
          traceNote = river <= MAX_SNAP_M ? text.back_river_not_yet : text.back_no_water;
          return;
        }
        if (!placing) return;
        // Open water of a mesh reach takes a release just where it is clicked.
        for (const m of meshes) {
          const at = m.locate(e.lngLat.lng, e.lngLat.lat);
          if (at) {
            draft = { x: 0, lon: e.lngLat.lng, lat: e.lngLat.lat, mesh: { id: m.id, ...at } };
            placing = false;
            return;
          }
        }
        // Otherwise the nearest water: the river, a channel of a network reach,
        // or the edge of a mesh reach. A click far from any water places nothing.
        const near = reach.nearest(e.lngLat.lng, e.lngLat.lat);
        const [lon, lat] = reach.place(near.x);
        let best = near.metres;
        let pick: typeof draft = { x: near.x, lon, lat };
        for (const [id, lr] of lineReaches) {
          const n = lr.nearest(e.lngLat.lng, e.lngLat.lat);
          if (n.metres < best) {
            best = n.metres;
            const [llon, llat] = lr.place(n.x);
            pick = { x: 0, lon: llon, lat: llat, line: { id, x: n.x } };
          }
        }
        for (const net of nets) {
          const n = net.nearest(e.lngLat.lng, e.lngLat.lat);
          if (n.metres < best) {
            best = n.metres;
            const [nlon, nlat] = net.place(n.element, n.fraction);
            pick = { x: 0, lon: nlon, lat: nlat, network: { id: net.id, element: n.element, fraction: n.fraction } };
          }
        }
        for (const m of meshes) {
          const n = m.nearest(e.lngLat.lng, e.lngLat.lat);
          if (n.metres < best) {
            best = n.metres;
            const [mlon, mlat] = m.place(n.triangle, n.w1, n.w2);
            pick = { x: 0, lon: mlon, lat: mlat, mesh: { id: m.id, triangle: n.triangle, w1: n.w1, w2: n.w2 } };
          }
        }
        if (best > MAX_SNAP_M) return; // still placing: no water near enough
        if (tideReleaseBlocked(pick.network?.id)) {
          siteNote = text.tidal_no_release;
          return;
        }
        draft = pick;
        placing = false;
      });
      request({ type: "open", cycle, reach: main, particles: FLOW_PARTICLES, substances: new URL("substances.json", location.href).href });
      requestAnimationFrame(tick);
    } catch (e) {
      error = String(e);
    }
  });
</script>

<svelte:window onkeydown={onKey} />

<!-- An "i": a short note opened in place, instead of a paragraph always shown (#176). -->
{#snippet info(id: string, what: string, body: string, alert: boolean = false)}
  <button type="button" class="i" class:alert class:on={openInfo === id} aria-label={text.info_about.replace("{what}", what)} aria-expanded={openInfo === id} aria-controls={`info-${id}`} title={body} onclick={() => (openInfo = openInfo === id ? null : id)}>i</button>
{/snippet}
<!-- A box in the menu, its tooltip saying what it shows and why to turn it on. -->
{#snippet check(label: string, tipText: string, on: boolean, change: (on: boolean) => void)}
  <label title={tipText}><input type="checkbox" title={tipText} checked={on} onchange={(e) => change((e.target as HTMLInputElement).checked)} /> {label}</label>
{/snippet}
{#snippet note(id: string, body: string, help: string | null = null)}
  <p class="tip" id={`info-${id}`} hidden={openInfo !== id}>{body}{#if help} <a href={helpPage(help)} target="_blank" rel="noopener" title={text.tip_help}>{text.help_more}</a>{/if}</p>
{/snippet}

<div class="app" class:menu-open={menuOpen && ready !== null} style={`--strip-h: ${stripH}px; --dock-h: ${dockH}px`}>
  <div class="map" bind:this={mapEl} class:placing={placing || tracing}></div>

  <header class:collapsed={!headerOpen}>
    <div class="brand-badge">
      <button type="button" class="logo-btn" aria-expanded={headerOpen} aria-label={headerOpen ? text.header_collapse : text.header_expand} title={headerOpen ? text.header_collapse : text.header_expand} onclick={() => setHeader(!headerOpen)}>
        <img class="logo" src="./sturgeon-logo.webp" alt="Sturgeon" width="48" height="48" />
      </button>
      <button type="button" class="brand-toggle" class:has-notice={!headerOpen && (!!issueNote || !tideVisible || waterSupportState === "unavailable" || supportMismatch || missingInterfaces.length > 0)} aria-expanded={headerOpen} aria-label={headerOpen ? text.header_collapse : text.header_expand} title={headerOpen ? text.header_collapse : text.header_expand} onclick={() => setHeader(!headerOpen)}>
        <span>{headerOpen ? "▴ " + text.header_pop_in : "▾ " + text.header_pop_out}</span>
      </button>
    </div>
    {#if headerOpen}
      <div class="brand-body">
        <h1>{text.title}</h1>
        <p class="disclaimer">{text.disclaimer}</p>
        <p class="pages">
          <a href="/sturgeon/">{text.sturgeon_nav}</a>
          <a href="/sturgeon/lab-notebook/">{text.notebook_nav}</a>
          <a href={`validation/?region=${region}`}>{text.review_nav}</a>
          <a href={`editor/?region=${region}`}>{text.editor_nav}</a>
          <a href="https://tripofisch.com/privacy/" rel="privacy-policy" title={text.privacy_about}>{text.privacy_nav}</a>
        </p>
        {#if issueNote}<p class="release-line forecast-notice" role="status">{issueNote}</p>{/if}
        {#if tideNotice}
          <p class="release-line" class:forecast-notice={!tideVisible} role="status">{tideNotice}</p>
          {#if tideVisible && tideField && !tideFields.includes(tideField)}
            <p class="release-line forecast-notice">{text.tidal_field_missing.replace("{layer}", key(`layer_${layer}`))}</p>
          {/if}
          {#if tideVisible && tideInputs}<p class="release-line">{tideInputs}</p>{/if}
        {/if}
        {#if releaseName || modelVersion}<p class="release-line"><Version release={releaseName} version={modelVersion} model={versions && versions.list.length > 1 ? versionShown : null} /></p>{/if}
        {#if waterSupportState === "unavailable"}<p class="release-line" role="status">{text.display_water_unavailable}</p>
        {:else if supportMismatch}<p class="release-line" title={text.display_water_detail}>{text.display_water_mismatch}</p>{/if}
        {#if missingInterfaces.length}<p class="release-line" title={text.interface_support_detail}>{text.interface_support_missing}</p>{/if}
        {#if wetGround > 0}<p class="release-line">Modelled floodplain water · {wetGround.toLocaleString()} cells over 1 cm deep. Each dot marks a cell centre.</p>{/if}
        {#if solverOnly(region)}<p class="release-line">Delta · Sturgeon solver{qualityNote ? " · " + qualityNote : ""}</p>{/if}
        {#if versionMissing && versionShown}<p class="release-line version-missing">{text.version_missing.replace("{asked}", versionMissing).replace("{shown}", versionShown.name)}</p>{/if}
        {#if whatifId}
          <div class="whatif">
            <strong>{text.whatif_banner.replace("{title}", whatif?.title || whatifId)}</strong>
            <a href={`?region=${region}`}>{text.whatif_live}</a>
            {#if whatif}
              <ul>
                {#each whatif.edits as e}<li class:not={!e.made}>{e.edit}: {e.made ? e.how : `${text.whatif_not_made} ${e.why}`}</li>{/each}
                {#each whatif.assumptions as a}<li class="assume">{a}</li>{/each}
              </ul>
            {/if}
          </div>
        {/if}
      </div>
    {/if}
  </header>

  {#if error}
    <div class="dock"><div class="strip error" role="alert">{text.error} {error}</div></div>
  {:else if !ready}
    <div class="dock"><div class="strip" role="status">{text.loading}</div></div>
  {:else}
    <div class="dock" bind:clientHeight={dockH}>
      {#if draft || placing}
        <section class="panel release" aria-label={text.add_pollutant}>
          {#if draft}
            {#if ready.library}
              <label>{text.release_substance}
                <select bind:value={substanceId}>
                  <option value="">{text.release_plain_tracer}</option>
                  {#each ready.library.substances as s}<option value={s.id}>{s.name}</option>{/each}
                </select>
              </label>
            {/if}
            {#if chosen}
              <label>{chosen.amount.unit === "kg" ? text.release_mass : chosen.kind === "sewage" ? text.release_volume_effluent : text.release_volume_oil}{ongoing ? text.release_per_hour : ""} <input type="number" min="0" placeholder={String(chosen.amount.default)} bind:value={amount} /></label>
              <label><input type="checkbox" bind:checked={ongoing} /> {ongoingTitle}</label>
              {#if ongoing}
                <span class="note">{ongoingNote.replace("{hours}", String(ongoingHours())).replace("{total}", ((amount && amount > 0 ? amount : chosen.amount.default) * ongoingHours()).toLocaleString("en-US", { maximumFractionDigits: 0 }) + " " + chosen.amount.unit)}</span>
              {:else}
                <label>{chosen.kind === "oil" ? text.release_continuous : text.release_outfall_hours} <input type="number" min="0" bind:value={continuousHours} /></label>
              {/if}
              {#if chosen.cleanup}
                <label><input type="checkbox" bind:checked={boom} /> {text.cleanup_boom.replace("{ms}", chosen.cleanup.boom_m_s.toFixed(2))}</label>
                <label><input type="checkbox" bind:checked={skim} /> {text.cleanup_skim}</label>
                {#if skim}
                  <label>{text.cleanup_skim_rated} <input type="number" min="0" bind:value={skimRated} /></label>
                  <label>{text.cleanup_skim_delay} <input type="number" min="0" placeholder={text.cleanup_skim_delay_default} bind:value={skimDelay} /></label>
                  <span class="note">{text.cleanup_skim_note.replace("{pct}", (100 * chosen.cleanup.efficiency).toFixed(0))}</span>
                {/if}
              {/if}
              <span class="note">{chosen.note} {chosen.floats && (phone || !ready.views) ? text.release_floats_depth_mean : ""} {substance && substance.id !== chosen.id ? text.release_one_at_a_time : ""}</span>
            {:else}
              <label>{text.release_mass}{ongoing ? text.release_per_hour : ""} <input type="number" min="0" bind:value={mass} /></label>
              <label><input type="checkbox" bind:checked={ongoing} /> {ongoingTitle}</label>
              {#if ongoing}
                <span class="note">{ongoingNote.replace("{hours}", String(ongoingHours())).replace("{total}", (mass * ongoingHours()).toLocaleString("en-US", { maximumFractionDigits: 0 }) + " kg")}</span>
              {:else}
                <label>{text.release_continuous} <input type="number" min="0" bind:value={continuousHours} /></label>
              {/if}
              <label>{text.release_half_life} <input type="number" min="0" bind:value={halfLifeHours} /></label>
              <label>{text.release_kd} <input type="number" min="0" bind:value={kdLPerKg} /></label>
              {#if substance}<span class="note">{text.release_one_at_a_time}</span>{/if}
            {/if}
            {#if draft.mesh && ready.views && !phone}
              <label>{text.release_behaves}
                <select bind:value={behaves}>
                  <option value={0}>{text.release_behaves_as_substance}</option>
                  <option value={2}>{text.release_floats}</option>
                  <option value={1}>{text.release_dissolves}</option>
                  <option value={3}>{text.release_sinks}</option>
                </select>
              </label>
            {/if}
            {#if mode === "now"}<span class="note">{forecastAhead ? text.release_plays_ahead : text.release_starts_back}</span>{/if}
            {#if tideReleaseBlocked(draft.network?.id)}<span class="note">{text.tidal_no_release}</span>
            {:else if overrun}<span class="note">{text.tidal_duration.replace("{hours}", String(ongoingHours()))}</span>{/if}
            <button class="go" disabled={overrun || tideReleaseBlocked(draft.network?.id)} onclick={release}>{text.release_go}</button>
            <button onclick={() => (draft = null)}>{text.cancel}</button>
          {:else}
            <span>{text.click_the_river}</span>
            {#if spillSites.length}
              <label>{text.spill_site}
                <select onchange={(e) => placeAtSite(Number((e.target as HTMLSelectElement).value))}>
                  <option value="">{text.spill_site_choose}</option>
                  {#each spillSites as s, i}<option value={String(i)} disabled={siteOff[i]}>{siteOff[i] ? text.spill_site_off.replace("{name}", s.name) : s.name}</option>{/each}
                </select>
              </label>
            {/if}
            {#if siteNote}<span class="note">{siteNote}</span>{/if}
            <button onclick={() => (placing = false)}>{text.cancel}</button>
          {/if}
        </section>
      {/if}

      {#if tracing || traceBusy || backtrace}
        <section class="panel trace" aria-label={text.back_trace}>
          {#if tracing}
            <span>{text.back_click}</span>
            {#if traceNote}<span class="note">{traceNote}</span>{/if}
            <button onclick={closeTrace}>{text.cancel}</button>
          {:else if traceBusy && !backtrace}
            <span role="status">{text.back_running}</span>
          {:else if backtrace}
            {@const lag = backtrace.lags[backLag]}
            <div class="trace-head">
              <strong>{text.back_title.replace("{when}", fmt(backtrace.t))}</strong>
              <span class="lags" role="group" aria-label={text.back_lags}>
                {#each backtrace.lags as l, i}<button class:on={i === backLag} aria-pressed={i === backLag} onclick={() => showLag(i)}>{ago(l.hours)}</button>{/each}
                {#if traceBusy}<span class="unit" role="status">{text.back_running}</span>{/if}
              </span>
              <button disabled={traceBusy} onclick={closeTrace}>{text.back_close}</button>
            </div>
            {#if lag}
              <div class="trace-cols">
                <div>
                  <span class="swatch" style="background: {BACK_WATER}"></span> {text.back_in_water}
                  <ul>{#each lag.areas as a}<li>{pct(a.share)} {backArea(a.area)}</li>{/each}</ul>
                </div>
                <div>
                  <span class="swatch" style="background: {BACK_SOURCE}"></span> {text.back_came_in}
                  {#if lag.sources.length}
                    <ul>{#each lag.sources.slice(0, 8) as s}<li>{pct(s.share)} {sourceWords(s)} <span class="unit">({text.back_median.replace("{ago}", ago(s.hoursAgo))})</span></li>{/each}
                      {#if lag.sources.length > 8}<li>{pct(lag.sources.slice(8).reduce((a, s) => a + s.share, 0))} {text.back_other_sources.replace("{n}", String(lag.sources.length - 8))}</li>{/if}
                    </ul>
                  {:else}<p class="unit">{text.back_none_yet}</p>{/if}
                  {#if lag.lost > 0}<p class="unit">{text.back_lost.replace("{share}", pct(lag.lost))}</p>{/if}
                </div>
              </div>
              <span class="note">{text.back_check.replace("{total}", (100 * lag.total).toFixed(1)).replace("{n}", String(backtrace.parcels))}
                {backtrace.reachedHours < TRACE_DAYS * 24 ? text.back_reached.replace("{d}", (backtrace.reachedHours / 24).toFixed(1)) : ""} {text.back_conservative}</span>
            {/if}
          {/if}
        </section>
      {/if}

      <!-- Compact water-volume shape key above the time strip. -->
      <div class="volume-key" role="note" aria-label={text.volume_key_label} title={text.volume_key_title}>
        <span><svg viewBox="0 0 10 10" width="9" height="9" aria-hidden="true"><circle cx="5" cy="5" r="3.6" fill="currentColor" /></svg> {text.volume_tier_small}</span>
        <span><svg viewBox="0 0 10 10" width="9" height="9" aria-hidden="true"><polygon points="5,1.1 9,8.4 1,8.4" fill="currentColor" /></svg> {text.volume_tier_medium}</span>
        <span><svg viewBox="0 0 10 10" width="9" height="9" aria-hidden="true"><rect x="1.6" y="1.6" width="6.8" height="6.8" fill="currentColor" /></svg> {text.volume_tier_large}</span>
      </div>

      <!-- The time strip: always there, menu open or hidden. -->
      <div class="strip" role="group" aria-label={text.time_bar} bind:clientHeight={stripH}>
        <div class="modes">
          <button class:on={mode === "now"} aria-pressed={mode === "now"} title={text.tip_mode_now} onclick={() => setMode("now")}>{text.mode_now}</button>
          <button class="playbtn" class:on={playing} aria-pressed={playing} aria-label={playing ? text.pause : text.play} title={playing ? text.pause : text.play} onclick={togglePlay}>
            {#if playing}<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><rect x="3" y="2" width="3.5" height="12" fill="currentColor" /><rect x="9.5" y="2" width="3.5" height="12" fill="currentColor" /></svg>
            {:else}<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M4 2.5v11l9.5-5.5z" fill="currentColor" /></svg>{/if}
          </button>
        </div>
        <div class="time" bind:clientWidth={timeW}>
          <!-- One tick a day (the region's midnight), dates above, and where now is. -->
          <div class="days" aria-hidden="true">
            {#each dayTicks as d, i}
              <span class="tick" style="left: {d.pct}%"></span>
              {#if i % labelEvery === 0}<span class="date" style="left: {d.pct}%">{i === 0 || dayTicks[i - labelEvery]?.month !== d.month ? `${d.month} ${d.day}` : d.day}</span>{/if}
            {/each}
            <span class="nowmark" style="left: {((ready.now - ready.start) / Math.max(1, ready.end - ready.start)) * 100}%" title={text.mode_now}></span>
          </div>
          <input type="range" aria-label={text.time_slider} title={text.tip_time_slider} aria-valuetext={fmt(t) + " · " + timeLabel} min={ready.start} max={ready.end} step={ready.step} value={t} oninput={scrub} style={track(ready)} />
        </div>
        <span class="when" class:faint={words === "rough_guide"}>{fmt(t)} · {timeLabel}</span>
        <label class="play"><span class="speed">{text.speed}</span>
          <select bind:value={hoursPerSecond} title={text.tip_speed}>
            {#each SPEEDS as h}<option value={h}>{h} {text.hours_per_second}</option>{/each}
          </select>
        </label>
        <div class="actions">
          <button class="add" title={text.tip_add_pollutant} onclick={startPlacing} disabled={placing || draft !== null}>{text.add_pollutant}</button>
          <button bind:this={menuButton} class="menu-button" class:on={menuOpen} aria-expanded={menuOpen} aria-controls="display-menu" aria-label={menuOpen ? text.menu_hide : text.menu_show} title={menuOpen ? text.menu_hide : text.menu_show} onclick={() => setMenu(!menuOpen)}>
            <svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M12 3 2 8l10 5 10-5-10-5z" /><path d="m2 12 10 5 10-5" /><path d="m2 16 10 5 10-5" /></svg>
            <span>{text.menu_button}</span>
          </button>
        </div>
      </div>
    </div>

    <!-- The display menu (#176): every display choice, by group, each group folding. -->
    <aside id="display-menu" class="drawer" aria-label={text.menu_label} hidden={!menuOpen}>
      <div class="drawer-head">
        <h2>{text.menu_button}</h2>
        <a class="help" href={helpPage()} target="_blank" rel="noopener" title={text.tip_help}>{text.help_button}</a>
        <button class="close" aria-label={text.menu_hide} title={text.menu_hide} onclick={() => { setMenu(false); menuButton?.focus(); }}>×</button>
      </div>

      {#if regionWord(region, "invitation") && (!balance || balance.released === 0)}
        <div class="group" role="note" style="padding:0.55rem 0.75rem;border-bottom:1px solid var(--dolphin-100);font-size:0.83rem;line-height:1.4">
          <span>{regionWord(region, "invitation")}</span>
          <button style="margin-top:0.35rem" onclick={startPlacing} disabled={placing || draft !== null}>{text.add_pollutant}</button>
        </div>
      {/if}

      {#if balance && balance.released > 0}
        {@const b = balance}
        <details open={groupOpen.pollutant} ontoggle={(e) => setGroup("pollutant", e.currentTarget.open)}>
          <summary title={text.tip_group_pollutant}>{text.group_pollutant}</summary>
          <div class="group">
            <div><button title={text.tip_clear} onclick={() => request({ type: "clear" })}>{text.clear}</button></div>
            <div class="balance">
              {text.mass_in_water}: {b.inWater.toFixed(1)} kg
              {#if b.inCanals > 0} · {text.mass_in_canals}: {b.inCanals.toFixed(1)} kg{/if}
              {#if b.downCanals > 0} · {text.mass_down_canals}: {b.downCanals.toFixed(1)} kg{/if}
              {#if b.pumped > 0} · {text.mass_pumped}: {b.pumped.toFixed(1)} kg{/if}
              {#if b.diverted > 0} · {text.mass_diverted}: {b.diverted.toFixed(1)} kg{/if}
              {#if b.toSea > 0} · {text.mass_to_sea}: {b.toSea.toFixed(1)} kg{/if}
              {#if b.toOcean > 0} · {text.mass_to_ocean}: {b.toOcean.toFixed(1)} kg{/if}
              {#if b.onBed > 0} · {text.mass_on_bed}: {b.onBed.toFixed(1)} kg{/if}
              {#if b.lostAtJoin > 0} · {text.mass_lost_at_join}: {b.lostAtJoin.toFixed(1)} kg{/if}
              {#if b.pastEnd > 0} · {text.mass_past_end}: {b.pastEnd.toFixed(1)} kg{/if}
              · {releasedDef?.kind === "sewage" ? text.mass_oxidised : text.mass_decayed}: {b.decayed.toFixed(1)} kg
              {#if b.toAir > 0} · {text.mass_to_air}: {b.toAir.toFixed(1)} kg{/if}
              {#if releasedDef?.floats} · {text.mass_afloat}: {b.afloat.toFixed(1)} kg{/if}
              {#each b.ashore as m, k}{#if m > 0} · {text.mass_ashore} ({ready.library?.bank_types[k]?.name ?? k}): {m.toFixed(1)} kg{/if}{/each}
              {#if b.uptake > 0} · {text.mass_uptake}: {b.uptake.toFixed(1)} kg{/if}
              {#if b.buried > 0} · {text.mass_buried}: {b.buried.toFixed(1)} kg{/if}
              {#if b.recovered > 0} · {text.mass_recovered}: {b.recovered.toFixed(1)} kg{/if}
              {#if b.mouth && b.entered > 0} · {text.mass_inside.replace("{mouth}", b.mouth)}: {b.inside.toFixed(1)} kg · {text.mass_entered.replace("{mouth}", b.mouth)}: {b.entered.toFixed(1)} kg{/if}
            </div>
            {#if b.timescales?.length}
              <div class="balance" title={text.tip_timescales}>
                {text.timescales_title}:
                {#each b.timescales as ts, i}{i ? " · " : " "}{text.timescales_line
                    .replace("{area}", areaWords(ts.area))
                    .replace("{residence}", ts.residenceMedian === null ? text.timescales_not_yet : span(ts.residenceMedian))
                    .replace("{exposure}", ts.exposureMedian === null ? "-" : `${span(ts.exposureMedian)}${ts.open > 0 ? ` ${text.timescales_so_far}` : ""}`)}{#if ts.returned > 0}, {text.timescales_returned.replace("{share}", `${Math.round((100 * ts.returned) / ts.parcels)}%`)}{/if}{#if ts.returnCoefficient !== null && ts.returned > 0}, {text.timescales_r.replace("{r}", ts.returnCoefficient.toFixed(2))}{/if}{/each}
              </div>
            {/if}
            {#if b.arrivals.length}
              <div class="balance">{text.first_ashore}: {#each b.arrivals as a, i}{i ? " · " : ""}{a.beach} {fmt(a.t)} ({a.kg.toFixed(1)} kg){/each}</div>
            {/if}
            {#if releasedDef?.floats && b.mouth && !phone}
              <div class="balance">
                <button title={text.tip_phases_run} onclick={comparePhases} disabled={phasesRunning}>{phasesRunning ? text.phases_running : text.phases_run}</button>
                {#if phases}
                  <div class="wide">
                    <table class="phases">
                      <thead><tr><th>{text.phases_start}</th><th>{text.mass_afloat}</th><th>{text.mass_to_air}</th><th>{text.mass_ashore}</th><th>{text.mass_entered.replace("{mouth}", b.mouth)}</th><th>{text.mass_to_ocean}</th><th>{text.first_ashore}</th></tr></thead>
                      <tbody>
                      {#each phases.rows as p}
                        <tr><td>{fmt(p.start)}</td><td>{p.afloat.toFixed(0)}</td><td>{p.toAir.toFixed(0)}</td><td>{p.ashore.toFixed(0)}</td><td>{p.entered.toFixed(0)}</td><td>{p.toOcean.toFixed(0)}</td><td>{p.first ? `${p.first.beach}, ${fmt(p.first.t)}` : "-"}</td></tr>
                      {/each}
                      </tbody>
                    </table>
                  </div>
                  <span class="unit">{text.phases_note.replace("{hours}", String(phases.hours))}</span>
                {/if}
              </div>
            {/if}
            {#if substance && releasedDef}
              {@const s = substance}
              {@const d = releasedDef}
              <div class="balance">
                <b>{d.name}</b>
                {#if d.parts.length > 1}
                  · {text.substance_in_water}:
                  {#each d.parts as p, i}{i ? ", " : ""}{p.name} {amountOf(s.parts[i], p.unit)}{/each}
                  · <label>{text.substance_show}
                    <select value={String(part)} title={text.tip_substance_show} onchange={(e) => showPart(Number((e.target as HTMLSelectElement).value))}>
                      {#each d.parts as p}<option value={String(p.engine)}>{p.name}</option>{/each}
                    </select>
                  </label>
                {/if}
                {#if s.evaporated !== null} · {text.substance_evaporated.replace("{pct}", (100 * s.evaporated).toFixed(0))}{/if}
                {#if d.emulsion} · {s.emulsionFrom !== null && t >= s.emulsionFrom ? text.substance_emulsion_forming.replace("{pct}", (100 * d.emulsion.y_max).toFixed(0)) : s.emulsionFrom !== null ? text.substance_emulsion_from.replace("{when}", fmt(s.emulsionFrom)) : text.substance_emulsion_never}{/if}
                {#if d.floats && !ready.banksTyped} · {text.substance_no_banks}{/if}
                {#if s.skimFrom !== null} · {text.cleanup_skim_from.replace("{when}", fmt(s.skimFrom))}{/if}
                {#if d.kd_l_kg || d.koc_l_kg}
                  · {s.kd ? text.substance_kd.replace("{kd}", Math.round(s.kd).toLocaleString("en-US")) : s.withoutBed ? text.substance_no_bed : text.substance_no_kd}
                  {#if s.kd && s.withoutBed} · {text.substance_partial_bed}{/if}
                {/if}
              </div>
              {#if s.outfall}
                <div class="balance" role="note">{text.substance_outfall_share.replace("{flow}", m3s(s.outfall.flow)).replace("{pct}", s.outfall.channel > 0 ? (100 * s.outfall.flow / s.outfall.channel).toFixed(0) : "∞").replace("{channel}", m3s(s.outfall.channel))}</div>
              {/if}
              <div class="balance">
                {text.substance_water}:
                {Number.isFinite(s.water.temperature) ? `${s.water.temperature.toFixed(1)} °C` : text.substance_temperature_assumed.replace("{t}", String(ready.library?.fallback.temperature_c ?? 20))}{Number.isFinite(s.water.depth) ? `, ${s.water.depth.toFixed(1)} m ${text.substance_deep}` : ""}{Number.isFinite(s.water.speed) ? `, ${s.water.speed.toFixed(2)} m/s` : ""}{Number.isFinite(s.water.salinity) ? `, ${s.water.salinity.toFixed(1)} psu` : ""}
                {#if Object.keys(s.rates).length} · {text.substance_rates}: {#each Object.entries(s.rates) as [k, v], i}{i ? ", " : ""}{rateOf(k, v)}{/each}{/if}
                {#if s.saturation !== null} · {text.substance_saturation.replace("{mg}", s.saturation.toFixed(1))}{/if}
                {#if s.assumed.includes("no_depth")} · {text.substance_no_sag}{/if}
                · {text.substance_held}
              </div>
              {#if d.risk}
                <div class="balance">
                  {text.risk_where_fish}:
                  {#each s.risk as r, i}{i ? "; " : ""}{r.species}: {r.value > 0 ? `${r.value.toPrecision(2)} ${r.unit}` : text.risk_none} {r.kind === "tissue" ? text.risk_in_tissue : text.risk_in_water} ({text.risk_against.replace("{c}", `${r.criterion} ${r.unit}`)}{r.value > r.criterion ? `, ${text.risk_over}` : ""}){/each}
                  {#if !s.risk.length}{text.risk_no_forecast}{/if}
                  {#if s.riskWhat} · {s.riskWhat}{/if}
                  {#if d.risk.tissue && !s.risk.some((r) => r.kind === "tissue")} · {text.risk_needs_share}{/if}
                </div>
              {/if}
            {/if}
            {#if fickianM !== null}
              <div class="balance">{text.fickian_note.replace("{km}", fickianM >= 10_000 ? (fickianM / 1000).toFixed(0) : (fickianM / 1000).toFixed(1))} <a href={helpPage("pollutant")} target="_blank" rel="noopener" title={text.tip_help}>{text.help_more}</a></div>
            {/if}
          </div>
        </details>
      {/if}

      {#if versions && versions.list.length > 1 && versionShown}
        {@const shown = versionShown}
        {@const byDefault = versions.list.find((v) => v.id === versions!.default)}
        {@const reachWord = (r: string) => regionWord(region, `reach_${r}`) ?? r}
        {@const fieldWord = (f: string) => tip(`version_field_${f}`) ?? f}
        <details open={groupOpen.model} ontoggle={(e) => setGroup("model", e.currentTarget.open)}>
          <summary title={text.tip_group_model}>{text.group_model}</summary>
          <div class="group">
            <div class="row">
              <label class="field" title={text.tip_model_version}>{text.model_version}
                <select value={shown.id} title={shown.about} onchange={(e) => setVersion((e.target as HTMLSelectElement).value)}>
                  {#each versions.list as v}<option value={v.id} title={v.about}>{v.id === versions.default ? text.model_version_default.replace("{name}", v.name) : v.name}</option>{/each}
                </select>
              </label>
              {@render info("version", text.model_version, shown.about)}
            </div>
            {@render note("version", shown.about, "model_version")}
            {#if shown.own.length}
              <span class="unit">{(shown.id === versions.default ? text.model_version_own_default : text.model_version_own).replace("{layers}", ownLayers(shown, reachWord, fieldWord))}{shown.id !== versions.default && byDefault ? ` ${text.model_version_rest.replace("{name}", byDefault.name)}` : ""}</span>
            {/if}
          </div>
        </details>
      {/if}

      {#if !solverOnly(region)}
      <!-- The visitors' what-if menu (#159): the runner's ready-made what-ifs, opened when ready. -->
      <details open={groupOpen.whatifs} ontoggle={(e) => setGroup("whatifs", e.currentTarget.open)}>
        <summary title={text.tip_group_whatifs}>{text.group_whatifs}</summary>
        <div class="group">
          {#if groupOpen.whatifs}<WhatIfMenu {region} />{/if}
        </div>
      </details>

      {/if}
      <details open={groupOpen.water} ontoggle={(e) => setGroup("water", e.currentTarget.open)}>
        <summary title={text.tip_group_water}>{text.group_water}</summary>
        <div class="group">
          {#if ready && (ready.networks.length || ready.meshes.length)}
            <button title={text.tip_back_trace} onclick={startTracing}
              disabled={tracing || traceBusy || draft !== null || networksLoaded + meshesLoaded === 0}>{text.back_trace}</button>
          {/if}
          {#if waterSupportState === "ready"}<span class="note">{text.display_water_detail}</span>{/if}
          {#if missingInterfaces.length}
            <span class="note">{text.interface_support_detail}</span>
            {#each missingInterfaces as gap}
              <span class="note">{regionWord(region, `reach_${gap.from}`) ?? gap.from} → {regionWord(region, `reach_${gap.to}`) ?? gap.to}{gap.channels.length ? `: ${gap.channels.join(", ")}` : ""}</span>
            {/each}
          {/if}
          <label class="field" title={text.tip_colour_by}>{text.colour_by}
            <select value={layer} title={tip(`tip_layer_${layer}`)} onchange={(e) => setLayer((e.target as HTMLSelectElement).value as Layer)}>
              {#each LAYERS as l}<option value={l} title={tip(`tip_layer_${l}`)}>{key(`layer_${l}`)}</option>{/each}
            </select>
          </label>
          {#if legend(layer)}
            {@const lg = legend(layer)!}
            <div class="legend">
              <div class="bar" style={`background: ${lg.gradient}`}></div>
              <div class="ticks">{#each lg.ticks as [x, label]}<span style={`left: ${(x * 100).toFixed(1)}%`}>{label}</span>{/each}</div>
              <span class="unit">{lg.unit}{regionWord(region, `legend_${layer}`) ? ` · ${regionWord(region, `legend_${layer}`)}` : ""}{layer === "level" && floodFile ? ` · ${text.legend_flood_red}` : ""}</span>
            </div>
          {:else if layer === "plain"}
            <span class="unit">{text.legend_plain}{floodFile ? ` ${text.legend_flood_red}` : ""}</span>
          {/if}
          <span class="unit" title={text.volume_key_title}>● {text.volume_tier_small} · ▲ {text.volume_tier_medium} · ■ {text.volume_tier_large}</span>
          {#if ready.depthLayers.length && (layer === "temperature" || layer === "salinity")}
            <div class="row">
              <label class="field" title={text.tip_depth_in_bay}>{text.depth_in_bay}
                <select value={depth === null ? "" : String(depth)} title={depth === null ? text.tip_depth_mean : tip(`tip_depth_${ready.depthLayers[depth]}`)} onchange={(e) => { const v = (e.target as HTMLSelectElement).value; setDepth(v === "" ? null : Number(v)); }}>
                  <option value="" title={text.tip_depth_mean}>{text.depth_mean}</option>
                  {#each ready.depthLayers as name, k}<option value={String(k)} title={tip(`tip_depth_${name}`)}>{key(`depth_${name}`)}</option>{/each}
                </select>
              </label>
              {#if depth !== null}{@render info("depth", text.depth_in_bay, text.depth_note)}{/if}
            </div>
            {#if depth !== null}{@render note("depth", text.depth_note, "depth_in_bay")}{/if}
          {/if}
          {#if ready.views && !phone}
            <div class="row">
              <label class="field" title={text.tip_currents_in_bay}>{text.currents_in_bay}
                <select value={currents} title={[text.tip_currents_mean, text.tip_currents_surface, text.tip_currents_bed][currents - 1]} onchange={(e) => setCurrents(Number((e.target as HTMLSelectElement).value))}>
                  <option value={1} title={text.tip_currents_mean}>{text.currents_mean}</option>
                  <option value={2} title={text.tip_currents_surface}>{text.currents_surface}</option>
                  <option value={3} title={text.tip_currents_bed}>{text.currents_bed}</option>
                </select>
              </label>
              {#if currents !== 1}{@render info("currents", text.currents_in_bay, text.currents_note)}{/if}
            </div>
            {#if currents !== 1}{@render note("currents", text.currents_note, "currents")}{/if}
          {:else if ready.views && phone}
            <span class="unit">{text.currents_not_on_phone}</span>
          {/if}
          <div class="row" role="radiogroup" aria-label={text.flow_as}>
            <span class="label" title={text.tip_flow_as}>{text.flow_as}</span>
            <label title={text.tip_flow_moment}><input type="radio" name="flow" title={text.tip_flow_moment} checked={!netFlow} onchange={() => setFlow(false)} /> {text.flow_moment}</label>
            <label title={text.tip_flow_net}><input type="radio" name="flow" title={text.tip_flow_net} checked={netFlow} onchange={() => setFlow(true)} /> {text.flow_net}</label>
            {#if netFlow}{@render info("flow", text.flow_net, text.flow_net_note)}{/if}
          </div>
          {#if netFlow}{@render note("flow", text.flow_net_note, "flow")}{/if}
        </div>
      </details>

      {#if overlays || floodFile || hasUnmodelled}
        <details open={groupOpen.show} ontoggle={(e) => setGroup("show", e.currentTarget.open)}>
          <summary title={text.tip_group_show}>{text.overlays}</summary>
          <div class="group">
            <div class="checks">
              {#if x2}{@render check(text.overlay_x2, text.tip_x2, showX2, (on) => toggle("x2", on))}{/if}
              {#if overlays}{@render check(text.overlay_stations, text.tip_stations, showStations, (on) => toggle("stations", on))}{/if}
              {#if overlays?.landmarks?.length}{@render check(text.overlay_landmarks, text.tip_landmarks, showLandmarks, (on) => toggle("landmarks", on))}{/if}
              {#if overlays?.structures?.length}{@render check(text.overlay_structures, text.tip_structures, showStructures, (on) => toggle("structures", on))}{/if}
              {#if floodFile}{@render check(text.overlay_flood, text.tip_flood, showFlood, toggleFlood)}{/if}
              {#if hasUnmodelled}{@render check(text.overlay_unmodelled, text.tip_unmodelled, showUnmodelled, toggleUnmodelled)}{/if}
            </div>
            {#if catchment}
              <div class="row">
                <label class="field" title={text.tip_catchment}>{text.catchment}
                  <select value={catchmentLag === null ? "" : String(catchmentLag)} title={catchmentLag === null ? text.tip_catchment : text.tip_catchment_lag.replace("{h}", String(catchmentLag))} onchange={(e) => { const v = (e.target as HTMLSelectElement).value; setCatchmentLag(v === "" ? null : Number(v)); }}>
                    <option value="" title={text.tip_catchment_off}>{text.catchment_off}</option>
                    {#each catchment.c.lags_h ?? [] as lag}<option value={String(lag)} title={text.tip_catchment_lag.replace("{h}", String(lag))}>{text.catchment_lag.replace("{h}", String(lag))}</option>{/each}
                  </select>
                </label>
                {#if catchmentNote}{@render info("catchment", text.catchment, catchmentNote)}{/if}
              </div>
              {#if catchmentNote}{@render note("catchment", catchmentNote, "catchment")}{/if}
            {/if}
            {#if timeScaleMaps.length}
              <div class="row">
                <label class="field" title={text.tip_timescales_map}>{text.timescales_map}
                  <select value={timeScaleShown} title={text.tip_timescales_map} onchange={(e) => setTimeScales((e.target as HTMLSelectElement).value)}>
                    <option value="" title={text.tip_catchment_off}>{text.catchment_off}</option>
                    {#each timeScaleTides as tide}{#each timeScaleFields as field}<option value={`${tide}:${field}`}>{text.timescales_map_option.replace("{tide}", key(`timescales_map_tide_${tide}`)).replace("{field}", key(`timescales_map_field_${field}`))}</option>{/each}{/each}
                  </select>
                </label>
                {#if timeScaleNote}{@render info("timescales-map", text.timescales_map, timeScaleNote)}{/if}
              </div>
              {#if timeScaleNote}{@render note("timescales-map", timeScaleNote, "timescales")}{/if}
            {/if}
            {#if showX2 && x2Now}
              <div class="row">
                <span class="unit">{#if x2Now.km !== null}{text.x2_at.replace("{km}", x2Now.km.toFixed(1))}{:else}{key(`x2_${x2Now.outside}`)}{/if} <a href={helpPage("x2")} target="_blank" rel="noopener" title={text.tip_help}>{text.help_more}</a></span>
                {#if x2Check}{@render info("x2", text.overlay_x2, x2Check)}{/if}
              </div>
              {#if x2Check}{@render note("x2", x2Check, "x2")}{/if}
            {/if}
            {#if showStations}
              <div class="row"><span class="unit">{text.overlay_stations}</span>{@render info("stations", text.overlay_stations, text.stations_note)}</div>
              {@render note("stations", text.stations_note, "stations")}
            {/if}
            {#if showStructures}
              <div class="row">
                <span class="legend swatches">{#each Object.entries(STRUCTURE_COLOUR) as [k, c]}<span><i style={`background: ${c}`}></i>{key(`structure_${k}`)}</span>{/each}</span>
                {@render info("structures", text.overlay_structures, text.structures_note)}
              </div>
              {@render note("structures", text.structures_note, "structures")}
            {/if}
            {#if floodFile && showFlood}
              {@const floodNote = text.flood_note.replace("{km}", String(Math.round(floodFile.stretch_m / 1000)))}
              <div class="row">
                <span class="legend swatches">{#each FLOOD_SHORE as c, k}<span><i style={`background: ${c}`}></i>{key(`flood_cat_${k}`)}</span>{/each}</span>
                {@render info("flood", text.overlay_flood, floodNote)}
              </div>
              {@render note("flood", floodNote, "flood")}
              {#if floodFile.land?.cells.length}
                <div class="row">
                  <span class="legend swatches"><span class:alert={landNow > 0}><i class="sq" style={`background: ${FLOOD_LAND}`}></i>{text.flood_land_short}</span></span>
                  {@render info("land", text.flood_land_short, text.flood_land_note, landNow > 0)}
                </div>
                {@render note("land", text.flood_land_note, "flood")}
              {/if}
            {/if}
          </div>
        </details>
      {/if}

      {#if seabed}
        <details open={groupOpen.seabed} ontoggle={(e) => setGroup("seabed", e.currentTarget.open)}>
          <summary title={text.tip_group_seabed}>{text.seabed}</summary>
          <div class="group">
            <div class="checks">
              {@render check(text.seabed_relief, text.tip_seabed_relief, seabedOn.relief, (on) => toggleSeabed("relief", on))}
              {@render check(text.seabed_shade, text.tip_seabed_shade, seabedOn.shade, (on) => toggleSeabed("shade", on))}
              {@render check(text.seabed_isobaths, text.tip_seabed_isobaths, seabedOn.isobaths, (on) => toggleSeabed("isobaths", on))}
              {#if seabed.model_bed?.features.length}{@render check(text.seabed_model_bed, text.tip_seabed_model_bed, seabedOn.model_bed, (on) => toggleSeabed("model_bed", on))}{/if}
            </div>
            {#if seabedOn.relief}
              <span class="legend swatches">{#each seabedLegend(flavor) as [d, c]}<span><i class="sq" style={`background: ${c}`}></i>{d}</span>{/each}<span class="unit">{text.seabed_legend}</span></span>
            {/if}
            {#if seabedOn.relief || seabedOn.shade || seabedOn.isobaths}
              <div class="row">
                <span class="unit">{depthHere ? depthText(depthHere) : text.seabed_readout_none}</span>
                {@render info("seabed", text.seabed, text.seabed_note)}
              </div>
              {@render note("seabed", text.seabed_note, "seabed_relief")}
            {/if}
            {#if seabedOn.model_bed && seabed.model_bed}
              {@const bedNote = text.seabed_model_bed_note.replace("{margin}", String(seabed.model_bed.margin_m))}
              <div class="row">
                <span class="legend swatches"><span><i class="sq" style={`background: ${MODEL_BED_COLOUR.deeper}`}></i>{text.seabed_deeper}</span><span><i class="sq" style={`background: ${MODEL_BED_COLOUR.shallower}`}></i>{text.seabed_shallower}</span></span>
                {@render info("bed", text.seabed_model_bed, bedNote)}
              </div>
              {@render note("bed", bedNote, "seabed_model_bed")}
            {/if}
          </div>
        </details>
      {/if}

      {#if charts}
        <details open={groupOpen.charts} ontoggle={(e) => setGroup("charts", e.currentTarget.open)}>
          <summary title={text.tip_group_charts}>{text.charts}</summary>
          <div class="group">
            <div class="checks">
              {#each chartParts(charts) as cp}{@render check(key(`chart_${cp}`), key(`tip_chart_${cp}`), chartOn[cp], (on) => toggleChart(cp, on))}{/each}
              {#if chartOn.lanes || chartOn.wrecks || chartOn.sanctuary}{@render info("charts", text.charts, text.chart_note)}{/if}
            </div>
            {#if chartOn.lanes || chartOn.wrecks || chartOn.sanctuary}{@render note("charts", text.chart_note, "g-charts")}{/if}
          </div>
        </details>
      {/if}

      <details open={groupOpen.style} ontoggle={(e) => setGroup("style", e.currentTarget.open)}>
        <summary title={text.tip_group_style}>{text.map_style}</summary>
        <div class="group">
          <div class="checks" role="radiogroup" aria-label={text.map_style}>
            <label title={text.tip_map_dark}><input type="radio" name="map-style" title={text.tip_map_dark} checked={flavor === "dark"} onchange={() => setStyle("dark")} /> {text.map_dark}</label>
            <label title={text.tip_map_light}><input type="radio" name="map-style" title={text.tip_map_light} checked={flavor === "light"} onchange={() => setStyle("light")} /> {text.map_light}</label>
          </div>
        </div>
      </details>

      <p class="updated">{text.updated}: {fmt(ready.now)}</p>
    </aside>
  {/if}
</div>

<style>
  :global(html, body, #app) { margin: 0; height: 100%; font-family: system-ui, sans-serif; color: var(--ink); background: var(--ground); }
  .app { position: relative; height: 100%; overflow: hidden; --drawer-w: 21rem; }
  .map { position: absolute; inset: 0; }
  .map.placing { cursor: crosshair; }
  header { position: absolute; top: 12px; left: 12px; background: var(--ground-veil); padding: 8px 12px; border-radius: 8px; max-width: 28rem; display: flex; gap: 10px; align-items: flex-start; transition: padding 0.14s ease, border-radius 0.14s ease; }
  header.collapsed { padding: 5px; border-radius: 28px 28px 12px 12px; max-width: none; gap: 0; }
  .brand-badge { display: flex; flex-direction: column; align-items: center; gap: 4px; flex: none; }
  .logo-btn { background: transparent; border: none; padding: 0; border-radius: 50%; display: inline-flex; cursor: pointer; }
  .logo { width: 48px; height: 48px; border-radius: 50%; background: var(--polar-cathode); flex: none; display: block; }
  .brand-toggle { font-size: 0.67rem; line-height: 1.1; padding: 2px 7px; border-radius: 999px; white-space: nowrap; opacity: 0.9; }
  .brand-toggle.has-notice { border-color: var(--warn-on-dark); color: var(--warn-on-dark); }
  .brand-body { min-width: 0; }
  .volume-key { align-self: flex-start; background: var(--ground-veil); padding: 3px 9px; border-radius: 999px; display: inline-flex; flex-wrap: wrap; gap: 6px 11px; align-items: center; font-size: 0.71rem; opacity: 0.88; }
  .volume-key span { display: inline-flex; align-items: center; gap: 4px; white-space: nowrap; }
  h1 { font-size: 1.05rem; margin: 0; }
  .disclaimer { font-size: 0.75rem; opacity: 0.8; margin: 4px 0 0; }
  .pages { font-size: 0.75rem; margin: 4px 0 0; display: flex; gap: 0.25rem 0.65rem; flex-wrap: wrap; }
  .forecast-notice { color: #ffe49c; font-weight: 600; }
  .release-line { font-size: 0.72rem; margin: 3px 0 0; opacity: 0.9; }
  .whatif { font-size: 0.75rem; margin: 6px 0 0; padding: 4px 6px; border-left: 3px solid var(--warn-on-dark); }
  .whatif a { margin-left: 0.6rem; }
  .whatif ul { margin: 2px 0 0; padding-left: 1rem; max-height: 6rem; overflow: auto; }
  .whatif .not, .whatif .assume { opacity: 0.75; }

  /* The foot: a release being placed, over the time strip. */
  header, .dock, .drawer { z-index: 3; } /* over the map's own controls */
  .dock { position: absolute; left: 12px; right: 12px; bottom: 12px; display: flex; flex-direction: column; gap: 8px; font-size: 0.85rem; pointer-events: none; }
  .dock > * { pointer-events: auto; }
  .strip { background: var(--ground-veil-strong); padding: 6px 10px; border-radius: 8px; display: flex; flex-wrap: wrap; gap: 6px 12px; align-items: center; }
  .error { color: var(--warn-on-dark); }
  .modes, .play, .actions, .release { display: flex; gap: 6px; flex-wrap: wrap; align-items: center; }
  .time { flex: 1 1 14rem; display: flex; flex-direction: column; justify-content: center; min-width: 8rem; }
  .time input { width: 100%; min-width: 0; appearance: none; height: 6px; border-radius: 3px; margin: 0; }
  /* Days over the slider: inset by half the thumb, so a tick sits where the thumb would. */
  .days { position: relative; height: 15px; margin: 0 8px 2px; font-size: 0.68rem; line-height: 1; color: var(--ink-muted); font-variant-numeric: tabular-nums; }
  .days .tick { position: absolute; bottom: -5px; width: 1px; height: 6px; background: currentColor; opacity: 0.7; transform: translateX(-0.5px); }
  .days .date { position: absolute; bottom: 3px; transform: translateX(-50%); white-space: nowrap; }
  .days .nowmark { position: absolute; bottom: -6px; width: 2px; height: 9px; background: var(--reticle-glow); transform: translateX(-1px); border-radius: 1px; }
  .playbtn { display: inline-flex; align-items: center; justify-content: center; min-width: 2.2rem; }
  .when { font-size: 0.8rem; white-space: nowrap; font-variant-numeric: tabular-nums; }
  .actions { margin-left: auto; }
  .menu-button { display: inline-flex; gap: 6px; align-items: center; }
  .menu-button svg { flex: none; }
  .panel { background: var(--ground-veil-strong); padding: 10px 12px; border-radius: 8px; max-height: 38vh; overflow-y: auto; box-sizing: border-box; }
  .release { align-self: flex-start; max-width: min(60rem, 100%); }
  .release label, .release select { max-width: 100%; }
  .app.menu-open .release { max-width: min(60rem, calc(100% - var(--drawer-w) - 12px)); }
  .faint { opacity: 0.7; }

  /* The display menu: a drawer at the right, above the strip. */
  .drawer { position: absolute; top: 12px; right: 12px; max-height: calc(100% - var(--strip-h) - 32px); width: var(--drawer-w); box-sizing: border-box; overflow-y: auto; overscroll-behavior: contain; background: var(--ground-veil-strong); border-radius: 8px; padding: 4px 12px 10px; font-size: 0.85rem; }
  .drawer[hidden] { display: none; }
  .drawer-head { display: flex; justify-content: space-between; align-items: center; position: sticky; top: -4px; background: var(--ground); margin: -4px -12px 0; padding: 6px 8px 6px 12px; z-index: 1; }
  .drawer-head h2 { font-size: 0.95rem; margin: 0; }
  .drawer-head .help { margin: 0 8px 0 auto; font-size: 0.78rem; text-decoration: none; border: 1px solid var(--control-edge); background: var(--control); border-radius: 6px; padding: 3px 8px; white-space: nowrap; }
  .drawer-head .help:hover { text-decoration: underline; }
  .drawer-head .help:focus-visible { outline: 2px solid var(--chosen-edge); outline-offset: 1px; }
  .close { font-size: 1.1rem; line-height: 1; padding: 2px 8px; }
  details { border-top: 1px solid var(--control); }
  summary { cursor: pointer; font-weight: 600; padding: 8px 0; list-style: none; display: flex; align-items: center; gap: 6px; }
  summary::-webkit-details-marker { display: none; }
  summary::before { content: ""; width: 0; height: 0; border-left: 5px solid currentColor; border-top: 4px solid transparent; border-bottom: 4px solid transparent; transition: transform 0.15s; opacity: 0.8; }
  details[open] > summary::before { transform: rotate(90deg); }
  summary:focus-visible { outline: 2px solid var(--chosen-edge); outline-offset: 1px; }
  .group { display: grid; gap: 8px; padding: 0 0 12px; }
  .field { display: grid; gap: 3px; flex: 1; min-width: 0; }
  .field select { width: 100%; padding: 3px 4px; }
  .row { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
  .row .field + .i { align-self: flex-end; margin-bottom: 3px; }
  .row > .label { flex-basis: 100%; }
  .row > .unit { flex: 1; }
  .checks { display: flex; flex-wrap: wrap; gap: 6px 14px; align-items: center; }
  .checks label, .row label { display: inline-flex; gap: 4px; align-items: center; }
  .row label.field { display: grid; }
  .updated { font-size: 0.72rem; opacity: 0.75; margin: 4px 0 0; border-top: 1px solid var(--control); padding-top: 8px; }
  .wide { overflow-x: auto; }

  /* An "i" and its note. */
  .i { width: 1.3rem; height: 1.3rem; flex: none; padding: 0; border-radius: 50%; font: italic 700 0.78rem/1 Georgia, "Times New Roman", serif; display: inline-flex; align-items: center; justify-content: center; }
  .i.on { background: var(--chosen); border-color: var(--chosen-edge); }
  .i.alert { border-color: var(--warn-on-dark); color: var(--warn-on-dark); }
  .tip { margin: 0; font-size: 0.75rem; line-height: 1.4; background: var(--control); border-radius: 6px; padding: 6px 8px; }
  .tip[hidden] { display: none; }

  button { background: var(--control); color: inherit; border: 1px solid var(--control-edge); border-radius: 6px; padding: 4px 10px; cursor: pointer; font: inherit; }
  button.on, button.go { background: var(--chosen); border-color: var(--chosen-edge); }
  button:focus-visible, select:focus-visible, input:focus-visible, :global(header a:focus-visible) { outline: 2px solid var(--chosen-edge); outline-offset: 1px; }
  select, input[type="number"] { background: var(--control); color: var(--ink); border: 1px solid var(--control-edge); border-radius: 4px; font: inherit; }
  :global(.panel a), :global(header a), :global(.drawer a), :global(.maplibregl-popup-content a) { color: var(--link-on-dark); }
  button:disabled { opacity: 0.45; cursor: default; }
  input[type="number"] { width: 5rem; }
  .balance, .note { font-size: 0.75rem; opacity: 0.85; }
  :global(.unmodelled-connection) { background: var(--ground); color: var(--ink); border: 1px dashed var(--control); border-radius: 4px; padding: 2px 5px; font: 11px system-ui; cursor: pointer; }
  .legend { display: grid; gap: 2px; min-width: 0; }
  .legend .bar { height: 8px; border-radius: 4px; }
  .legend .ticks { position: relative; height: 1em; font-size: 0.7rem; margin: 0 0.8rem; }
  .legend .ticks span { position: absolute; transform: translateX(-50%); white-space: nowrap; }
  .unit { font-size: 0.72rem; opacity: 0.8; }
  .alert { color: var(--warn-on-dark); font-weight: 600; }
  .swatches { display: flex; flex-wrap: wrap; gap: 4px 10px; font-size: 0.75rem; flex: 1; }
  :global(.station table) { border-collapse: collapse; margin-top: 4px; font-size: 0.8rem; }
  :global(.station td) { padding: 1px 6px 1px 0; }
  :global(.station .site), :global(.station .age), :global(.station .model), :global(.station p) { opacity: 0.7; font-size: 0.75rem; }
  :global(.station p) { margin: 4px 0 0; }
  :global(.station p.state) { opacity: 1; font-size: 0.8rem; }
  :global(.maplibregl-popup-content) { background: var(--ground); color: var(--ink); }
  :global(.maplibregl-popup-tip) { border-top-color: var(--ground) !important; border-bottom-color: var(--ground) !important; }
  .swatches i { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 4px; vertical-align: -1px; }
  .swatches i.sq { border-radius: 2px; }
  .phases { border-collapse: collapse; font-size: 0.72rem; margin: 4px 0; }
  .trace { display: flex; flex-direction: column; gap: 4px; align-self: flex-start; max-width: min(60rem, 100%); max-height: 45vh; overflow: auto; font-size: 0.8rem; }
  .app.menu-open .trace { max-width: min(60rem, calc(100% - var(--drawer-w) - 12px)); }
  .trace-head { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
  .trace .lags { display: flex; gap: 4px; flex-wrap: wrap; }
  .trace .lags button.on { outline: 2px solid currentColor; }
  .trace-cols { display: flex; gap: 18px; flex-wrap: wrap; }
  .trace-cols ul { margin: 2px 0 0; padding-left: 1.1rem; }
  .trace .swatch { display: inline-block; width: 10px; height: 10px; border-radius: 50%; vertical-align: middle; }
  .phases th, .phases td { padding: 1px 6px 1px 0; text-align: left; }

  /* The map's own controls kept clear of the strip and the drawer. */
  .app :global(.maplibregl-ctrl-bottom-right), .app :global(.maplibregl-ctrl-bottom-left) { bottom: calc(var(--strip-h) + 16px); }
  .app.menu-open :global(.maplibregl-ctrl-top-right), .app.menu-open :global(.maplibregl-ctrl-bottom-right) { right: calc(var(--drawer-w) + 12px); }

  /* A phone: the menu is a sheet from the foot, over the strip; the strip folds into rows. */
  @media (max-width: 700px) {
    header { top: 8px; left: 8px; box-sizing: border-box; max-width: calc(100% - 64px); padding: 6px 10px; gap: 8px; }
    .logo { width: 34px; height: 34px; }
    h1 { font-size: 0.95rem; }
    .disclaimer, .pages { font-size: 0.7rem; }
    .dock { left: 8px; right: 8px; bottom: 8px; gap: 6px; }
    .strip { padding: 6px 8px; gap: 6px 8px; }
    .modes { flex: 1 1 100%; flex-wrap: nowrap; }
    .modes button { flex: 1; padding: 4px 4px; white-space: nowrap; }
    .time { flex: 1 1 100%; order: 1; }
    .when { order: 2; font-size: 0.72rem; white-space: normal; flex: 1 1 8rem; }
    .play { order: 3; }
    .speed { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
    .actions { order: 4; }
    .release, .app.menu-open .release { max-width: 100%; max-height: 40vh; }
    .drawer { top: auto; left: 8px; right: 8px; width: auto; bottom: calc(var(--dock-h) + 14px); max-height: min(46vh,calc(100% - var(--dock-h) - 24px)); border-radius: 12px; }
    .app.menu-open :global(.maplibregl-ctrl-top-right) { right: 0; }
    .app.menu-open :global(.maplibregl-ctrl-bottom-right) { right: 0; }
    .app :global(.maplibregl-ctrl-bottom-right), .app :global(.maplibregl-ctrl-bottom-left) { bottom: calc(var(--dock-h) + 10px); }
  }
</style>
