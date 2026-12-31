// The compute host: runs the compute engine (WebAssembly) in a web worker, the
// engine's background thread (specification section 4.2). It fetches the
// published field files itself and answers the UI's requests with snapshots.
// No drawing happens here.
//
// A region has a river reach (a line) and may have network reaches (a tidal
// delta) and mesh reaches (a bay). Each has its own engine; they run in step,
// a few minutes of model time at a time, and pass parcels between them where
// the index joins them (specification 7.4): from the river's end into a
// network at a junction; between a network and a mesh both ways, where the
// mesh covers some of the network's channels; and from a network's pumps into
// the canals they feed, a network of their own (index.json `handoffs`). Each
// parcel belongs to one reach at a time, with its mass, so the total balances.

import init, { Engine, MeshEngine, NetworkEngine, PoolBanks, Region, Substance, arrhenius, bacteria_die_off, burial_rate, effective_recovery, evaporated_fraction, oil_emulsion_onset, oxygen_saturation, reaeration } from "./pkg/fdmr_wasm.js";
import { availableAt, tidalWindow, type TidalWindow } from "../compute-interface/tidal";
import { AHEAD_S, BEHIND_S, DAY, DayFiles, SHOWN_S, dayStart, held, stores } from "./days";
import { CHANNEL_WINDOW_S, channelTimes, outfallFlows, outfallSaid, type Outfall } from "./outfall";
import { groundCells, wetCells, type GroundCell } from "../compute-interface/floodplain";
import { bedCoefficient, bindingReport } from "./sediment";
import { frameTransfers } from "./frameTransfers";
import { riverEntry, type RiverEntry } from "./riverEntry";
import { formatProblem, type FloodFile, type Index, type LineGeometry, type MeshGeometry, type NetworkGeometry, type Waves } from "../compute-interface/format";
import type { BackLag, BackSource, BackTrace, Frame, Layer, LineFrame, MassBalance, MeshFrame, NetworkFrame, Places, Reply, Request, Risk, SubstanceDef, SubstanceFrame, SubstanceLibrary, TimeScales, Words } from "../compute-interface/messages";

interface MeshRelease {
  triangle: number;
  w1: number;
  w2: number;
  start: number;
  duration: number;
  mass: number;
  substance: Substance;
  parcels: number;
  /** The currents it moves in (#111; the release message's `view`). */
  view: number;
}
interface RiverRelease {
  x: number;
  start: number;
  duration: number;
  mass: number;
  substance: Substance;
}
interface NetRelease {
  element: number;
  fraction: number;
  start: number;
  duration: number;
  mass: number;
  substance: Substance;
  parcels: number;
  /** Sticks to sediment: partition coefficient, L/kg. */
  kd?: number | null;
}

const PARCELS_PER_RELEASE = 20_000;
// Flow particles per km² of water surface, the same in every reach, so
// that the water looks the same on both sides of a join: before 26
// Nov 2026 the Delta's channels held about six times the Bay's density and its
// particles ran into the Bay's sparse field in single file.
const PARTICLES_PER_KM2 = 8;
// 1D river & channel networks use a lighter per-km² density and gentler minimum
// counted width so narrow channels flow as readable streams instead of solid ribbons
// next to open 2D bays (which carry larger-volume ▲ and ■ markers).
const CHANNEL_PARTICLES_PER_KM2 = 3.2;
// Sublinear scaling and cap for large coastal/ocean meshes so decorative ambient
// markers never force 100k+ per-frame barycentric walks that the screen thins out.
// Scientific spill parcels (PARCELS_PER_RELEASE) are completely unaffected.
const DENSE_MESH_KM2 = 750;
const MAX_MESH_FLOW_PARTICLES = 10_000;
function meshFlowParticles(areaM2: number): number {
  const km2 = Math.max(0, areaM2) / 1e6;
  if (km2 <= DENSE_MESH_KM2) return Math.round(PARTICLES_PER_KM2 * km2);
  const dense = PARTICLES_PER_KM2 * DENSE_MESH_KM2;
  const graded = dense + 1400 * Math.log1p((km2 - DENSE_MESH_KM2) / DENSE_MESH_KM2);
  return Math.min(MAX_MESH_FLOW_PARTICLES, Math.round(graded));
}
// In particle numbers, a channel counts as at least this wide, m, so that the
// narrow sloughs still show their water moving (issue #3). Drawn, its
// particles still sit within its own width.
const MIN_COUNTED_WIDTH_M = 45;
// A network without channel widths (an older publication) is seeded by volume, with this many.
const NETWORK_PARTICLES = 2_600;
// Spreading in the network's channels, m²/s. Checked 25 Nov 2026 against DSM2's
// own transport (QUAL) with a pulse released at the network's main inflow
// (tools/pulse_check.py; docs/history.md, network tracer): at 50 the tracer matches
// QUAL's arrival, spread and peak at five channels across the network; 10 and
// 200 are clearly worse, 30 and 80 about as good.
const NETWORK_DISPERSION = 50;
// Horizontal diffusivity on a mesh reach, m²/s. It stands for mixing the
// depth-averaged mesh does not resolve, the sum of two parts, worked out on the
// Bay's own mesh and currents (25 Nov 2026, the 14 days published, by water area):
// - eddies smaller than a node's own patch of water (median 620 m across): Okubo's
//   K = 0.0103 L^1.15 (cgs), median 0.34 m²/s (Okubo 1971, Deep-Sea Research 18: 789-802; ref:okubo1971);
// - the spreading of the vertical shear the depth average hides: Elder's
//   K = 5.93 H u*, with u* = √Cd |u| and Cd = 0.0025, at every node's depth and
//   current, averaged over the tides: median 0.74 m²/s (Elder 1959, J. Fluid
//   Mech. 5: 544-560, ref:elder1959; Fischer et al. 1979, Mixing in Inland and Coastal
//   Waters, ref:fischer1979).
// The sum's median by water area is 1.1 m²/s (mean 1.35). Elder's part acts
// along the flow, so as an even spreading this errs toward too much across it.
// Used only where a mesh publishes no diffusivity of its own: the Bay's
// publisher now works out the same two parts at every node
// (fdmr_plugins.fvcom.mesh.diffusivity, geometry `diffusivity_m2s`; #10).
const MESH_DIFFUSIVITY = 1.1;
// River water above the Delta, for the salinity layer: shown in the Venice
// System's fresh class (below 0.5 psu; layers.ts), as a class, not a measurement.
const RIVER_SALINITY_PSU = 0.1;

let engine: Engine | null = null;
let days: DayFiles | null = null;
/** The main river's water-quality day files (its temperature), once a layer needs them. */
let riverQuality: DayFiles | null = null;
let starts = new Float64Array();
let ends = new Float64Array();
/** Each river element's published distance below a release before Fischer's dispersion holds, m. */
let fickian: (number | null)[] = [];
/** The main river's element widths, m, where published (the engine's shear spreading, #29). */
let riverWidths: Float64Array | null = null;
/** That distance for the latest river release, m, or null (a network or mesh release, or none). */
let releaseFickian: number | null = null;
let particles = 0;
let riverReleases: RiverRelease[] = [];
let certainty: number[] = [];
let start = 0;
let step = 900;
let now = 0;
/** The last published step, s (the timeline's end). */
let timelineEnd = Infinity;
let index: Index | null = null;
let cycleUrl = "";
let layer: Layer = "plain";
/** Flow particles on the tidally filtered flow (net flow) rather than the instant flow. */
let netFlow = false;
let riverId = "river";
/** Every reach together (fdmr-wasm `Region`, fdmr_compute::region): it steps
 * them, passes parcels and flow particles across every join and keeps their
 * one mass balance (#60). The worker only says where the joins are. */
let region: Region | null = null;

interface Net {
  window: TidalWindow | null;
  id: string;
  topo: {
    up: Uint32Array;
    down: Uint32Array;
    length: Float64Array;
    nodes: number;
    sea: Uint32Array;
    pools: number;
    linkPool: Uint32Array;
    linkNode: Uint32Array;
  };
  channels: DayFiles;
  nodeDays: DayFiles;
  linkDays: DayFiles | null;
  /** Receiving channel and distance from its head at each river junction. */
  entries: Map<string, RiverEntry>;
  releases: NetRelease[];
  engine: NetworkEngine | null;
  days: string[];
  /** Water-quality day files, fetched when a layer first needs them. */
  quality: DayFiles | null;
  /** Each channel's water-surface width, m, if published. */
  widths: Float64Array | null;
  /** Each channel's bank type by its place in the library (-1: untyped) and its own Manning's n, where any is typed (#139). */
  banks: { types: Int32Array; manning: Float64Array } | null;
  /** Each pool's water surface, m² (flooded islands, forebays): flow particles live there too. */
  poolAreas: Float64Array;
  ground: GroundCell[];
  /** Each pool's id, in the engine's order. */
  poolIds: string[];
  /** Each pool's mapped water as flat (lon, lat) points, if published: its particles drift over it. */
  poolWater: (Float64Array | null)[];
  /** How many flow particles it carries. */
  count: number;
  /** Canals: what reaches it is pumped out of another network. */
  canal: boolean;
  /** Each named export's junction, or pool after the junctions (as the engine counts them). */
  exportAt: Map<string, number>;
  /** Each junction id's index. */
  nodeIndex: Map<number, number>;
  /** Where each of its outlets leads (set_outlets order): a network and its junction index. */
  outlets: { to: string; node: number }[];
}
const nets: Net[] = [];
let poolBanks: { reaches: Set<string>; banks: PoolBanks | null } | null = null;

function setPoolMotion(net: Net, ne: NetworkEngine): void {
  // The network and map arrive independently. Until a declared map arrives,
  // seed the original pool points without letting the random walk escape.
  const mixing = index?.display_water && !poolBanks ? 0 : MESH_DIFFUSIVITY;
  if (poolBanks?.banks && poolBanks.reaches.has(net.id)) ne.set_pool_banks(poolBanks.banks);
  net.poolWater.forEach((w, q) => {
    if (w) ne.set_pool_water(q, w, mixing);
  });
}

/** Another river reach (a tributary from its dam), run like the main river. */
interface Line {
  id: string;
  /** Water-quality day files (temperature), once a layer needs them. */
  quality: DayFiles | null;
  starts: Float64Array;
  ends: Float64Array;
  fickian: (number | null)[];
  /** Element widths, m, where published. */
  widths: Float64Array | null;
  days: DayFiles;
  releases: RiverRelease[];
  engine: Engine | null;
  count: number;
  /** Its days, by name: its own time block's, else the cycle's. */
  dayNames: string[];
}
const lines: Line[] = [];

