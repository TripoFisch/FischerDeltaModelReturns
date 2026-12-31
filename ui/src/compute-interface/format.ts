// The JSON half of the published format (docs/format.md): index.json and each
// reach's geometry, as the model runner writes them. The compute engine's
// worker and the UI both read these files; their shapes are declared here
// once. Fields a reader here does not use are left out.

/** The format's name, in index.json `format`. */
export const FORMAT = "fdmr-flow-field";
/** The major version this reader knows: it refuses any other (docs/format.md). */
export const FORMAT_MAJOR = 1;

export interface TimeAxis {
  start: string;
  step_s: number;
  days: string[];
}

export interface ReachEntry {
  id: string;
  /** Published input conventions for a reach, when the writer supplies them. */
  assumptions?: { how?: string }[];
  /** Linked forecasts may have an earlier cycle than the enclosing region. */
  now?: string;
  kind?: string;
  certainty: number[];
  network?: boolean;
  dims?: number;
  /** A reach on its own schedule (version 1.1). */
  time?: Partial<TimeAxis> & { days: string[] };
  quality_fields?: string[];
  /** A network reach with a sediment run: the mud's settling velocity (#16). */
  sediment?: { settling_velocity_m_s: number };
  /** A mesh reach with fields in layers too (version 1.2, #122): `<day>.layers.fdf` for each of `days`. */
  layered?: { file: string; scheme: string; bounds: number[]; names: string[]; fields: string[]; days: string[] };
  /** Its currents in views over the depth (format 1.3, #111): the views, surface first, and the days with a views file. */
  views?: { file: string; names: string[]; fields: string[]; days: string[]; surface_m: number; bed: string };
  /** Its exchange at the mouth (#110): a file in the reach's own folder. */
  exchange?: string;
  /** A network's residence and exposure times by tide (#197): a file in the reach's own folder. */
  timescales?: string;
  /** The wind at 10 m at its nodes (#114): the days with a wind file. */
  wind?: { file: string; fields: string[]; days: string[] };
  /** The waves' Stokes drift on its open coast (#114): a file in the reach's own folder. */
  waves?: string;
  /** How many of its land edges have a bank type (#114): what floats can strand on them. */
  shores?: number;
  /** A network's: how many of its channels have a bank type (#139): what floats can strand on them. */
  banks?: number;
}

/** Where each flood's water was before it crossed the mouth (exchange.json `catchment`, #110). */
export interface Catchment {
  floods: number;
  parcels?: number;
  lags_h?: number[];
  /** By lag (h): [node, share] for each node near which some of it was. */
  share?: Record<string, [number, number][]>;
  beyond_open_sea?: Record<string, number>;
}

/** Residence time, exposure time and the return coefficient as maps, by
 * tide (#197): exchange.json's `timescales` for a mesh reach, a network
 * reach's own `timescales` file. Each point: `point_fields`, lon, lat, the
 * median residence and exposure times (days; null where most of its water
 * had not left by the end of the run), the return coefficient, the share
 * still inside. */
export interface TimeScaleMaps {
  point_fields?: string[];
  tides: { tide: string; release: string; run_days: number; tidal_day_range_m?: number; points: (number | null)[][] }[];
}

/** Where a join's line crosses a channel: the part beyond `at` on the
 * `inside` side is the other reach's. */
export interface Cut {
  element: number;
  at: number;
  inside: "up" | "down";
  /** The cut's place in the mesh's own coordinates, m. */
  x: number;
  y: number;
}

/** A junction inside a mesh where one of the network's own channels meets an
 * owned one. `node` here is the junction's index in the network geometry's
 * `nodes` (`id` is its id); everywhere else in the format `node` is a
 * junction's id. */
export interface MeshJunction {
  node: number;
  id: number;
  element: number;
  fraction: number;
  x: number;
  y: number;
}

/** A join between reaches (index.json `handoffs`). */
export interface Handoff {
  from: string;
  to: string;
  /** A river reach ending on a network: the junction id it enters. */
  node?: number;
  /** And the network's channels (by place in its geometry) whose water that river draws: the network draws no flow particles or banks there, nor offers them for releases (#189). */
  hidden?: number[];
  /** A river reach ending on another: where along it, m. */
  at_m?: number;
  /** A river dividing in two: the share (0 to 1) of its water entering this branch, measured at the cycle's time. */
  share?: number;
  /** A network meeting a mesh: the channels lying wholly in the mesh's water. */
  owned?: number[];
  cuts?: Cut[];
  junctions?: MeshJunction[];
  /** Declared interface coverage; missing crossings are not invented by the viewer. */
  support?: "supported" | "partial" | "unsupported";
  unsupported?: { channel: string; element?: number | null; name?: string; reason: string }[];
  /** A network's exports that carry on into the canals: each enters this junction (id) of the `to` network. */
  outlets?: { export: string; node: number }[];
}

