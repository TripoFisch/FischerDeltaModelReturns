// The interface between the UI and the compute engine (specification section 4.2).
// The UI sends requests and draws what comes back. These types are all the UI
// knows about the compute side.

/** What colours the water (specification 3.5). */
export type Layer = "plain" | "contaminant" | "speed" | "temperature" | "salinity" | "mixing" | "sediment" | "level" | "depth";

/** Requests from the UI to the compute engine. Times are seconds since 1970 UTC.
 * Each carries a number (`seq`, set by connect()) that the frame answering it repeats. */
export type Request = { seq?: number } & (
  /** `substances`: the substance library's URL (substances.json, #32). */
  | { type: "open"; cycle: string; reach: string; particles: number; substances?: string }
  /** Mapped outer and inner edges (lon, lat, lon, lat). Ambient pool drift only. */
  | { type: "pool-banks"; reaches: string[]; segments: Float64Array }
  | { type: "seek"; t: number }
  | { type: "advance"; to: number }
  | { type: "drift"; dt: number }
  | {
      type: "release";
      x: number; // chainage, m, on the river
      /** Release on another river reach (a tributary) instead: its id and chainage, m. */
      line?: { id: string; x: number };
      /** Release into a network reach instead: a channel and how far along it (0..1). */
      network?: { id: string; element: number; fraction: number };
      /** Release into a mesh reach instead: a triangle and two barycentric weights (its second and third nodes). */
      mesh?: { id: string; triangle: number; w1: number; w2: number };
      start: number;
      duration: number; // s; 0 for all at once
      mass: number; // kg
      halfLife: number | null; // s
      /** Sticks to suspended sediment: its partition coefficient, L/kg (a network reach with a sediment run). */
      kd?: number | null;
      /** A substance from the library (#32) instead of a plain tracer: its id,
       * and the amount in the library's unit for it (`amount.unit`), which
       * replaces `mass`; `halfLife` and `kd` are then the library's. A
       * release of another substance than the last clears the releases first:
       * one substance at a time. */
      substance?: string;
      amount?: number;
      /** In a mesh reach, the currents it moves in (#111): 0 as its substance
       * takes (what floats at the surface), 1 the depth mean (dissolves), 2
       * the surface (floats), 3 near the bed (sinks). */
      view?: number;
      /** Cleanup of an oil (#32): a containment boom where it is released, and
       * skimmers of a rated throughput, m³/h, at work after a delay, hours. */
      boom?: boolean;
      /** `delay_h` null: the region's wait, else the library's. */
      skim?: { rated_m3_h: number; delay_h: number | null };
    }
  /** The currents the flow particles move in, in a mesh reach that publishes
   * views (#111): 1 the depth mean, 2 the surface, 3 near the bed. */
  | { type: "view"; view: number }
  /** The release on a mesh run again from each quarter of a tide (#114), `hours` each: which tide is worst. */
  | { type: "phases"; hours: number }
  /** Where the water at a place at time `t` came from (#196): traced back `days` days (or as far as the
   * published flows go) from a network's channel or a mesh's triangle, as a release is placed. */
  | {
      type: "backtrace";
      t: number;
      days: number;
      network?: { id: string; element: number; fraction: number };
      mesh?: { id: string; triangle: number; w1: number; w2: number };
    }
  /** Show this part of the substance released (its `parts`, by `engine` number). */
  | { type: "part"; part: number }
  | { type: "clear" }
  | { type: "layer"; layer: Layer }
  /** Show a mesh's layered fields in one depth layer (counted from the surface, as
   * Ready's `depthLayers`), or the depth mean (null). */
  | { type: "depth"; depth: number | null }
  /** Show the flow particles on the flow net over the tides, or moment by moment (spec 3.5). */
  | { type: "flow"; net: boolean });

/** Another river reach (a tributary, from its own dam) at one moment, laid
 * out as the main river's fields in Frame. */
export interface LineFrame {
  id: string;
  /** This reach's own certainty at the frame's time (specification 8.2). */
  certainty: number;
  particleX: Float64Array;
  particleLateral: Float32Array;
  particleSpeed: Float64Array;
  parcelX: Float64Array;
  parcelConcentration: Float64Array;
  particleValue?: Float32Array;
  /** Each flow particle's water against its flood stage (flood.json's category; 0 where none). */
  particleFlood?: Uint8Array;
}