interface Mesh {
  id: string;
  x: Float64Array;
  y: Float64Array;
  depth: Float64Array;
  /** Each node's horizontal diffusivity, m²/s, or null for MESH_DIFFUSIVITY everywhere. */
  diffusivity: Float64Array | null;
  triangles: Uint32Array;
  open: Uint32Array;
  handoff: Uint32Array;
  handoffId: Uint32Array;
  /** The reach each handoff id leads to. */
  handoffTo: string[];
  days: DayFiles;
  releases: MeshRelease[];
  engine: MeshEngine | null;
  dayNames: string[];
  quality: DayFiles | null;
  /** Its fields in layers, where it publishes them (index.json `layered`), and their day files once a layer is shown. */
  layered: { fields: string[]; days: string[]; count: number } | null;
  layers: DayFiles | null;
  /** The days it publishes its currents in views (index.json `views`, #111), and their files once needed. */
  viewDays: string[] | null;
  views: DayFiles | null;
  /** What floats needs (#114): the wind's days and files, the waves' file, and its typed shores. */
  windDays: string[] | null;
  wind: DayFiles | null;
  wavesFile: string | null;
  waves: Waves | null;
  shores: { edges: Uint32Array; types: Uint8Array } | null;
  /** The mouth (#114): its name and its triangles inside it; the estuary's bays (#197): their names and
   * each triangle's (1 for the first, 0 for none). */
  mouth: { name: string; inside: Uint8Array; bays: { names: string[]; of: Uint8Array } | null } | null;
  /** Tidal marsh and flats beside it (#134), as `MeshEngine.set_storage` takes them. */
  storage: { nodes: Uint32Array; reach: Float64Array; rows: Uint32Array; levels: Float64Array; volumes: Float64Array } | null;
}
/** The areas the parcels' visits are kept for, by area number (`planAreas`, #197). */
let areas: TimeScales["area"][] = [];
/** How many areas the engine keeps (fdmr_math::visits::AREAS), and the numbers `Region.visits` gives an area. */
const AREAS = 8;
const VISIT_FIELDS = 12;
/** Named beaches, at their nearest node's place in each mesh's coordinates (#114). */
let beaches: { name: string; x: number; y: number; d: number }[] = [];
/** The beaches spills.json names (#114), once fetched. */
let beachSites: { name: string; lon: number; lat: number }[] | null = null;
let beachNear = 1000;
const meshes: Mesh[] = [];
/** The currents the flow particles move in (1 the depth mean, 2 the surface, 3 near the bed, #111). */
let particleView = 1;
/** The depth layer shown, counted from the surface; null for the depth mean. */
let depth: number | null = null;

const post = (reply: Reply, transfer: Transferable[] = []) =>
  (self as unknown as Worker).postMessage(reply, transfer);
const epoch = (iso: string) => Date.parse(iso.endsWith("Z") ? iso : iso + "Z") / 1000;
const hl = (h: number | null) => h ?? NaN;

// --- Day files, a day at a time (#133), held only about the time shown (#182): days.ts ---------

/** The earliest time the engines replay from: the earliest release still shown, or t. */
function replayFrom(t: number): number {
  return Math.min(
    t,
    ...riverReleases.map((r) => r.start),
    ...lines.flatMap((l) => l.releases.map((r) => r.start)),
    ...nets.flatMap((n) => n.releases.map((r) => r.start)),
    ...meshes.flatMap((m) => m.releases.map((r) => r.start)),
  );
}

/** The time shown: the engines' own, else the cycle's now. */
const shown = () => (engine ? engine.time() : now);

/** What fresh engines at time t need: from the earliest release to just past t. */
const span = (t: number): [number, number] => [replayFrom(t) - BEHIND_S, t + SHOWN_S];

/** Fetch what every store needs for engines at time t (or what the given stores need). */
function need(t: number, of: DayFiles[] = stores): Promise<void> {
  const [from, to] = span(t);
  return Promise.all(of.map((s) => s.want(from, to))).then(() => undefined);
}

/** Fetch what a release starting at `start` needs: every day from it (or the earliest release) to the time shown, and the days about its start. */
function releaseDays(start: number): Promise<void> {
  const t = shown();
  const around = (lo: number, hi: number) => Promise.all(stores.map((s) => s.want(lo, hi)));
  return Promise.all([around(Math.min(start, replayFrom(t)) - BEHIND_S, t + SHOWN_S), around(start - BEHIND_S, start + SHOWN_S)]).then(() => undefined);
}

/** Whether every day is held: the level shown less its mean over the days held. */
const allFlow = () => lessMean();

/** Whether a store holds every day: what is shown needs them all (the level less its mean; net flow, of tidal flow). */
const everyDay = (s: DayFiles) => s.flow && (allFlow() || (netFlow && s.tidal));

/** Fetch ahead of the time t: the days either side of it, or every day of what needs them all. */
function ahead(t: number): void {
  for (const s of stores) {
    if (everyDay(s)) void s.wantAll();
    // Then the day before, for scrubbing back as smoothly as on (#182): held, not given to the
    // engine running now, which has passed it.
    else void s.want(t - BEHIND_S, t + AHEAD_S).then(() => s.want(t - BEHIND_S - DAY, t - BEHIND_S - DAY, false));
  }
}

/** Let go of the day files outside the window about time t (#182), but for
 * every release's days back to its start (each is replayed from its start,
 * so they stay until it is cleared), and every day of what needs them all. */
function keepDays(t: number): void {
  const [from, to] = held(t, replayFrom(t));
  for (const s of stores) if (!everyDay(s)) s.keep(from, to);
}

/** Let the engines go of their own copies of the days ended before time t
 * (#182): an engine only runs on from where it is (a seek makes fresh ones,
 * given the days held from there). The flow's stay where its store holds every day. */
function forgetDays(t: number): void {
  const before = t - BEHIND_S;
  const all = allFlow();
  engine?.forget_before(before, !all);
  for (const l of lines) l.engine?.forget_before(before, !all);
  for (const net of nets) net.engine?.forget_before(before, !(all || netFlow));
  for (const m of meshes) m.engine?.forget_before(before, !(all || netFlow));
}

/** How far every store holds its days without a gap from time t: playing waits there for the next day. */
const heldUntil = (t: number) => Math.min(...stores.map((s) => s.heldFrom(t)));

// The substance library (#32) and the substance released now: one at a time.
let library: SubstanceLibrary | null = null;
let released: {
  def: SubstanceDef;
  start: number;
  water: SubstanceFrame["water"];
  assumed: string[];
  rates: Record<string, number>;
  /** The latest release's own flow against the channel's, where it is a volume released over a time (#160). */
  outfall: Outfall | null;
} | null = null;
/** The part of the substance shown (its `engine` number). */
let shownPart = 0;
/** The kind of place each network's channels and pools are (the cycle's places.json, #32). */
let places: Places | null = null;
/** The sturgeon forecast (the cycle's fishing.json), for the risk where its fish are. */
let fishing: { species: Record<string, { name: string; kind: string; days: { date: string; reaches?: Record<string, (number | null)[]> }[] }> } | null = null;
/** Skimmers on the slick: from when, s, and how much they recover, kg/s. */
let skimming: { start: number; capacity: number } | null = null;

/** Every release's Substance, freed once the releases are cleared. */
function allReleases(): { substance: Substance; kd?: number | null }[] {
  return [...riverReleases, ...lines.flatMap((l) => l.releases), ...nets.flatMap((n) => n.releases), ...meshes.flatMap((m) => m.releases)];
}
function clearReleases(): void {
  for (const r of allReleases()) r.substance.free();
  riverReleases = [];
  releaseFickian = null;
  for (const l of lines) l.releases = [];
  for (const net of nets) net.releases = [];
  for (const m of meshes) m.releases = [];
  released = null;
  shownPart = 0;
  skimming = null;
}

/** A substance's risk to fish, with the region's own values over the library's (places.json `substances.risk`). */
function riskOf(def: SubstanceDef): NonNullable<SubstanceDef["risk"]> {
  const own = places?.substances?.risk?.[def.id] ?? {};
  const r = def.risk ?? {};
  return {
    ...(r.tissue ? { tissue: { ...r.tissue, ...pick(own, ["water_share", "chain", "criterion_mg_kg", "what"]) } } : {}),
    ...(r.water ? { water: { ...r.water, ...pick(own, ["criterion_ug_l", "what"]) } } : {}),
  };
}
const pick = (o: Record<string, unknown>, keys: string[]) => Object.fromEntries(keys.filter((k) => o[k] !== undefined).map((k) => [k, o[k]]));

/** A substance's partition coefficient, L/kg: its own, or Koc times the region's organic share of the mud. */
function kdOf(def: SubstanceDef): number | null {
  if (def.kd_l_kg) return def.kd_l_kg;
  const foc = places?.substances?.foc;
  return def.koc_l_kg && foc ? def.koc_l_kg * foc : null;
}

/** A library place kind's index, as the engine numbers them (negative for none). */
const placeKind = (id: string | undefined | null) => (id ? (library?.place_types.findIndex((p) => p.id === id) ?? -1) : -1);

/** Where the sturgeon forecast puts its fish at `t`, and the highest estimate there of the
 * substance's risk (its tissue concentration by its factor, or its water's against a criterion). */
function riskAt(t: number, def: SubstanceDef): Risk[] {
  if (!fishing || !def.risk || !region) return [];
  const date = new Date(t * 1000).toLocaleDateString("en-CA", { timeZone: index?.timezone ?? "UTC" });
  const conc = new Map<string, Float64Array | number[]>();
  const of = (reach: string): Float64Array | number[] | null => {
    if (conc.has(reach)) return conc.get(reach)!;
    const part = 5; // dissolved
    let c: Float64Array | number[] | null = null;
    if (reach === riverId && engine) c = engine.element_concentration(part);
    else if (lines.find((l) => l.id === reach)?.engine) c = lines.find((l) => l.id === reach)!.engine!.element_concentration(part);
    else if (nets.find((n) => n.id === reach)?.engine) c = nets.find((n) => n.id === reach)!.engine!.element_concentration(part);
    else if (meshes.find((m) => m.id === reach)?.engine) c = meshes.find((m) => m.id === reach)!.engine!.element_concentration(part);
    if (c) conc.set(reach, c);
    return c;
  };
  const out: Risk[] = [];
  for (const sp of Object.values(fishing.species)) {
    const day = sp.days.find((d) => d.date === date);
    if (!day) continue;
    let best = { value: 0, reach: "", element: -1 };
    for (const [reach, values] of Object.entries(day.reaches ?? {})) {
      const c = of(reach);
      if (!c) continue;
      // A target species is where its score is above 0; a protected one, where it is flagged (listed).
      const where = sp.kind === "protected" ? values.map((e) => e as number) : values.flatMap((s, e) => ((s ?? 0) > 0 ? [e] : []));
      for (const e of where) {
        const mgL = (c[e] ?? 0) * 1000;
        if (mgL > best.value) best = { value: mgL, reach, element: e };
      }
    }
    const name = sp.name;
    const r = riskOf(def);
    // A tissue estimate may need the region's part of it: the share of the substance in the form fish
    // take up (mercury's methylated share), or the food-web chain up to the fish (selenium's, #135).
    const t = r.tissue;
    if (t && !(t.needs_share && t.water_share === undefined && !t.chain?.length)) {
      const chain = (t.chain ?? []).reduce((f, l) => f * l.value, 1);
      out.push({ species: name, kind: "tissue", value: best.value * t.factor_l_kg * (t.water_share ?? 1) * chain, criterion: t.criterion_mg_kg, unit: "mg/kg", reach: best.reach, element: best.element });
    }
    if (r.water) out.push({ species: name, kind: "water", value: best.value * 1000, criterion: r.water.criterion_ug_l, unit: "µg/L", reach: best.reach, element: best.element });
  }
  return out;
}

/** The water where a release is, at `t`: speed, depth, temperature, salinity (NaN where not known). */
function waterAt(r: Extract<Request, { type: "release" }>, t: number): SubstanceFrame["water"] {
  let w: Float64Array | number[] = [NaN, NaN, NaN, NaN];
  const net = r.network ? nets.find((n) => n.id === r.network!.id) : undefined;
  const mesh = r.mesh ? meshes.find((m) => m.id === r.mesh!.id) : undefined;
  const line = r.line ? lines.find((l) => l.id === r.line!.id) : undefined;
  if (r.mesh && mesh?.engine) w = mesh.engine.water_at(r.mesh.triangle, r.mesh.w1, r.mesh.w2, t);
  else if (r.network && net?.engine) w = net.engine.water_at(r.network.element, t);
  else if (r.line && line?.engine) w = line.engine.water_at(r.line.x, t);
  else if (engine) w = engine.water_at(r.x, t);
  return { speed: w[0], depth: w[1], temperature: w[2], salinity: w[3] };
}