export interface Index {
  status?: string;
  problems?: { step?: string }[];
  format: string;
  format_version: [number, number];
  /** Immutable published cycle folder name (e.g. "20261209T0700Z") so an opened `/current` session pins all subsequent day-file fetches to one coherent velocity field. */
  cycle?: string;
  timezone?: string;
  /** What the cycle ran with (#9): short fingerprints of the code, the region and the calibration. */
  model_version?: { code: string; region: string; calibration: string };
  /** The release that made the cycle, such as "1.1.0" (#171). */
  release?: string;
  time: TimeAxis;
  now: string;
  reaches: ReachEntry[];
  handoffs?: Handoff[];
  /** The cycle's overlays file, where it has one. */
  overlays?: string;
  /** The cycle's flood-stage file (flood.json), where the region has stages. */
  flood?: string;
  /** The sturgeon forecast (fishing.json), where the region has one. */
  fishing?: string;
  /** The kind of place each network's channels and pools are (places.json, #32), where the region gives them. */
  places?: string;
  /** The region's charted features (charts.json, tools/enc.py), copied beside the index, where it has them. */
  charts?: string;
  /** True where the region has a seabed built beside the basemap (basemap/<region>.seabed.*, tools/seabed.py; #165). */
  seabed?: boolean;
  /** Water no reach carries (unmodelled_water.json, #117): points to show as grey dots. */
  unmodelled_water?: string;
  /** Cartographic water support for particle placement only; never hydraulic geometry. */
  display_water?: string;
  /** Places to start a spill at sea (spills.json, #114). */
  spills?: string;
  /** A what-if's file set (#130): what was changed, and how each edit went. */
  whatif?: WhatIfAbout;
  /** Optional opening camera view from region.toml when no #view= hash is present. */
  initial_view?: { lon: number; lat: number; zoom: number };
  /** The model version this cycle's folder is (#172), where the region publishes several. */
  version?: string;
  /** Every model version this cycle publishes, side by side (#172; docs/format.md "Model versions"). */
  versions?: Versions;
}

/** One model version (index.json `versions.list`, #172). */
export interface ModelVersionEntry {
  id: string;
  ledger_kind?: string;
  name: string;
  about: string;
  /** Its folder, relative to the cycle's: "" for the default, "versions/<id>/" for another. */
  path: string;
  release?: string;
  model_version?: { code: string; region: string; calibration: string } | null;
  /** The reaches it publishes from its own model; every other reach is the default's. */
  own: string[];
  /** For each of those, its fields and quality fields. */
  layers: Record<string, string[]>;
}

/** The model versions a cycle publishes, and the region's default (index.json `versions`). */
export interface Versions {
  default: string;
  list: ModelVersionEntry[];
}

/** What a what-if changed (index.json `whatif`, docs/format.md "What-ifs"). */
export interface WhatIfAbout {
  id: string;
  title: string;
  received?: string;
  edits: { edit: string; made: boolean; how?: string; why?: string }[];
  assumptions: string[];
}

/** Water no reach carries (unmodelled_water.json): representative points, lon and lat. */
export interface UnmodelledWater {
  points: [number, number][];
  built?: string;
  attribution?: string;
}

/** One stretch element's category over its reach's steps: [step, category]
 * at each change (0 below, 1 action, 2 minor, 3 moderate, 4 major; -1 unknown). */
export interface FloodStretch {
  gauge: string;
  reach: string;
  element: number;
  distance_m: number;
  how: "rating" | "level";
  t0: number;
  step_s: number;
  category: [number, number][];
  now: { stage_m: number | null; category: number };
  peak?: { t: number; stage_m: number; category: number; beyond_rating?: boolean };
}

/** A gauge with published flood stages (flood.json `gauges`). */
export interface FloodGauge {
  id: string;
  source: string;
  name: string;
  lon: number;
  lat: number;
  reaches?: string[];
  datum?: string;
  url?: string;
  read?: string;
  meaning?: string;
  /** Its stages, m on its own datum, by category name. */
  stages_m: Record<string, number>;
  stages_ft?: Record<string, number>;
  /** The model at the gauge's own element on each reach it stands on. */
  model: { reach: string; element: number; how: string; now: FloodStretch["now"]; peak?: FloodStretch["peak"] }[];
  /** Its own measured level against its stages, where it names a station. */
  measured?: { t: number; level_m: number; category: number };
}

/** The cycle's flood stages (docs/format.md, flood.json). */
export interface FloodFile {
  categories: string[];
  stretch_m: number;
  gauges: FloodGauge[];
  stretches: FloodStretch[];
  /** Land cells (by their place in `file`'s `cells`) lower than the water beside a stretch over flood stage, and when. */
  land?: { file: string; cells: { cell: number; t0: number; step_s: number; steps: [number, number][] }[] };
  gaps: { gauge?: string; reach?: string; why: string }[];
}