/** A network reach at one moment. Positions are an element (a channel; pools
 * follow the channels, at `channels + pool`) and a fraction along it, 0 at its
 * upstream junction. */
export interface NetworkFrame {
  id: string;
  /** This reach's own certainty at the frame's time (specification 8.2). */
  certainty: number;
  /** Each channel's mean velocity, m/s, positive downstream. */
  velocity: Float32Array;
  particleElement: Uint32Array;
  particleFraction: Float32Array;
  /** Each particle's place on its pool's water, flat (lon, lat); NaN where it
   * is not in a pool with mapped water. A pool's particles drift there. */
  particlePool: Float64Array;
  /** Only active floodplain cell pool indices, and corresponding layer values. */
  wetGround?: Uint32Array;
  groundValue?: Float32Array;
  parcelElement: Uint32Array;
  parcelFraction: Float32Array;
  /** Concentration where each parcel is, kg/m3. */
  parcelConcentration: Float64Array;
  /** The layer's value where each flow particle is (NaN where there is none). */
  particleValue?: Float32Array;
  /** Each flow particle's water against its flood stage (flood.json's category; 0 where none). */
  particleFlood?: Uint8Array;
}

/** A mesh reach (such as a bay) at one moment. Positions are a triangle and
 * two barycentric weights (for its second and third nodes), two per thing. */
export interface MeshFrame {
  id: string;
  /** This reach's own certainty at the frame's time (specification 8.2). */
  certainty: number;
  particleTriangle: Uint32Array;
  particleWeights: Float32Array;
  /** Speed of each flow particle, m/s. */
  particleSpeed: Float32Array;
  parcelTriangle: Uint32Array;
  parcelWeights: Float32Array;
  /** Depth-averaged concentration where each parcel is, kg/m3. */
  parcelConcentration: Float64Array;
  particleValue?: Float32Array;
}

/** Where the released mass is, every reach together, kg. Mass handed from one
 * reach to the next is counted once; the rest add up to `released`. */
export interface MassBalance {
  released: number;
  /** In the water of the rivers, networks and meshes (not the canals). */
  inWater: number;
  /** Past the end of a river that hands on to nothing. */
  pastEnd: number;
  /** Broken down (decay). */
  decayed: number;
  /** Taken by the pumps (a network's named exports), not carried on into a canal. */
  pumped: number;
  /** Taken by a network's other diversions, such as farm intakes. */
  diverted: number;
  /** Out of a network at its sea boundary. */
  toSea: number;
  /** Out of a mesh to the open ocean. */
  toOcean: number;
  /** In the export canals. */
  inCanals: number;
  /** Carried on down the canals beyond the map. */
  downCanals: number;
  /** Bound to sediment and settled on a network's bed. */
  onBed: number;
  /** Lost at a join between reaches: handed on where no reach could take it. */
  lostAtJoin: number;
  /** Evaporated (an oil). */
  toAir: number;
  /** Of `inWater`, what floats (an oil's slick). */
  afloat: number;
  /** Stranded on the banks, by bank type (the library's `bank_types` order). */
  ashore: number[];
  /** Taken up where it was, by the kind of place (a marsh, a flooded island, a channel). */
  uptake: number;
  /** Settled in a flooded island or wetland and buried under its bed. */
  buried: number;
  /** Skimmed off the surface. */
  recovered: number;
  /** Inside a mesh's mouth (#114): its name and current in-water mass. */
  mouth: string | null;
  inside: number;
  /** Accumulated mass at each parcel's first recorded presence inside, including
   * releases there. Re-entry is not counted again; subsequent decay does not
   * subtract from this historical total. This is not current mass or gross inflow. */
  entered: number;
  /** Where the first oil reached each named beach (#114): when, and how much has stranded within reach of it. */
  arrivals: { beach: string; t: number; kg: number }[];
  /** The release's time in each area it came into (#197): residence and exposure time. */
  timescales: TimeScales[];
}