/** The channel's width where a release is, m: none in open water (a mesh) or where none is published. */
function widthAt(r: Extract<Request, { type: "release" }>): number | null {
  if (r.mesh) return null;
  if (r.network) return nets.find((n) => n.id === r.network!.id)?.widths?.[r.network.element] ?? null;
  if (r.line) {
    const l = lines.find((l) => l.id === r.line!.id);
    return l?.widths?.[elementAt(l.starts, r.line.x)] ?? null;
  }
  return riverWidths?.[elementAt(starts, r.x)] ?? null;
}

/** A release's Substance, built from the library's entry and the water where
 * it is released: every rate worked out there (by the maths library's laws)
 * and worked out again where each parcel is as it travels (#137). Returns the substance, its mass (kg) and what it was given. */
function substanceFor(def: SubstanceDef, amount: number, water: SubstanceFrame["water"]) {
  const fb = library!.fallback;
  const assumed: string[] = [];
  const T = Number.isFinite(water.temperature) ? water.temperature : (assumed.push("temperature"), fb.temperature_c);
  const h = Number.isFinite(water.depth) && water.depth > 0 ? water.depth : NaN;
  const u = Number.isFinite(water.speed) ? water.speed : 0;
  const seawater = Number.isFinite(water.salinity) ? Math.min(100, (100 * water.salinity) / 35) : 0;
  const rates: Record<string, number> = {};
  const k = def.carrier.breakdown ? arrhenius(def.carrier.breakdown.k20_per_day, def.carrier.breakdown.theta, T) / DAY : 0;
  if (k > 0) rates[def.carrier.id] = k * DAY;
  const s = new Substance(k > 0 ? Math.LN2 / k : NaN);
  // Every rate is worked out again where each parcel is as it travels (#137): its law goes with it.
  if (def.carrier.breakdown) s.follows_carrier(def.carrier.breakdown.k20_per_day / DAY, def.carrier.breakdown.theta);
  if (def.evaporation) s.evaporates(def.evaporation.law === "logarithmic", def.evaporation.a, def.evaporation.b, T, def.evaporation.most);
  if (def.evaporation) s.follows_evaporation();
  // Its emulsion takes up water by Mackay's law in the wind where each parcel floats (#137).
  if (def.emulsion) s.emulsifies(def.emulsion.onset, def.emulsion.y_max);
  if (def.floats) s.floats();
  if (def.floats && def.windage) s.windage(def.windage[0], def.windage[1]);
  if (def.leeway) s.leeway();
  // Uptake by place: each kind's areal rate at the water's temperature, m/s.
  for (const [id, a] of Object.entries(def.areal ?? {})) {
    const k = placeKind(id);
    if (k < 0) continue;
    const perS = arrhenius(a.k20_m_yr, a.theta, T) / (365.25 * DAY);
    s.areal(k, perS);
    s.follows_areal(k, a.k20_m_yr / (365.25 * DAY), a.theta);
    rates[`uptake_${id}`] = perS * 365.25 * DAY;
  }
  library!.bank_types.forEach((b, i) => {
    const sh = def.shores[b.id];
    if (sh) s.shore(i, sh.stick, sh.refloat_hours ? sh.refloat_hours * 3600 : NaN);
  });
  const conc = def.carrier.mg_per_l; // mg/L in the effluent, where the amount is a volume of effluent
  const mass = def.density_kg_m3 ? amount * def.density_kg_m3 : conc ? (amount * conc) / 1000 : amount;
  def.companions.slice(0, 2).forEach((c, i) => {
    // Per kg of carrier: per litre of effluent over the carrier's kg per litre.
    const per = conc ? c.per_l / (conc * 1e-6) : 0;
    // Bacteria at release as in the dark; along the path, sunlight's share where the region gives the light (#137).
    const rate = c.law === "bacteria" ? bacteria_die_off(T, seawater, 0, 0, 1) : arrhenius(c.k20_per_day ?? 0, c.theta ?? 1, T) / DAY;
    rates[c.id] = rate * DAY;
    s.companion(i, per, rate, c.oxygen);
    s.follows_companion(i, c.law === "bacteria", (c.k20_per_day ?? 0) / DAY, c.theta ?? 1);
  });
  const light = places?.substances?.light;
  if (light && def.companions.some((c) => c.law === "bacteria")) s.sunlit(light.lat, light.lon, light.clear ?? 1, light.ke0, light.ke_per_ssc);
  if (def.reaeration && (def.carrier.oxygen > 0 || def.companions.some((c) => c.oxygen > 0))) {
    // The oxygen the water loses needs its depth for the air to restore it; without one, no sag is worked out.
    if (Number.isFinite(h)) {
      const ka = arrhenius(reaeration(u, h), def.reaeration.theta, T);
      rates.reaeration = ka * DAY;
      s.takes_oxygen(def.carrier.oxygen, ka);
      s.follows_reaeration(def.reaeration.theta);
    } else assumed.push("no_depth");
  }
  return { substance: s, mass, assumed, rates };
}

/** The substance released now, for the frame: each part in the water, and the first release's weathering. */
function substanceFrame(t: number): SubstanceFrame | undefined {
  if (!released || !region) return undefined;
  const d = released.def;
  const age = Math.max(0, t - released.start);
  const T = Number.isFinite(released.water.temperature) ? released.water.temperature : library!.fallback.temperature_c;
  const ev = d.evaporation;
  const evaporated = ev ? evaporated_fraction(ev.law === "logarithmic", ev.a, ev.b, T, ev.most, age) : null;
  const emulsionFrom = ev && d.emulsion ? released.start + oil_emulsion_onset(ev.law === "logarithmic", ev.a, ev.b, T, ev.most, d.emulsion.onset) : null;
  return {
    id: d.id,
    // The emulsion's water (engine 6) is m3 of water per m3 of oil: per kg of oil over its density.
    parts: d.parts.map((p) => region!.in_water_part(p.engine) / (p.engine === 6 ? (d.density_kg_m3 ?? 1000) : 1)),
    water: released.water,
    assumed: released.assumed,
    rates: released.rates,
    evaporated,
    emulsionFrom: emulsionFrom !== null && Number.isFinite(emulsionFrom) ? emulsionFrom : null,
    saturation: d.reaeration ? oxygen_saturation(T) : null,
    risk: riskAt(t, d),
    riskWhat: d.risk?.tissue ? (riskOf(d).tissue?.what ?? null) : (riskOf(d).water?.what ?? null),
    skimFrom: skimming?.start ?? null,
    ...bindingReport(kdOf(d), allReleases()),
    outfall: outfallSaid(released.outfall) ? released.outfall : null,
  };
}

async function open(cycle: string, reach: string, n: number, substances?: string): Promise<void> {
  await init();
  if (substances) {
    library = await fetch(substances)
      .then((r) => r.json() as Promise<SubstanceLibrary>)
      .catch((e) => {
        console.warn("substance library not loaded:", e);
        return null;
      });
  }
  const ix = (await fetch(`${cycle}/index.json`).then((r) => r.json())) as Index;
  const problem = formatProblem(ix);
  if (problem) throw new Error(`This cycle cannot be read: ${problem}.`);
  // Pin an opened `/current` alias to its immutable `<cycle>` folder so an hourly
  // symlink swap mid-session never mixes `.fdf` velocity fields across cycles.
  const pinnedCycle = ix.cycle && /\/current\/?$/.test(cycle)
    ? cycle.replace(/\/current\/?$/, `/${ix.cycle}`)
    : cycle.replace(/\/$/, "");
  const geometry = (await fetch(`${pinnedCycle}/geometry/${reach}.json`).then((r) => r.json())) as LineGeometry;
  poolBanks?.banks?.free();
  poolBanks = null;
  index = ix;
  // The kinds of place (uptake by place) and the sturgeon forecast (risk where its fish are), in the background.
  if (ix.places) void fetch(`${pinnedCycle}/${ix.places}`).then((r) => r.json()).then((p: Places) => { places = p; rebuildSoon(); }).catch((e) => console.warn("places not loaded:", e));
  if (ix.fishing) void fetch(`${pinnedCycle}/${ix.fishing}`).then((r) => r.json()).then((f) => (fishing = f)).catch((e) => console.warn("sturgeon forecast not loaded:", e));
  // The water against its flood stages (flood.json, #48), in the background: the water shows without it.
  if (ix.flood) void loadFlood(`${pinnedCycle}/${ix.flood}`);
  riverId = reach;
  cycleUrl = pinnedCycle;
  starts = Float64Array.from(geometry.elements.map((e) => e.start_m));
  ends = Float64Array.from(geometry.elements.map((e) => e.end_m));
  fickian = geometry.elements.map((e) => e.fickian_m ?? null);
  riverWidths = widthsOf(geometry);
  now = epoch(ix.now);
  // The river's days about now first: the map shows as soon as they are in (#133).
  days = new DayFiles(ix.time.days, (d) => `${pinnedCycle}/${reach}/${d}.fdf`, (b) => engine?.load_day(b));
  await need(now, [days]);
  // As dense over the water's surface as every other reach, where the river's widths are published.
  particles = lineCount(geometry, n);
  start = epoch(ix.time.start);
  step = ix.time.step_s;
  certainty = ix.reaches.find((x) => x.id === reach)?.certainty ?? [1];
  build(now);
  const end = start + (certainty.length - 1) * step; // the last published step
  timelineEnd = end;
  const netReaches = ix.reaches.filter((r) => r.network);
  const lineReaches = ix.reaches.filter((r) => r.kind === "river-routing" && r.id !== reach);
  const meshReaches = ix.reaches.filter((r) => r.dims === 2);
  // The depth layers a mesh reach publishes (the first such reach's names: one scheme is shown at a time).
  const depthLayers = meshReaches.find((r) => r.layered?.names.length)?.layered?.names ?? [];
  const views = meshReaches.some((r) => r.views?.days.length);
  post({ type: "ready", start, end, now, timezone: ix.timezone ?? "UTC", length: engine!.length(), certainty, step, networks: netReaches.map((r) => r.id), meshes: meshReaches.map((r) => r.id), lines: lineReaches.map((r) => r.id), depthLayers, views, library, banksTyped: meshReaches.some((r) => (r.shores ?? 0) > 0) || netReaches.some((r) => (r.banks ?? 0) > 0) });
  frame();
  ahead(now);
  // Network and mesh reaches load in the background: the river is ready to play first.
  for (const r of lineReaches) void loadLine(pinnedCycle, r.id, r.time?.days ?? ix.time.days);
  for (const r of netReaches) void loadNetwork(pinnedCycle, r.id, r.time?.days ?? ix.time.days);
  for (const r of meshReaches) void loadMesh(pinnedCycle, r.id, r.time?.days ?? ix.time.days);
}

/** Rebuild the engines once the reaches loading in the background have come
 * in: each arriving reach would otherwise rebuild and replay every engine,
 * a dozen times over on opening. */
let rebuildTimer: ReturnType<typeof setTimeout> | null = null;
function rebuildSoon(): void {
  if (rebuildTimer !== null) clearTimeout(rebuildTimer);
  rebuildTimer = setTimeout(() => {
    rebuildTimer = null;
    build(engine ? engine.time() : now);
    ahead(shown()); // the days just ahead, for the reaches just come in too (#133)
    frame();
  }, 250);
}

/** A reach's element widths, m, if every element has one. */
function widthsOf(g: LineGeometry): Float64Array | null {
  return g.elements.every((e) => e.width_m !== undefined) ? Float64Array.from(g.elements.map((e) => e.width_m!)) : null;
}

/** The published Fickian distance of the element holding chainage x, m. */
function fickianAt(st: Float64Array, fk: (number | null)[], x: number): number | null {
  let i = 0;
  while (i + 1 < st.length && st[i + 1] <= x) i++;
  return fk[i] ?? null;
}