/** The land overlay's cells (flood_land.json): gauge and reach (by place), element, ground (m), west, south, east, north. */
export interface FloodLand {
  band_m: number;
  cells: [number, number, number, number, number, number, number, number][];
}

/** A river reach (`geometry/<reach>.json`, dims 1). */
export interface LineGeometry {
  /** Published reach id. Legacy geometry may only supply the coordinates. */
  reach?: string;
  /** `width_m`: the water's surface width there; `fickian_m`: how far below a release Fischer's dispersion holds. */
  elements: { start_m: number; end_m: number; width_m?: number; fickian_m?: number }[];
  /** One polyline per element, (lon, lat), upstream to downstream. */
  lines: [number, number][][];
}

/** A channel network (dims 1, `network`: true). Junctions are by id. */
export interface NetworkGeometry {
  /** `width_m`: the channel's mean water-surface width. `display_width_m`: cartographic lateral span across an open bay/lagoon polygon (display-only, never alters hydraulic conveyance or particle mass). `manning`, `dispersion_m`, `bottom_m` (up and down ends): the
   * channel's own values, where published (#177). `name`: the network's own name for it, where it has one. */
  elements: { id: number; up: number; down: number; start_m?: number; end_m: number; width_m?: number; display_width_m?: number; ambient_width_m?: number; name?: string; manning?: number; dispersion_m?: number; bottom_m?: [number, number]; bank?: string }[];
  nodes: { id: number; lon: number; lat: number; kind?: string; name?: string }[];
  lines: [number, number][][];
  /** `lon`, `lat`: where the pool lies, if published. `points`: places spread
   * evenly over its mapped water, if published. */
  pools?: {
    id: string;
    nodes: number[];
    area_m2: number;
    /** Its bottom's elevation, m. */
    bottom_m?: number;
    /** Finite-volume ground cell. Its area is a footprint, wet only at a given time. */
    floodplain_cell?: boolean;
    lon?: number;
    lat?: number;
    points?: [number, number][];
    /** GeoJSON MultiPolygon coordinates. Each exterior is followed by its islands. */
    polygons?: [number, number][][][];
    /** Legacy outlines may be open member ways. */
    outline?: [number, number][][];
  }[];
  links?: { pool: string; node: number }[];
  exports?: { name: string; label?: string; node?: number; pool?: string }[];
  /** Each gate at its junction, and the channel end or pool it closes (#177); listed and empty: no gates. */
  gates?: { name: string; node: number; channel?: number; pool?: string }[];
}

/** A triangular mesh (dims 2). */
export interface MeshGeometry {
  lon: number[];
  lat: number[];
  /** The nodes in the source model's planar projection, m. */
  x: number[];
  y: number[];
  depth_m: number[];
  /** Node triples, counter-clockwise in x, y. */
  triangles: [number, number, number][];
  /** Boundary edges that are not land: `open`, and one per handoff, by the reach handed to. */
  edges: Record<string, [number, number][]>;
  /** Each node's horizontal diffusivity, m²/s, where published (#10). */
  diffusivity_m2s?: number[];
  /** Typed land edges and each one's bank type (substances/banks.toml id), where the region gives them (#114). */
  shores?: { edges: [number, number][]; types: string[] };
  /** The mouth (#114): its name, and "1" for each triangle inside it, "0" for the rest; with the
   * estuary's bays (#197): their names, and for each triangle the number of its bay (1 for the
   * first, "0" for none). */
  mouth?: { name: string; inside: string; bays?: { names: string[]; of: string } };
  /** Tidal marsh and flats beside the mesh (#134): each unit's mouth node, the reach about it it draws
   * its water from (m), and its water (m³) against the mesh's level there (m, the mesh's datum). */
  storage?: { name: string; node: number; reach_m: number; area_km2: number; prism_m3: number; levels: number[]; volumes: number[] }[];
}

/** The waves' surface Stokes drift on a mesh's open coast (`<reach>/waves.json`, #114). */
export interface Waves {
  t0: number;
  step_s: number;
  stokes_u: (number | null)[];
  stokes_v: (number | null)[];
  source: string[];
  nodes: number[];
}

/** Why this reader cannot read an index (not this format, or a major
 * version it does not know); null when it can. */
export function formatProblem(ix: { format?: unknown; format_version?: unknown }): string | null {
  if (ix.format !== FORMAT) return `not a published flow field (format ${JSON.stringify(ix.format)})`;
  const v = ix.format_version;
  if (!Array.isArray(v) || v[0] !== FORMAT_MAJOR) {
    return `published in format version ${Array.isArray(v) ? v.join(".") : "?"}; this viewer reads version ${FORMAT_MAJOR}`;
  }
  return null;
}