/** One area's transport time scales for a release (#197; fdmr_math::visits): of its parcels that came in,
 * how many left, came back, are inside now; residence time (from first coming in to first leaving) and
 * exposure time (all the time inside, returns included), s; the return coefficient. */
export interface TimeScales {
  /** The area: the estuary inside its mouth ({ mouth }), one of its bays ({ bay }), or a network reach ({ reach }). */
  area: { mouth?: string; bay?: string; reach?: string };
  parcels: number;
  left: number;
  returned: number;
  inside: number;
  /** Still in the region's water, so their exposure time can still grow. */
  open: number;
  residenceMean: number;
  exposureMean: number;
  /** Null where it falls among the parcels that have not left yet. */
  residenceMedian: number | null;
  exposureMedian: number | null;
  residenceP90: number | null;
  exposureP90: number | null;
  returnCoefficient: number | null;
}

/** The kind of place each network reach's channels and pools are, the burial of what settles in its pools,
 * and the region's own values for the substance library (places.json). */
export interface Places {
  reaches: Record<string, { channels: string | null; pools: Record<string, string>; burial?: { accretion_m_s: number; mixed_m: number } }>;
  substances?: {
    /** The organic share of the suspended mud (a pesticide's Kd = Koc foc). */
    foc?: number;
    /** Hours before the first skimmers are on scene. */
    skim_delay_h?: number;
    /** Sunlight on bacteria (#137): where the sun is reckoned from (degrees), the share of the
     * clear-sky light reaching the water (1 when not given), and the light's extinction,
     * ke = ke0 + ke_per_ssc SSC, 1/m with SSC in mg/L. */
    light?: { lat: number; lon: number; clear?: number; ke0: number; ke_per_ssc: number };
    /** By substance id: its risk's values here, over the library's. */
    risk?: Record<string, { water_share?: number; chain?: { value: number; what: string }[]; criterion_mg_kg?: number; criterion_ug_l?: number; what?: string }>;
  };
}

/** The released substance's highest estimate where a species of the sturgeon forecast is
 * forecast to be: in a fish's tissue (its factor times the water's dissolved
 * concentration), or in the water, each against its criterion. */
export interface Risk {
  species: string;
  kind: "tissue" | "water";
  value: number;
  criterion: number;
  unit: string;
  reach: string;
  element: number;
}

/** The substance released (#32), at the frame's time. */
export interface SubstanceFrame {
  id: string;
  /** In the water now, of each of its parts (the library's `parts`, in order), in each part's unit. */
  parts: number[];
  /** The water where it was first released, from which its rates were worked
   * out (NaN where the model does not know it; `assumed` names what was taken
   * instead: "temperature" for the library's fallback, "no_depth" for no oxygen sag). */
  water: { speed: number; depth: number; temperature: number; salinity: number };
  assumed: string[];
  /** The rates it was given, 1/day, by name (breakdown, reaeration, a companion's id). */
  rates: Record<string, number>;
  /** The share of the first release evaporated by now (an oil), and when it
   * has weathered enough to start forming an emulsion (null: it never does). */
  evaporated: number | null;
  emulsionFrom: number | null;
  /** Oxygen at saturation where it was released, mg/L (fresh water), for a substance that takes oxygen. */
  saturation: number | null;
  /** The risk where the sturgeon forecast's fish are, for a substance that has one, and what it is against. */
  risk: Risk[];
  riskWhat: string | null;
  /** When skimmers start work, if any were sent. */
  skimFrom: number | null;
  /** Its partition coefficient here, L/kg (none: carried dissolved). */
  kd: number | null;
  /** Some releases lack a model of settling and return from the bed. */
  withoutBed: boolean;
  /** For the latest release of a volume over a time (an outfall, #160), where its
   * own flow is more than a few percent of the channel's where it enters: both,
   * m³/s (src/compute/outfall.ts); null otherwise. */
  outfall: { flow: number; channel: number } | null;
}