/** Flow particles for a line reach: as dense over its water as every reach, or `n` without widths. */
function lineCount(g: LineGeometry, n: number): number {
  return g.elements.every((x) => x.width_m !== undefined)
    ? Math.max(12, Math.round((CHANNEL_PARTICLES_PER_KM2 * g.elements.reduce((s, x) => s + Math.max(x.width_m!, MIN_COUNTED_WIDTH_M) * (x.end_m - x.start_m), 0)) / 1e6))
    : n;
}

async function loadLine(cycle: string, id: string, lineDays: string[]): Promise<void> {
  const g = (await fetch(`${cycle}/geometry/${id}.json`).then((r) => r.json())) as LineGeometry;
  const l: Line = {
    id,
    starts: Float64Array.from(g.elements.map((e) => e.start_m)),
    ends: Float64Array.from(g.elements.map((e) => e.end_m)),
    fickian: g.elements.map((e) => e.fickian_m ?? null),
    widths: widthsOf(g),
    days: new DayFiles(lineDays, (d) => `${cycle}/${id}/${d}.fdf`, (b) => l.engine?.load_day(b)),
    releases: [],
    engine: null,
    quality: null,
    count: lineCount(g, 45),
    dayNames: lineDays,
  };
  await need(shown(), [l.days]);
  lines.push(l);
  // Upstream reaches first, so a tributary's water reaches what it joins in the same exchange.
  const hops = (x: string, seen = 0): number => {
    const h = index?.handoffs?.find((k) => k.from === x && k.at_m !== undefined);
    return h && seen < 10 ? 1 + hops(h.to, seen + 1) : 0;
  };
  lines.sort((a, b) => hops(b.id) - hops(a.id));
  rebuildSoon();
}

async function loadNetwork(cycle: string, id: string, netDays: string[]): Promise<void> {
  const g = (await fetch(`${cycle}/geometry/${id}.json`).then((r) => r.json())) as NetworkGeometry;
  const nodeIndex = new Map(g.nodes.map((n, i) => [n.id, i]));
  const poolIndex = new Map((g.pools ?? []).map((p, i) => [p.id, i]));
  const ix = (k: number) => nodeIndex.get(k) ?? 0;
  // Its channels', junctions' and (where it has pools) links' day files, each loaded into its engine as it comes.
  let engineNow = (): NetworkEngine | null => null;
  const files = (suffix: string, load: (e: NetworkEngine, b: Uint8Array) => void) =>
    new DayFiles(netDays, (d) => `${cycle}/${id}/${d}${suffix}.fdf`, (b) => { const e = engineNow(); if (e) load(e, b); }, true);
  const channels = files("", (e, b) => e.load_channels(b));
  const nodeDays = files(".nodes", (e, b) => e.load_nodes(b));
  // A network without pools (the canals) publishes no link files.
  const linkDays = g.links?.length ? files(".links", (e, b) => e.load_links(b)) : null;
  await need(shown(), [channels, nodeDays, ...(linkDays ? [linkDays] : [])]);
  const entries = new Map<string, RiverEntry>();
  for (const h of index?.handoffs ?? []) {
    if (h.to !== id || h.node === undefined) continue;
    const entry = riverEntry(g.elements, h.node);
    if (entry) entries.set(h.from, entry);
  }
  const net: Net = {
    id,
    window: tidalWindow(index?.reaches.find(r => r.id === id)),
    topo: {
      up: Uint32Array.from(g.elements.map((e) => ix(e.up))),
      down: Uint32Array.from(g.elements.map((e) => ix(e.down))),
      length: Float64Array.from(g.elements.map((e) => e.end_m)),
      nodes: g.nodes.length,
      sea: Uint32Array.from(g.nodes.flatMap((n, i) => (n.kind === "stage_boundary" ? [i] : []))),
      pools: g.pools?.length ?? 0,
      linkPool: Uint32Array.from((g.links ?? []).map((l) => poolIndex.get(l.pool) ?? 0)),
      linkNode: Uint32Array.from((g.links ?? []).map((l) => ix(l.node))),
    },
    channels,
    nodeDays,
    linkDays,
    entries,
    releases: [],
    engine: null,
    days: netDays,
    quality: null,
    count: NETWORK_PARTICLES,
    canal: index?.reaches.find((r) => r.id === id)?.kind === "canal-network",
    exportAt: new Map((g.exports ?? []).map((e) => [e.name, e.node !== undefined ? ix(e.node) : g.nodes.length + (poolIndex.get(e.pool ?? "") ?? 0)])),
    nodeIndex,
    outlets: [],
    widths: g.elements.every((e) => e.width_m !== undefined) ? Float64Array.from(g.elements.map((e) => e.width_m!)) : null,
    banks: channelBanks(g),
    ground: groundCells(g.pools),
    poolAreas: Float64Array.from((g.pools ?? []).map((p) => p.area_m2 ?? 0)),
    poolIds: (g.pools ?? []).map((p) => p.id),
    poolWater: (g.pools ?? []).map((p) => (p.points?.length ? Float64Array.from(p.points.flat()) : null)),
  };
  engineNow = () => net.engine;
  nets.push(net);
  if (QUALITY_LAYERS.has(layer)) await loadQuality();
  // Play the river's (and any other reach's) handoffs into it from the start.
  rebuildSoon();
}

function enhancedMeshDiffusivity(g: MeshGeometry): Float64Array {
  const n = g.x.length;
  const edgeSum = new Float64Array(n);
  const edgeCnt = new Uint32Array(n);
  for (const [a, b, c] of g.triangles) {
    const dab = Math.hypot(g.x[b] - g.x[a], g.y[b] - g.y[a]);
    const dbc = Math.hypot(g.x[c] - g.x[b], g.y[c] - g.y[b]);
    const dca = Math.hypot(g.x[a] - g.x[c], g.y[a] - g.y[c]);
    edgeSum[a] += dab + dca; edgeCnt[a] += 2;
    edgeSum[b] += dab + dbc; edgeCnt[b] += 2;
    edgeSum[c] += dbc + dca; edgeCnt[c] += 2;
  }
  const pub = g.diffusivity_m2s?.length === n ? g.diffusivity_m2s : null;
  const out = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    const lNode = edgeCnt[i] > 0 ? edgeSum[i] / edgeCnt[i] : 400;
    const h = Math.max(0.5, g.depth_m[i] ?? 2);
    // Unresolved sub-grid tidal & channel-shoal eddy shear across coarsened triangle scale lNode (Fischer et al. 1979).
    const uTyp = Math.min(1.1, 0.18 + 0.022 * h);
    const kSub = 0.032 * lNode * uTyp;
    out[i] = Math.max(pub ? pub[i] : MESH_DIFFUSIVITY, kSub);
  }
  return out;
}

async function loadMesh(cycle: string, id: string, meshDays: string[]): Promise<void> {
  const g = (await fetch(`${cycle}/geometry/${id}.json`).then((r) => r.json())) as MeshGeometry;
  const handoffs = Object.entries(g.edges).filter(([k]) => k !== "open");
  const m: Mesh = {
    id,
    x: Float64Array.from(g.x),
    y: Float64Array.from(g.y),
    depth: Float64Array.from(g.depth_m),
    diffusivity: enhancedMeshDiffusivity(g),
    triangles: Uint32Array.from(g.triangles.flat()),
    open: Uint32Array.from((g.edges.open ?? []).flat()),
    handoff: Uint32Array.from(handoffs.flatMap(([, es]) => es.flat())),
    handoffId: Uint32Array.from(handoffs.flatMap(([, es], k) => es.map(() => k))),
    handoffTo: handoffs.map(([k]) => k),
    days: new DayFiles(meshDays, (d) => `${cycle}/${id}/${d}.fdf`, (b) => m.engine?.load_day(b), true),
    releases: [],
    engine: null,
    dayNames: meshDays,
    quality: null,
    layered: (() => {
      const l = index?.reaches.find((r) => r.id === id)?.layered;
      return l ? { fields: l.fields, days: l.days, count: l.names.length } : null;
    })(),
    layers: null,
    viewDays: index?.reaches.find((r) => r.id === id)?.views?.days ?? null,
    views: null,
    windDays: index?.reaches.find((r) => r.id === id)?.wind?.days ?? null,
    wind: null,
    wavesFile: index?.reaches.find((r) => r.id === id)?.waves ?? null,
    waves: null,
    shores: g.shores && library ? shoreTypes(g.shores) : null,
    mouth: g.mouth
      ? {
          name: g.mouth.name,
          inside: Uint8Array.from(g.mouth.inside, (c) => (c === "1" ? 1 : 0)),
          bays: g.mouth.bays ? { names: g.mouth.bays.names, of: Uint8Array.from(g.mouth.bays.of, (c) => c.charCodeAt(0) - 48) } : null,
        }
      : null,
    storage: g.storage?.length
      ? {
          nodes: Uint32Array.from(g.storage, (u) => u.node),
          reach: Float64Array.from(g.storage, (u) => u.reach_m),
          rows: Uint32Array.from(g.storage, (u) => u.levels.length),
          levels: Float64Array.from(g.storage.flatMap((u) => u.levels)),
          volumes: Float64Array.from(g.storage.flatMap((u) => u.volumes)),
        }
      : null,
  };
  await need(shown(), [m.days]);
  meshes.push(m);
  // The region's named beaches, for first arrivals (spills.json, #114): each at
  // its nearest node of the meshes loaded so far. Meshes joined along a line
  // share one plane (a coast takes its bay's, #113), so where they strand compares.
  if (index?.spills && beachSites === null) {
    const sp = await fetch(`${cycle}/${index.spills}`).then((r) => (r.ok ? r.json() : null)).catch(() => null);
    beachSites = sp?.beaches ?? [];
    beachNear = sp?.near_m ?? beachNear;
  }
  beaches = (beachSites ?? []).map((b, j) => {
    let k = -1, best = beaches[j]?.d ?? Infinity;
    for (let i = 0; i < g.lon.length; i++) {
      const d = (g.lon[i] - b.lon) ** 2 * Math.cos((b.lat * Math.PI) / 180) ** 2 + (g.lat[i] - b.lat) ** 2;
      if (d < best) { best = d; k = i; }
    }
    return k < 0 ? beaches[j] : { name: b.name, x: g.x[k], y: g.y[k], d: best };
  });
  if (QUALITY_LAYERS.has(layer)) await loadQuality();
  if (depth !== null) await loadLayers();
  if (particleView !== 1) await loadViews();
  rebuildSoon();
}

/** Fetch the layered day files of every mesh publishing them and not holding them yet, and load them. */
async function loadLayers(): Promise<void> {
  const made = meshes.filter((m) => m.layered && !m.layers).map((m) =>
    (m.layers = new DayFiles(m.layered!.days, (d) => `${cycleUrl}/${m.id}/${d}.layers.fdf`, (b) => m.engine?.load_layers(b), false, false)));
  await need(shown(), made);
}

/** A network's typed banks as the engine takes them (#139): each channel's bank type by its place in the library, -1 where
 *  untyped, with each channel's own Manning's n; none unless a channel is typed and every channel has its n. */
function channelBanks(g: NetworkGeometry): { types: Int32Array; manning: Float64Array } | null {
  if (!library || !g.elements.some((e) => e.bank) || !g.elements.every((e) => e.manning !== undefined)) return null;
  const order = new Map(library.bank_types.map((b, i) => [b.id, i]));
  return {
    types: Int32Array.from(g.elements.map((e) => (e.bank ? order.get(e.bank) ?? -1 : -1))),
    manning: Float64Array.from(g.elements.map((e) => e.manning!)),
  };
}

/** A mesh's typed shores as the engine takes them: node pairs, and each one's bank type by its place in the library. */
function shoreTypes(sh: { edges: [number, number][]; types: string[] }): { edges: Uint32Array; types: Uint8Array } {
  const order = new Map(library!.bank_types.map((b, i) => [b.id, i]));
  const keep = sh.types.map((t, i) => [i, order.get(t)] as const).filter(([, k]) => k !== undefined) as [number, number][];
  return { edges: Uint32Array.from(keep.flatMap(([i]) => sh.edges[i])), types: Uint8Array.from(keep.map(([, k]) => k)) };
}

/** Fetch what floating parcels need on each mesh (#114): the wind files and the waves, once a floating release needs them. */
async function loadFloating(): Promise<void> {
  await Promise.all(meshes.map(async (m) => {
    if (m.windDays?.length && !m.wind) {
      m.wind = new DayFiles(m.windDays, (d) => `${cycleUrl}/${m.id}/${d}.wind.fdf`, (b) => m.engine?.load_wind(b), false, false);
      await need(shown(), [m.wind]);
    }
    if (m.wavesFile && !m.waves) {
      m.waves = (await fetch(`${cycleUrl}/${m.id}/${m.wavesFile}`).then((r) => (r.ok ? r.json() : null)).catch(() => null)) as Waves | null;
      if (m.waves) setWaves(m, m.engine);
    }
  }));
}

/** Give an engine its mesh's waves' Stokes drift (#114). */
function setWaves(m: Mesh, e: MeshEngine | null): void {
  const w = m.waves;
  if (!w || !e) return;
  const ok = w.stokes_u.map((u, i) => u !== null && w.stokes_v[i] !== null);
  const t = w.stokes_u.map((_, i) => w.t0 + i * w.step_s).filter((_, i) => ok[i]);
  const mask = new Uint8Array(m.x.length);
  for (const k of w.nodes) mask[k] = 1;
  e.set_stokes(Float64Array.from(t), Float64Array.from(w.stokes_u.filter((_, i) => ok[i]) as number[]),
    Float64Array.from(w.stokes_v.filter((_, i) => ok[i]) as number[]), mask);
}

/** Fetch the views files of every mesh publishing them and not holding them yet (#111), and load them:
 * only once a release or the flow particles need the surface or near-bed currents. */
async function loadViews(): Promise<void> {
  const made = meshes.filter((m) => m.viewDays?.length && !m.views).map((m) =>
    (m.views = new DayFiles(m.viewDays!, (d) => `${cycleUrl}/${m.id}/${d}.views.fdf`, (b) => m.engine?.load_views(b), false, false)));
  await need(shown(), made);
}

/** The fields a mesh's engine is asked for: in the depth layer shown, where it publishes that field in layers. */
function meshFields(m: Mesh): string[] {
  const l = m.layered;
  return fieldsFor("mesh").map((f) => (depth !== null && l && depth < l.count && l.fields.includes(f) ? `${f}@${depth}` : f));
}

/** Layers that need the water-quality files. */
const QUALITY_LAYERS = new Set<Layer>(["temperature", "salinity", "mixing", "sediment", "depth"]);

/** The cycle's flood stages, and each reach's stretch elements by element (their place in `stretches`). */
let flood: FloodFile | null = null;
const floodAt = new Map<string, Map<number, number>>();

async function loadFlood(url: string): Promise<void> {
  try {
    const f = (await fetch(url).then((r) => r.json())) as FloodFile;
    f.stretches.forEach((s, i) => {
      if (!floodAt.has(s.reach)) floodAt.set(s.reach, new Map());
      floodAt.get(s.reach)!.set(s.element, i);
    });
    flood = f;
    frame();
  } catch (e) {
    console.warn("flood stages not shown:", e);
  }
}

/** The value in force at step i of a series given as [step, value] at each change. */
function inForce(runs: [number, number][], i: number): number {
  let lo = 0, hi = runs.length - 1;
  if (hi < 0 || i < runs[0][0]) return -1;
  while (lo < hi) {
    const mid = (lo + hi + 1) >> 1;
    if (runs[mid][0] <= i) lo = mid;
    else hi = mid - 1;
  }
  return runs[lo][1];
}

/** Each stretch element's category at time t (flood.json's own steps). */
function floodCategories(t: number): Int8Array {
  const out = new Int8Array(flood?.stretches.length ?? 0);
  flood?.stretches.forEach((s, i) => (out[i] = inForce(s.category, Math.floor((t - s.t0) / s.step_s))));
  return out;
}

/** The land cells lower than the water beside a stretch over flood stage at time t. */
function floodLand(t: number): Uint32Array {
  const out: number[] = [];
  (flood?.land?.cells ?? []).forEach((c, j) => {
    const i = Math.floor((t - c.t0) / c.step_s);
    if (c.steps.some(([a, b]) => i >= a && i < b)) out.push(j);
  });
  return Uint32Array.from(out);
}

/** Each particle's category, from the element it is in. */
function particleFlood(reach: string, cats: Int8Array, n: number, elementOf: (i: number) => number): Uint8Array | undefined {
  const at = floodAt.get(reach);
  if (!at) return undefined;
  const out = new Uint8Array(n);
  for (let i = 0; i < n; i++) {
    const k = at.get(elementOf(i));
    out[i] = k === undefined ? 0 : Math.max(0, cats[k]);
  }
  return out;
}

/** The element holding chainage x on a river reach (its element starts, rising). */
function elementAt(st: Float64Array, x: number): number {
  let lo = 0, hi = st.length - 1;
  while (lo < hi) {
    const mid = (lo + hi + 1) >> 1;
    if (st[mid] <= x) lo = mid;
    else hi = mid - 1;
  }
  return lo;
}

/** Fetch the water-quality day files of every reach not holding them yet, and load them. */
async function loadQuality(): Promise<void> {
  const files = (id: string, ds: string[], into: (b: Uint8Array) => void) => new DayFiles(ds, (d) => `${cycleUrl}/${id}/${d}.quality.fdf`, into, false, false);
  // River reaches publish quality files only where their temperature is modelled.
  const modelled = (id: string) => !!index?.reaches.find((r) => r.id === id)?.quality_fields?.length;
  const made: DayFiles[] = [];
  if (riverQuality === null && modelled(riverId)) made.push((riverQuality = files(riverId, index?.time.days ?? [], (b) => engine?.load_quality(b))));
  for (const l of lines) if (!l.quality && modelled(l.id)) made.push((l.quality = files(l.id, l.dayNames, (b) => l.engine?.load_quality(b))));
  for (const n of nets) if (!n.quality) made.push((n.quality = files(n.id, n.days, (b) => n.engine?.load_quality(b))));
  for (const m of meshes) if (!m.quality) made.push((m.quality = files(m.id, m.dayNames, (b) => m.engine?.load_quality(b))));
  await need(shown(), made);
}

/** Fresh engines at time t: every release replayed from its start, the reaches
 * run together and passing parcels as they go. */
function build(t: number): void {
  region?.free();
  region = null;
  engine?.free();
  for (const l of lines) l.engine?.free();
  for (const net of nets) net.engine?.free();
  for (const m of meshes) m.engine?.free();
  const first = replayFrom(t);
  areas = planAreas();
  // Only the days about t kept, and back to the earliest release (#133, #182); every day where what is shown needs them all.
  keepDays(t);
  // Each engine is given the days from just before it starts: those before stay with the files only.
  const given = (s: DayFiles | null) => s?.all(everyDay(s) ? -Infinity : first - BEHIND_S) ?? [];
  const e = new Engine(starts, ends, first, 2026);
  if (riverWidths) e.set_widths(riverWidths);
  for (const d of given(days)) e.load_day(d);
  for (const r of riverReleases) e.add_release(r.x, r.start, r.duration, r.mass, r.substance, PARCELS_PER_RELEASE);
  for (const b of given(riverQuality)) e.load_quality(b);
  engine = e;
  for (const l of lines) {
    const le = new Engine(l.starts, l.ends, first, 2029);
    if (l.widths) le.set_widths(l.widths);
    for (const d of given(l.days)) le.load_day(d);
    for (const r of l.releases) le.add_release(r.x, r.start, r.duration, r.mass, r.substance, PARCELS_PER_RELEASE);
    for (const b of given(l.quality)) le.load_quality(b);
    l.engine = le;
  }
  for (const net of nets) {
    const T = net.topo;
    const ne = new NetworkEngine(T.up, T.down, T.length, T.nodes, T.sea, T.pools, T.linkPool, T.linkNode, first, 2027, NETWORK_DISPERSION);
    for (const b of given(net.channels)) ne.load_channels(b);
    for (const b of given(net.nodeDays)) ne.load_nodes(b);
    for (const b of given(net.linkDays)) ne.load_links(b);
    // Quality first: a bound release reads the sediment where it is released.
    for (const b of given(net.quality)) ne.load_quality(b);
    const ws = index?.reaches.find((x) => x.id === net.id)?.sediment?.settling_velocity_m_s;
    if (ws) ne.set_settling(ws);
    const bit = areas.findIndex((a) => a.reach === net.id);
    if (bit >= 0) ne.set_area(1 << bit);
    // Uptake by place and burial in the pools (places.json, #32).
    const pl = places?.reaches[net.id];
    if (pl && library) {
      ne.set_places(placeKind(pl.channels), Int32Array.from(net.poolIds.map((id) => placeKind(pl.pools[id]))));
      if (pl.burial) ne.set_burial(burial_rate(pl.burial.accretion_m_s, pl.burial.mixed_m));
    }
    for (const r of net.releases) {
      const elLen = r.element < T.length.length ? T.length[r.element] : 0;
      if (r.kd) ne.add_bound_release(r.element, r.fraction, elLen, r.start, r.duration, r.mass, r.substance, r.parcels, r.kd);
      else ne.add_release(r.element, r.fraction, elLen, r.start, r.duration, r.mass, r.substance, r.parcels);
    }
    const { owned, cuts } = joinNetwork(net, ne);
    if (net.banks && library) {
      // Typed banks (#139): what floats strands there, at the lateral mixing of each channel's own n and its banks'.
      ne.set_banks(net.banks.types);
      ne.set_manning(net.banks.manning);
      ne.set_bank_manning(Float64Array.from(library.bank_types.map((b) => b.manning ?? NaN)));
    }
    if (netFlow) ne.set_net_flow(true);
    // A pool's particles drift over its mapped water at the horizontal mixing
    // the Bay's mesh uses (its currents are not known: drawing only).
    setPoolMotion(net, ne);
    net.count = NETWORK_PARTICLES;
    if (net.widths) {
      // The engine gets the channels' true widths (settling divides by the
      // depth over them); the floor applies only to where particles start (#50).
      ne.set_widths(net.widths);
      ne.set_min_seed_width(MIN_COUNTED_WIDTH_M);
      // Pools (flooded islands, forebays, a marina) hold water too: particles there by their surface.
      ne.set_pool_areas(net.poolAreas);
      const w = net.widths.map((x) => Math.max(x, MIN_COUNTED_WIDTH_M));
      // The network's own water surface: not channels a mesh tracks, nor past a cut.
      const ownedSet = new Set(owned);
      const cutAt = new Map(cuts.map((c) => [c.element, c.inside === "down" ? c.at : 1 - c.at]));
      let channelArea = 0;
      for (let c = 0; c < w.length; c++) if (!ownedSet.has(c)) channelArea += w[c] * T.length[c] * (cutAt.get(c) ?? 1);
      let poolArea = 0;
      for (const a of net.poolAreas) poolArea += a;
      net.count = Math.max(40, Math.round((CHANNEL_PARTICLES_PER_KM2 * channelArea + PARTICLES_PER_KM2 * poolArea) / 1e6));
    }
    net.engine = ne;
  }
  for (const m of meshes) {
    const me = new MeshEngine(m.x, m.y, m.depth, m.triangles, m.open, m.handoff, m.handoffId, first, 2028, MESH_DIFFUSIVITY);
    if (m.diffusivity) me.set_node_diffusivity(m.diffusivity);
    for (const b of given(m.days)) me.load_day(b);
    for (const r of m.releases) me.add_release(r.triangle, r.w1, r.w2, r.start, r.duration, r.mass, r.substance, r.parcels, r.view);
    for (const b of given(m.quality)) me.load_quality(b);
    for (const b of given(m.layers)) me.load_layers(b);
    for (const b of given(m.views)) me.load_views(b);
    me.set_particle_view(particleView);
    for (const b of given(m.wind)) me.load_wind(b);
    setWaves(m, me);
    if (m.shores) me.set_shores(m.shores.edges, m.shores.types);
    if (m.mouth) me.set_inside(m.mouth.inside);
    // Parcels go into the marsh beside the mesh on the flood and come back on the ebb (#134).
    if (m.storage) me.set_storage(m.storage.nodes, m.storage.reach, m.storage.rows, m.storage.levels, m.storage.volumes);
    if (m.mouth?.bays) {
      // Bay k (1 for the first) is area k, after the estuary's own (area 0): see planAreas.
      const of = m.mouth.bays.of;
      me.set_areas(Uint8Array.from(of, (k) => (k > 0 && k < AREAS ? 1 << k : 0)));
    }
    if (netFlow) me.set_net_flow(true);
    m.engine = me;
  }
  region = makeRegion();
  region.set_shown(shownPart);
  if (skimming) region.set_skimming(skimming.start, skimming.capacity);
  run(t);
  forgetDays(t); // the releases' days are replayed: the engines need only those from here on
  e.seed_flow_particles(particles);
  for (const l of lines) l.engine!.seed_flow_particles(l.count);
  for (const net of nets) net.engine!.seed_flow_particles(net.count);
  for (const m of meshes) m.engine!.seed_flow_particles(meshFlowParticles(meshArea(m)));
}