/** A snapshot of the water at one moment. */
export interface Frame {
  type: "frame";
  /** The request this frame answers; none for a frame the engine sent of its
   * own accord (such as when a reach finishes loading). */
  seq?: number;
  t: number;
  /** Flow particles: chainage (m), lateral position (-1..1), speed (m/s). */
  particleX: Float64Array;
  particleLateral: Float32Array;
  particleSpeed: Float64Array;
  /** Parcels in the water: chainage (m) and concentration where each is (kg/m3). */
  parcelX: Float64Array;
  parcelConcentration: Float64Array;
  /** Every reach together. */
  massBalance: MassBalance;
  /** Certainty of the flow at this moment, 1 down toward 0 (specification 8.2). */
  certainty: number;
  /** The same in words, for the timeline. */
  words: Words;
  /** Other river reaches loaded so far. */
  lines: LineFrame[];
  /** Network reaches loaded so far. */
  networks: NetworkFrame[];
  /** Mesh reaches loaded so far. */
  meshes: MeshFrame[];
  /** What colours the water, and for it the river's particle values. */
  layer: Layer;
  particleValue?: Float32Array;
  /** The main river's flow particles against their flood stage, as in LineFrame. */
  particleFlood?: Uint8Array;
  /** Where the cycle has flood stages: each stretch element's category now
   * (flood.json `stretches` order), and the land cells (by their place in
   * flood.json `land.cells`) lower than the water beside one over flood stage now. */
  flood?: { categories: Int8Array; land: Uint32Array };
  /** For the latest river release, how far below it Fischer's dispersion
   * holds, m (published per element); null for none or a network or mesh release. */
  fickianM: number | null;
  /** The substance released, if one from the library was (#32). */
  substance?: SubstanceFrame;
}

export type Words = "model_history" | "forecast" | "rough_guide";

/** The substance library (ui/public/substances.json, written by tools/substances.py
 * from substances/*.toml, #32). Every number there carries its source. */
export interface SubstanceLibrary {
  version: number;
  /** The kinds of place a substance is taken up at, in the order the engine numbers them. */
  place_types: { id: string; name: string; note: string }[];
  /** The bank types, in the order the engine numbers them. */
  /** Bank types (substances/banks.toml): each one's ESI classes and its Manning's n (#139). */
  bank_types: { id: string; name: string; esi: string[]; manning: number; source: string[] }[];
  /** What is taken where the model does not know the water's temperature. */
  fallback: { temperature_c: number; note: string };
  substances: SubstanceDef[];
}

export interface SubstanceDef {
  id: string;
  name: string;
  kind: "oil" | "sewage" | "nutrient" | "metal" | "pesticide" | "pfas" | "debris";
  note: string;
  /** What the visitor gives: a volume, m³ (of the oil, or of the effluent). */
  amount: { unit: string; default: number };
  density_kg_m3?: number;
  floats: boolean;
  /** What floats moves with this share of the wind besides the current, each parcel its own in the range (#114). */
  windage?: [number, number];
  /** The windage is a leeway: the waves' drift is in it (#114). */
  leeway?: boolean;
  evaporation?: { law: "logarithmic" | "square-root"; a: number; b: number; most: number };
  /** The share evaporated at which it starts forming an emulsion, and the most water that emulsion holds. */
  emulsion?: { onset: number; y_max: number };
  /** The carrier: what the parcels carry. Its concentration in the release (mg/L) where the amount is a volume of effluent. */
  carrier: { id: string; mg_per_l?: number; oxygen: number; breakdown?: { k20_per_day: number; theta: number } };
  companions: { id: string; per_l: number; law: "first-order" | "bacteria"; k20_per_day?: number; theta?: number; oxygen: number }[];
  reaeration?: { theta: number };
  /** Its partition coefficient to suspended sediment, L/kg: the share bound where it is released settles and is scoured with the mud. */
  kd_l_kg?: number;
  /** Its organic-carbon partition coefficient, L/kg: its Kd is this times the region's organic share of the mud. */
  koc_l_kg?: number;
  /** Its uptake by kind of place: an areal rate at 20 °C, m/yr, and its temperature factor. */
  areal?: Record<string, { k20_m_yr: number; theta: number }>;
  /** Its risk to fish: in their tissue (a bioaccumulation factor on the dissolved water, times
   * the share of it in the form fish take up), or in the water, against a criterion. */
  risk?: {
    tissue?: {
      factor_l_kg: number;
      water_share?: number;
      /** Up the food web (#135): each link's factor, the region's; the estimate is their product. */
      chain?: { value: number; what: string }[];
      /** It needs the region's share or chain before a tissue estimate is made. */
      needs_share?: boolean;
      criterion_mg_kg: number;
      what: string;
    };
    water?: { criterion_ug_l: number; what: string };
  };
  /** Cleanup of an oil: the current a containment boom holds against, m/s, and the share of a skimmer's rated throughput that is oil. */
  cleanup?: { boom_m_s: number; efficiency: number; skim_delay_h: number };
  /** By bank type id: the share of meetings at which it strands, and its refloat half-life, hours (null: it stays). */
  shores: Record<string, { stick: number; refloat_hours: number | null }>;
  /** What can be shown and balanced: `engine` 0 the carrier, 1 and 2 the companions, 4 the oxygen deficit. */
  parts: { id: string; name: string; unit: string; engine: number; display: number }[];
  sources: string[];
}