/** A network engine's joins to the other reaches (index.json `handoffs`): the channels a mesh tracks,
 * the cuts where one takes over, and the exports that carry on into a loaded canal (`net.outlets`). */
function joinNetwork(net: Net, ne: NetworkEngine): { owned: number[]; cuts: NonNullable<NonNullable<Index["handoffs"]>[number]["cuts"]> } {
  const owned = index?.handoffs?.filter((h) => h.from === net.id && h.owned && meshes.some((m) => m.id === h.to)).flatMap((h) => h.owned!) ?? [];
  ne.set_handoff(Uint32Array.from(owned));
  const cuts = index?.handoffs?.filter((h) => h.from === net.id && h.cuts && meshes.some((m) => m.id === h.to)).flatMap((h) => h.cuts!) ?? [];
  ne.set_cuts(Uint32Array.from(cuts.map((c) => c.element)), Float64Array.from(cuts.map((c) => c.at)), Uint8Array.from(cuts.map((c) => (c.inside === "down" ? 1 : 0))));
  // Exports feeding a canal that is loaded carry on into it; the rest leave the model.
  net.outlets = [];
  const at: number[] = [];
  for (const h of index?.handoffs ?? []) {
    const to = nets.find((n) => n.id === h.to);
    if (h.from !== net.id || !h.outlets || !to) continue;
    for (const o of h.outlets) {
      const i = net.exportAt.get(o.export);
      const node = to.nodeIndex.get(o.node);
      if (i === undefined || node === undefined) continue;
      at.push(i);
      net.outlets.push({ to: to.id, node });
    }
  }
  ne.set_outlets(Uint32Array.from(at));
  return { owned, cuts };
}

// --- Where did this come from? (#196) ------------------------------------------------------------

/** Parcels traced back from a place (FDMR's choice: shares to within about 1.5% at 95%). */
const BACK_PARCELS = 4000;
/** The hours back a trace shows where the water was (the issue's 1, 3, 7 and 14 days, and 6 h). */
const BACK_LAGS_H = [6, 24, 72, 168, 336];

/** Trace the water at a place at time `r.t` back through the networks and meshes (crates/fdmr-compute
 * backtrace.rs), on fresh engines of their own built at `r.t` from the published flows, as far back as
 * `r.days` or the flows go. The engines shown are left as they were. */
async function backtrace(r: Extract<Request, { type: "backtrace" }>): Promise<BackTrace> {
  const first = Math.min(...[...nets.map((n) => n.days), ...meshes.map((m) => m.dayNames)].map((d) => (d.length ? dayStart(d[0]) : Infinity)));
  const from = Math.max(r.t - r.days * DAY, first);
  const flows = [...nets.flatMap((n) => [n.channels, n.nodeDays, ...(n.linkDays ? [n.linkDays] : [])]), ...meshes.map((m) => m.days)];
  // Held for these engines alone (not given to those running now), let go at the next rebuild (keepDays).
  await Promise.all(flows.map((s) => s.want(from - BEHIND_S, r.t + BEHIND_S, false)));
  const days = (s: DayFiles) => s.all(from - BEHIND_S);
  const tracer = new Substance(NaN); // a conservative tracer: nothing decays backward
  const netEngines = new Map<string, NetworkEngine>();
  const meshEngines = new Map<string, MeshEngine>();
  let reg: Region | undefined;
  // Track each handle before loading its first file. A failed load must also
  // release the temporary Wasm engines, without touching the live region.
  try {
    for (const net of nets) {
      const T = net.topo;
      const ne = new NetworkEngine(T.up, T.down, T.length, T.nodes, T.sea, T.pools, T.linkPool, T.linkNode, r.t, 2031, NETWORK_DISPERSION);
      netEngines.set(net.id, ne);
      for (const b of days(net.channels)) ne.load_channels(b);
      for (const b of days(net.nodeDays)) ne.load_nodes(b);
      if (net.linkDays) for (const b of days(net.linkDays)) ne.load_links(b);
      joinNetwork(net, ne);
      if (r.network?.id === net.id) ne.add_release(r.network.element, r.network.fraction, T.length[r.network.element], r.t, 0, 1, tracer, BACK_PARCELS);
    }
    for (const m of meshes) {
      const me = new MeshEngine(m.x, m.y, m.depth, m.triangles, m.open, m.handoff, m.handoffId, r.t, 2032, MESH_DIFFUSIVITY);
      meshEngines.set(m.id, me);
      if (m.diffusivity) me.set_node_diffusivity(m.diffusivity);
      for (const b of days(m.days)) me.load_day(b);
      if (r.mesh?.id === m.id) me.add_release(r.mesh.triangle, r.mesh.w1, r.mesh.w2, r.t, 0, 1, tracer, BACK_PARCELS, 1);
    }
    reg = makeRegion(netEngines, meshEngines, false);
    const netOrder = nets.filter((n) => netEngines.has(n.id));
    const meshOrder = meshes.filter((m) => meshEngines.has(m.id));
    const lags: BackLag[] = [];
    const reachedHours = Math.floor((r.t - from) / 3600);
    const wanted = BACK_LAGS_H.filter((h) => h < reachedHours);
    const reply = (done: boolean): BackTrace => ({ type: "backtrace", t: r.t, reach: r.network?.id ?? r.mesh?.id ?? "", parcels: BACK_PARCELS, reachedHours, lags: [...lags], done });
    const hours = [...wanted, reachedHours];
    for (const [i, h] of hours.entries()) {
      reg.step_back_to(r.t - h * 3600);
      lags.push(backLag(h, reg, netOrder, meshOrder, netEngines, meshEngines, r.t));
      // Each lag as it is done: the nearest are back in seconds, two weeks of the Bay's tides take longer.
      if (i < hours.length - 1) post(reply(false));
    }
    return reply(true);
  } finally {
    reg?.free();
    tracer.free();
    for (const e of netEngines.values()) e.free();
    for (const e of meshEngines.values()) e.free();
  }
}

/** The water traced back `hours`: where each parcel is, the shares by area and by source, and their sum. */
function backLag(
  hours: number, reg: Region, netOrder: Net[], meshOrder: Mesh[],
  netEngines: Map<string, NetworkEngine>, meshEngines: Map<string, MeshEngine>, t: number,
): BackLag {
  const share = new Map<string, BackLag["areas"][number]>();
  const add = (area: BackLag["areas"][number]["area"], s: number) => {
    const k = JSON.stringify(area);
    const o = share.get(k) ?? { area, share: 0 };
    o.share += s;
    share.set(k, o);
  };
  const each = 1 / BACK_PARCELS;
  const meshOut: BackLag["meshes"] = [];
  for (const m of meshOrder) {
    const f = meshEngines.get(m.id)!.frame([], false);
    const triangle = f.parcel_triangle, weights = f.parcel_weights;
    f.free();
    for (const k of triangle) {
      const bay = m.mouth?.bays ? m.mouth.bays.of[k] : 0;
      if (bay > 0 && m.mouth?.bays) add({ bay: m.mouth.bays.names[bay - 1] }, each);
      else if (m.mouth?.inside[k]) add({ mouth: m.mouth.name }, each);
      else add(m.mouth ? { reach: m.id, outside: m.mouth.name } : { reach: m.id }, each);
    }
    if (triangle.length) meshOut.push({ id: m.id, triangle, weights });
  }
  const netOut: BackLag["networks"] = [];
  for (const n of netOrder) {
    const f = netEngines.get(n.id)!.frame([], false);
    const element = f.parcel_element, fraction = f.parcel_fraction;
    f.free();
    if (element.length) {
      add({ reach: n.id }, element.length * each);
      netOut.push({ id: n.id, element, fraction });
    }
  }
  // Where it came in, so far: grouped by reach and inflow, each with the median time ago.
  const c = reg.came_from();
  const idOf = new Map(netOrder.map((n) => [n.id, new Map([...n.nodeIndex.entries()].map(([id, k]) => [k, id]))]));
  const groups = new Map<string, { src: Omit<BackSource, "share" | "hoursAgo">; mass: number; ago: number[] }>();
  for (let i = 0; i + 4 < c.length; i += 5) {
    const [kind, idx, at, when, mass] = [c[i], c[i + 1], c[i + 2], c[i + 3], c[i + 4]];
    const reach = kind === 0 ? netOrder[idx]?.id ?? "" : meshOrder[idx]?.id ?? "";
    let src: Omit<BackSource, "share" | "hoursAgo"> = { reach, kind: "sea" };
    if (at >= 0 && kind === 0) {
      const n = netOrder[idx];
      if (at < n.topo.nodes) {
        const id = idOf.get(n.id)?.get(at);
        const river = index?.handoffs?.find((h) => h.to === n.id && h.node === id && h.node !== undefined)?.from;
        src = { reach, kind: "inflow", node: id, ...(river ? { river } : {}) };
      } else src = { reach, kind: "inflow", pool: n.poolIds[at - n.topo.nodes] };
    }
    const k = JSON.stringify(src);
    const g = groups.get(k) ?? { src, mass: 0, ago: [] };
    g.mass += mass;
    g.ago.push((t - when) / 3600);
    groups.set(k, g);
  }
  const sources: BackSource[] = [...groups.values()]
    .map((g) => ({ ...g.src, share: g.mass, hoursAgo: g.ago.sort((a, b) => a - b)[Math.floor(g.ago.length / 2)] }))
    .sort((a, b) => b.share - a.share);
  const mb = reg.mass_balance();
  const lost = mb.lost_at_join;
  mb.free();
  const areas = [...share.values()].sort((a, b) => b.share - a.share);
  // The mass check: the engine's own sums (parcels in the water, traced to a source, lost at a join).
  const total = reg.mass_in_water_back() + sources.reduce((s, x) => s + x.share, 0) + lost;
  return { hours, meshes: meshOut, networks: netOut, areas, sources, lost, total };
}

/** A mesh's water surface, m²: its triangles' area. */
function meshArea(m: Mesh): number {
  const { x, y, triangles: t } = m;
  let a2 = 0;
  for (let i = 0; i + 2 < t.length; i += 3) {
    const [a, b, c] = [t[i], t[i + 1], t[i + 2]];
    a2 += Math.abs((x[b] - x[a]) * (y[c] - y[a]) - (x[c] - x[a]) * (y[b] - y[a]));
  }
  return a2 / 2;
}

/** Run every reach on to `to` together, passing parcels across every join. */
function run(to: number): void {
  region?.step_to(to);
}

/** The region of the reaches just built: each join of index.json `handoffs`
 * given to it as plain numbers (reaches by the index the region gave them).
 * By default the engines running now; or the networks' and meshes' given,
 * with the rivers or without (a trace backward, #196). */
function makeRegion(
  netEngines: Map<string, NetworkEngine> = new Map(nets.filter((n) => n.engine).map((n) => [n.id, n.engine!])),
  meshEngines: Map<string, MeshEngine> = new Map(meshes.filter((m) => m.engine).map((m) => [m.id, m.engine!])),
  withRivers = true,
): Region {
  const r = new Region();
  // Tributaries upstream first (as `lines` is sorted), then the main river.
  const rivers: [string, Engine][] = withRivers ? [...lines.filter((l) => l.engine).map((l): [string, Engine] => [l.id, l.engine!]), [riverId, engine!]] : [];
  const riverAt = new Map(rivers.map(([id, e]) => [id, r.add_river(e)]));
  const netAt = new Map(nets.filter((n) => netEngines.has(n.id)).map((n) => [n.id, r.add_network(netEngines.get(n.id)!, n.canal)]));
  const meshAt = new Map(meshes.filter((m) => meshEngines.has(m.id)).map((m) => [m.id, r.add_mesh(meshEngines.get(m.id)!)]));
  const hs = index?.handoffs ?? [];
  // Each river into a network's channel or part way along another river; a
  // handoff to a reach that is not loaded loses what reaches it, on the books.
  for (const [id, from] of riverAt) {
    // A river dividing in two (a bifurcation): each share of its water to each branch.
    const split = hs.filter((k) => k.from === id && k.at_m !== undefined && k.share !== undefined);
    if (split.length === 2) {
      const [a, b] = split.map((k) => riverAt.get(k.to));
      if (a === undefined || b === undefined) r.river_lost(from);
      else r.river_split(from, a, split[0].at_m!, b, split[1].at_m!, split[0].share!);
      continue;
    }
    const h = hs.find((k) => k.from === id && (k.node !== undefined || k.at_m !== undefined));
    if (!h) continue;
    if (h.at_m !== undefined) {
      const to = riverAt.get(h.to);
      if (to === undefined) r.river_lost(from);
      else r.river_to_river(from, to, h.at_m);
      continue;
    }
    const to = netAt.get(h.to);
    const c = nets.find((n) => n.id === h.to)?.entries.get(id);
    if (to === undefined || c === undefined) r.river_lost(from);
    else r.river_to_network(from, to, c.channel, c.at_m);
  }
  for (const net of nets) {
    const ni = netAt.get(net.id);
    if (ni === undefined) continue;
    // Exports into a loaded canal (net.outlets is in set_outlets order).
    net.outlets.forEach((o, k) => {
      const to = netAt.get(o.to);
      if (to !== undefined) r.outlet(ni, k, to, o.node);
    });
    // Its crossings into each mesh, both ways. The cuts are numbered across
    // all of its joins into meshes, in order, as build gave them to set_cuts.
    let base = 0;
    for (const h of hs) {
      const mi = meshAt.get(h.to);
      if (h.from !== net.id || mi === undefined) continue;
      const cuts = h.cuts ?? [];
      cuts.forEach((c, k) => {
        r.cut_out(ni, base + k, mi, c.x, c.y);
        r.crossing_back(mi, ni, true, base + k, c.x, c.y);
      });
      for (const j of h.junctions ?? []) {
        r.junction_out(ni, j.node, mi, j.x, j.y);
        r.crossing_back(mi, ni, false, j.node, j.x, j.y);
      }
      base += cuts.length;
    }
  }
  // Each mesh's handoff edges, by id, to the network or the mesh each hands to.
  for (const m of meshes) {
    const mi = meshAt.get(m.id);
    if (mi === undefined) continue;
    m.handoffTo.forEach((to, edge) => {
      const ni = netAt.get(to);
      const mo = meshAt.get(to);
      if (ni !== undefined) r.edge(mi, edge, ni);
      else if (mo !== undefined) r.mesh_edge(mi, edge, mo); // two meshes meeting along a line (#113)
    });
  }
  return r;
}

/** Play on to `to`. Never backwards: going back is a seek, a full rebuild, and
 * a request computed from an older frame must not cause one. */
function advance(to: number): void {
  if (!engine || to <= engine.time()) return;
  // Never past the days held: playing waits at a day still coming (#133).
  run(Math.min(to, heldUntil(engine.time())));
  // The days left behind let go of, files and engines' copies alike (#182).
  keepDays(engine.time());
  forgetDays(engine.time());
}

/** Certainty at time t. One reach, and certainty never rises with time, so a
 * parcel's lowest certainty so far is the reach's certainty now (spec 8.2). */
function certaintyAt(t: number): number {
  const i = Math.max(0, Math.min(certainty.length - 1, Math.round((t - start) / step)));
  return certainty[i] ?? 1;
}

/** A reach's own certainty at time t, on its own time axis (format 1.1: the
 * Delta's and the Bay's are their own), so each reach fades by its own (#60). */
function reachCertainty(id: string, t: number): number {
  const r = index?.reaches.find((x) => x.id === id);
  if (!r?.certainty?.length) return certaintyAt(t);
  const t0 = r.time?.start ? epoch(r.time.start) : start;
  const st = r.time?.step_s ?? step;
  const first = r.kind === "1d-tidal-network" ? t0 + st : t0;
  const i = Math.max(0, Math.min(r.certainty.length - 1, Math.round((t - first) / st)));
  return r.certainty[i] ?? 1;
}

/** Model history before the cycle cutoff, then forecast or rough guide by certainty.
 * Historical model fields are not observations, even when their inputs are measured. */
function words(c: number, t: number): Words {
  if (t <= now) return "model_history";
  return c >= 0.5 ? "forecast" : "rough_guide";
}

/** The field a layer shows, by its name in the published files. */
// Mixing (#181): Fischer's estuarine Richardson number, which only a tidal network publishes.
const FIELD: Partial<Record<Layer, string>> = { temperature: "temperature", salinity: "salinity", mixing: "ri_e", sediment: "ssc", level: "level", depth: "depth" };

/** The fields a reach's engine is asked for, for the layer: the layer's own field. */
function fieldsFor(kind: "river" | "network" | "mesh"): string[] {
  if (layer === "speed" || (kind === "river" && layer === "salinity") || (kind !== "network" && layer === "mixing")) return [];
  const f = FIELD[layer];
  return f ? [f] : [];
}

/** Water level is shown "either side of mean level" (spec 8.4): the engine
 * gives each place's level less its own mean over the days held. */
const lessMean = () => layer === "level";

type Shown = { particleValue?: Float32Array };

/** A river reach at this moment, from its engine's one frame (#98). */
function riverFrame(e: Engine, id: string, cats: Int8Array): Omit<LineFrame, "id" | "certainty"> {
  const f = e.frame(fieldsFor("river"), lessMean());
  const out = { particleX: f.particle_x, particleLateral: f.particle_lateral, particleSpeed: f.particle_speed, parcelX: f.parcel_x, parcelConcentration: f.parcel_concentration };
  const values = f.values;
  f.free();
  const n = out.particleX.length;
  let shown: Shown = {};
  if (layer === "speed") shown = { particleValue: Float32Array.from(out.particleSpeed) };
  // The rivers above the Delta are fresh water: shown as fresh, not measured.
  else if (layer === "salinity") shown = { particleValue: new Float32Array(n).fill(RIVER_SALINITY_PSU) };
  else if (FIELD[layer]) shown = { particleValue: values }; // NaN where the river's field is not published
  const st = id === riverId ? starts : lines.find((l) => l.id === id)?.starts;
  const fl = st ? particleFlood(id, cats, n, (i) => elementAt(st, out.particleX[i])) : undefined;
  return { ...out, ...shown, ...(fl ? { particleFlood: fl } : {}) };
}

/** A network reach at this moment, from its engine's one frame (#98). */
function networkFrame(n: Net, t: number, cats: Int8Array): NetworkFrame {
  const f = n.engine!.frame(fieldsFor("network"), lessMean());
  const out = {
    id: n.id,
    certainty: reachCertainty(n.id, t),
    velocity: f.velocity,
    particleElement: f.particle_element,
    particleFraction: f.particle_fraction,
    particlePool: f.particle_pool,
    parcelElement: f.parcel_element,
    parcelFraction: f.parcel_fraction,
    parcelConcentration: f.parcel_concentration,
  };
  const values = f.values;
  f.free();
  const v = out.velocity;
  let shown: Shown = {};
  if (layer === "speed") shown = { particleValue: Float32Array.from(out.particleElement, (k) => (k < v.length ? Math.abs(v[k]) : NaN)) };
  else if (FIELD[layer]) shown = { particleValue: values };
  const fl = particleFlood(n.id, cats, out.particleElement.length, (i) => out.particleElement[i]);
  // Separate read-only observations of the cells, independent of particle
  // sampling density, tide averaging and the release simulation's RNG.
  const field = FIELD[layer];
  const water = n.ground.length ? wetCells(
    n.ground, n.engine!.pool_field("volume"), n.poolAreas.length, layer,
    field && ["temperature", "salinity", "ssc"].includes(field) ? n.engine!.pool_field(field) : undefined,
  ) : {};
  return { ...out, ...shown, ...water, ...(fl ? { particleFlood: fl } : {}) };
}

/** A mesh reach at this moment, from its engine's one frame (#98). */
function meshFrame(m: Mesh, t: number): MeshFrame {
  const f = m.engine!.frame(meshFields(m), lessMean());
  const out = {
    id: m.id,
    certainty: reachCertainty(m.id, t),
    particleTriangle: f.particle_triangle,
    particleWeights: f.particle_weights,
    particleSpeed: f.particle_speed,
    parcelTriangle: f.parcel_triangle,
    parcelWeights: f.parcel_weights,
    parcelConcentration: f.parcel_concentration,
  };
  const values = f.values;
  f.free();
  let shown: Shown = {};
  // Mesh speeds already have the precision and layout of the colour field.
  if (layer === "speed") shown = { particleValue: out.particleSpeed };
  else if (FIELD[layer]) shown = { particleValue: values };
  return { ...out, ...shown };
}

/** The region's mass balance, copied out of the engine for posting. */
function massBalance(r: Region): MassBalance {
  const b = r.mass_balance();
  const out = {
    released: b.released,
    inWater: b.in_water,
    pastEnd: b.past_end,
    decayed: b.decayed,
    pumped: b.exported,
    diverted: b.diverted,
    toSea: b.to_sea,
    toOcean: b.mesh_to_sea,
    inCanals: b.canal_in_water,
    downCanals: b.canal_exported,
    onBed: b.on_bed,
    lostAtJoin: b.lost_at_join,
    toAir: b.to_air,
    afloat: b.afloat,
    uptake: b.uptake,
    buried: b.buried,
    recovered: b.recovered,
    ashore: Array.from(r.ashore()),
    mouth: meshes.find((m) => m.mouth)?.mouth?.name ?? null,
    inside: b.inside,
    entered: b.entered,
    arrivals: arrivals(r),
    timescales: timescales(r),
  };
  b.free();
  return out;
}

/** The areas a parcel's visits are kept for (#197; fdmr_math::visits, at most `AREAS`): area 0
 * inside the mouth, then the estuary's bays in their published order, then each network reach
 * that is not a canal, until there are no more. */