export interface Ready {
  type: "ready";
  start: number;
  end: number;
  now: number;
  /** The region's own time zone (IANA), for its dates (index.json `timezone`). */
  timezone: string;
  length: number;
  /** Certainty at each published step from `start`, `step` s apart. */
  certainty: number[];
  step: number;
  /** Other river reaches (tributaries), loading in the background. */
  lines: string[];
  /** Network reaches (such as a tidal delta), by id: they arrive in later frames. */
  networks: string[];
  /** Mesh reaches (such as a bay), by id: they arrive in later frames. */
  meshes: string[];
  /** The depth layers a mesh publishes its temperature and salinity in, surface
   * first, by the names its region gives them; empty where none does. */
  depthLayers: string[];
  /** Whether a mesh reach publishes its currents in views over the depth (#111). */
  views: boolean;
  /** The substance library (substances.json, #32), or null where it did not load. */
  library: SubstanceLibrary | null;
  /** Whether any reach here has typed banks (where a floating substance can strand). */
  banksTyped: boolean;
}

export interface Failed {
  type: "error";
  request?: Request["type"];
  message: string;
}

/** The release run again from each quarter of a tide (#114): what became of it after `hours`. */
export interface Phases {
  type: "phases";
  hours: number;
  rows: { start: number; afloat: number; toAir: number; ashore: number; inside: number; entered: number; toOcean: number;
    first: { beach: string; t: number } | null }[];
}

/** Where water traced back from a place came into the region (#196): the sea, or a network's inflow at a
 * junction (`node`, its id) or pool, a river where one hands on there (`river`, its reach). */
export interface BackSource {
  reach: string;
  kind: "sea" | "inflow";
  node?: number;
  pool?: string;
  river?: string;
  /** Its share of the water traced, 0 to 1, and the median hours before the trace's time it came in. */
  share: number;
  hoursAgo: number;
}

/** The water traced back, `hours` before the trace's time (#196). */
export interface BackLag {
  hours: number;
  /** Where it was: each parcel still in the water, by reach, as frames place them. */
  meshes: { id: string; triangle: Uint32Array; weights: Float32Array }[];
  networks: { id: string; element: Uint32Array; fraction: Float32Array }[];
  /** Its shares (0 to 1): in each area's water then, and come into the region by each source by then; lost at a
   * join with nowhere to go. An area is a bay of the estuary, the rest of the water inside its mouth (`mouth`),
   * a mesh's water outside the mouth (`reach` and `outside`, the mouth's name), or a whole reach (`reach`). */
  areas: { area: { mouth?: string; bay?: string; reach?: string; outside?: string }; share: number }[];
  sources: BackSource[];
  lost: number;
  /** All the shares summed: 1 but for rounding (the mass check). */
  total: number;
}

/** Where the water at a place at a time came from (#196). */
export interface BackTrace {
  type: "backtrace";
  t: number;
  /** The reach traced from, and how many parcels. */
  reach: string;
  parcels: number;
  /** How far back the published flows let it go, h. */
  reachedHours: number;
  /** The lags traced so far, nearest first; `done` once every one is. */
  lags: BackLag[];
  done: boolean;
}

export type Reply = Ready | Frame | Failed | Phases | BackTrace;