function planAreas(): TimeScales["area"][] {
  const out: TimeScales["area"][] = [];
  const m = meshes.find((x) => x.mouth);
  if (m?.mouth) {
    out.push({ mouth: m.mouth.name });
    for (const bay of m.mouth.bays?.names ?? []) if (out.length < AREAS) out.push({ bay });
  } else out.push({});
  for (const net of nets) if (!net.canal && out.length < AREAS) out.push({ reach: net.id });
  return out;
}

/** The release's time scales in each area it came into (#197): `Region.visits`, `VISIT_FIELDS` numbers an area. */
function timescales(r: Region): TimeScales[] {
  const v = r.visits();
  const out: TimeScales[] = [];
  const val = (x: number) => (Number.isFinite(x) ? x : null);
  for (let k = 0; k < areas.length && (k + 1) * VISIT_FIELDS <= v.length; k++) {
    const a = v.subarray(k * VISIT_FIELDS, (k + 1) * VISIT_FIELDS);
    if (!a[0] || !(areas[k].mouth || areas[k].bay || areas[k].reach)) continue;
    out.push({
      area: areas[k],
      parcels: a[0],
      left: a[1],
      returned: a[2],
      inside: a[3],
      open: a[4],
      residenceMean: a[5],
      exposureMean: a[6],
      residenceMedian: val(a[7]),
      exposureMedian: val(a[8]),
      residenceP90: val(a[9]),
      exposureP90: val(a[10]),
      returnCoefficient: val(a[11]),
    });
  }
  return out;
}

/** Where the first oil reached each named beach (#114): from each parcel's first stranding, the
 * earliest within reach of the beach, and the mass that stranded within reach of it. */
function arrivals(r: Region): { beach: string; t: number; kg: number }[] {
  if (!beaches.length) return [];
  const s = r.strandings();
  const out = new Map<string, { t: number; kg: number }>();
  let i = 0;
  while (i < s.length) {
    const n = s[i++];
    for (let k = 0; k < n; k++, i += 4) {
      const [x, y, t, kg] = [s[i], s[i + 1], s[i + 2], s[i + 3]];
      for (const b of beaches) {
        if (Math.hypot(b.x - x, b.y - y) <= beachNear) {
          const o = out.get(b.name) ?? { t: Infinity, kg: 0 };
          out.set(b.name, { t: Math.min(o.t, t), kg: o.kg + kg });
        }
      }
    }
  }
  return [...out.entries()].map(([beach, v]) => ({ beach, ...v })).sort((a, b) => a.t - b.t);
}

function frame(seq?: number): void {
  if (!engine) return;
  const t = engine.time();
  const c = certaintyAt(t);
  const cats = floodCategories(t);
  // Linked tidal fields may stop days before the river. Leave the river clock
  // intact, but never portray a missing network sample as slow or still water.
  const networks: NetworkFrame[] = nets.filter(n => n.engine && availableAt(n.window, t,
    n.channels.hasAt(t) && n.nodeDays.hasAt(t) && (!n.linkDays || n.linkDays.hasAt(t)) &&
    (!QUALITY_LAYERS.has(layer) || (!!n.quality && n.quality.hasAt(t)))
  )).map(n => networkFrame(n, t, cats));
  const meshFrames: MeshFrame[] = meshes.filter((m) => m.engine).map((m) => meshFrame(m, t));
  const lineFrames: LineFrame[] = lines
    .filter((l) => l.engine)
    .map((l) => ({ id: l.id, certainty: reachCertainty(l.id, t), ...riverFrame(l.engine!, l.id, cats) }));
  const f: Frame = {
    type: "frame",
    seq,
    t,
    ...riverFrame(engine, riverId, cats),
    massBalance: massBalance(region!),
    certainty: c,
    words: words(c, t),
    lines: lineFrames,
    networks,
    meshes: meshFrames,
    layer,
    fickianM: releaseFickian,
    ...(flood ? { flood: { categories: cats, land: floodLand(t) } } : {}),
    ...(released ? { substance: substanceFrame(t) } : {}),
  };
  // A part's concentration is drawn on the plume's own scale (mg/L), in its own unit (`display`).
  const scale = released?.def.parts.find((p) => p.engine === shownPart)?.display ?? 1;
  if (scale !== 1) {
    for (const c of [f.parcelConcentration, ...lineFrames.map((l) => l.parcelConcentration), ...networks.map((n) => n.parcelConcentration), ...meshFrames.map((m) => m.parcelConcentration)]) {
      for (let i = 0; i < c.length; i++) c[i] *= scale;
    }
  }
  post(f, frameTransfers(f));
}

self.addEventListener("message", async (e: MessageEvent<Request>) => {
  const r = e.data;
  try {
    switch (r.type) {
      case "open":
        await open(r.cycle, r.reach, r.particles, r.substances);
        frame(r.seq);
        return;
      case "pool-banks": {
        const banks = r.segments.length ? new PoolBanks(r.segments) : null;
        poolBanks?.banks?.free();
        poolBanks = { reaches: new Set(r.reaches), banks };
        for (const net of nets) if (net.engine) setPoolMotion(net, net.engine);
        break;
      }
      case "seek":
        // The days about the time sought first (#133), then the engines there.
        await need(r.t);
        build(r.t);
        break;
      case "advance":
        advance(r.to);
        break;
      case "drift":
        region?.drift_frozen(r.dt);
        break;
      case "release": {
        const def = r.substance ? library?.substances.find((s) => s.id === r.substance) : undefined;
        if (r.substance && !def) throw new Error(`no substance ${r.substance} in the library`);
        // One substance at a time: another clears what was released before.
        if (def ? released?.def.id !== def.id : released !== null) clearReleases();
        if (def) await loadQuality(); // the water's temperature and salinity where it is released, and its mud
        // The days from the release on (#133): it is replayed from its start.
        await releaseDays(r.start);
        const water = def ? waterAt(r, r.start) : { speed: NaN, depth: NaN, temperature: NaN, salinity: NaN };
        const made = def
          ? substanceFor(def, r.amount ?? def.amount.default, water)
          : { substance: new Substance(hl(r.halfLife)), mass: r.mass, assumed: [], rates: {} };
        if (def && !released) released = { def, start: r.start, water, assumed: made.assumed, rates: made.rates, outfall: null };
        // An effluent's own flow against the channel's where it enters (#160): the
        // channel's water read over its run, a tidal day at most, and only where
        // its days are held (an engine reads a day it has not got as still water).
        if (def && released && def.amount.unit === "m3" && r.duration > 0) {
          await Promise.all(stores.map((s) => s.want(r.start - BEHIND_S, r.start + Math.min(r.duration, CHANNEL_WINDOW_S))));
          const until = Math.min(r.start + r.duration, timelineEnd, heldUntil(r.start));
          released.outfall = outfallFlows(r.amount ?? def.amount.default, r.duration, channelTimes(r.start, until - r.start).map((t) => waterAt(r, t)), widthAt(r));
        } else if (released) released.outfall = null;
        // Cleanup (#32): a containment boom where it is released, and skimmers from a delay.
        if (def?.cleanup && r.boom) made.substance.boom(def.cleanup.boom_m_s);
        if (def?.cleanup && r.skim && def.density_kg_m3) {
          // The wait: the visitor's, else the region's, else the library's (the Coast Guard's).
          const delay = r.skim.delay_h ?? places?.substances?.skim_delay_h ?? def.cleanup.skim_delay_h;
          skimming = { start: r.start + delay * 3600, capacity: effective_recovery(r.skim.rated_m3_h, def.cleanup.efficiency) * def.density_kg_m3 };
        }
        const base = { start: r.start, duration: r.duration, mass: made.mass, substance: made.substance };
        const net = r.network ? nets.find((n) => n.id === r.network!.id) : undefined;
        const mesh = r.mesh ? meshes.find((m) => m.id === r.mesh!.id) : undefined;
        if (r.mesh && mesh) {
          const view = r.view ?? 0;
          // The surface and near-bed currents, where the mesh has them: loaded for both
          // floating oil and 3-layer dissolved vertical shear dispersion (#111).
          if (view === 0 || view === 2 || view === 3) await loadViews();
          if (def?.floats) await loadFloating(); // the wind and the waves it moves with (#114)
          mesh.releases.push({ ...base, triangle: r.mesh.triangle, w1: r.mesh.w1, w2: r.mesh.w2, parcels: PARCELS_PER_RELEASE, view });
        } else if (r.line && lines.some((l) => l.id === r.line!.id)) {
          const l = lines.find((l) => l.id === r.line!.id)!;
          l.releases.push({ ...base, x: r.line.x });
          releaseFickian = fickianAt(l.starts, l.fickian, r.line.x);
        } else if (r.network && net) {
          const reach = index?.reaches.find((entry) => entry.id === net.id);
          const kd = bedCoefficient(reach, net.widths?.[r.network.element], def ? kdOf(def) : (r.kd ?? null));
          if (kd && !net.quality) await loadQuality();
          net.releases.push({ ...base, element: r.network.element, fraction: r.network.fraction, parcels: PARCELS_PER_RELEASE, kd });
        } else {
          riverReleases.push({ ...base, x: r.x });
          releaseFickian = fickianAt(starts, fickian, r.x);
        }
        if (r.mesh || r.network) releaseFickian = null;
        // What the release added (its currents, its wind), back to its start too.
        await releaseDays(r.start);
        build(engine ? engine.time() : r.start);
        break;
      }
      case "flow":
        netFlow = r.net; // net flow filters the tide out over every day held: all of them, as they come (#133)
        // The river above the Delta has no tide: its flow is the same either way.
        for (const net of nets) net.engine?.set_net_flow(netFlow);
        for (const m of meshes) m.engine?.set_net_flow(netFlow);
        break;
      case "phases": {
        // The mesh release run again from each quarter of the M2 tide (12.42 h) after its start (#114).
        const m = meshes.find((x) => x.releases.length);
        if (!m) break;
        const saved = m.releases.map((x) => ({ ...x }));
        const t0 = Math.min(...saved.map((x) => x.start));
        const now = engine ? engine.time() : t0;
        const rows = [];
        for (let k = 0; k < 4; k++) {
          const dt = (k * 12.4206 * 3600) / 4;
          m.releases = saved.map((x) => ({ ...x, start: x.start + dt }));
          // The days this run needs, fetched first (#133); build at its end keeps them all.
          const end = t0 + dt + r.hours * 3600;
          await Promise.all(stores.map((s) => s.want(t0 + dt - BEHIND_S, end)));
          build(end);
          run(end);
          const b = massBalance(region!);
          rows.push({ start: t0 + dt, afloat: b.afloat, toAir: b.toAir, ashore: b.ashore.reduce((a, v) => a + v, 0),
            inside: b.inside, entered: b.entered, toOcean: b.toOcean, first: b.arrivals[0] ? { beach: b.arrivals[0].beach, t: b.arrivals[0].t } : null });
        }
        m.releases = saved;
        await need(now);
        build(now);
        run(now);
        post({ type: "phases", hours: r.hours, rows });
        break;
      }
      case "backtrace":
        post(await backtrace(r));
        break;
      case "view":
        particleView = r.view;
        if (particleView !== 1) await loadViews();
        for (const m of meshes) m.engine?.set_particle_view(particleView);
        break;
      case "layer":
        layer = r.layer; // the level less its mean wants every day (#133)
        if (QUALITY_LAYERS.has(layer)) await loadQuality();
        break;
      case "depth":
        depth = r.depth;
        if (depth !== null) await loadLayers();
        break;
      case "clear":
        clearReleases();
        build(engine ? engine.time() : 0);
        break;
      case "part":
        shownPart = r.part;
        region?.set_shown(shownPart);
        break;
    }
    // The days just ahead of the time shown, of every kind of file now wanted (#133).
    ahead(shown());
    frame(r.seq);
  } catch (err) {
    post({ type: "error", request: r.type, message: String(err) });
  }
});
