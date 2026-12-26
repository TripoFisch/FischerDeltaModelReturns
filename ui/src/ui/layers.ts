// Colouring the water (specification 3.5 and 8.4): drawing only. The compute
// engine gives each flow particle the value of the chosen field where it is;
// this turns values into colours and describes the legend. Every scale is
// readable with the common colour-vision deficiencies: the Okabe-Ito colours
// in hue order for speed, temperature, salinity and sediment, changing hue at
// values that mean something (for sediment, at even steps of its log scale); and
// purple-orange (diverging) for water level. The basemap is dark, so no scale
// uses a colour dark enough to vanish against it.

import type { Layer } from "../compute-interface/messages";

export const NEUTRAL = "#cfe6ff"; // plain water
export const MISSING = "#8a96a6"; // a field this part of the system does not have

/** A release's concentration, log10 of mg/L: the low end is still a strong colour (spec 8.4). */
export const POLLUTANT_STOPS: [number, string][] = [[-6, "#5b2a86"], [-4, "#b5338a"], [-2, "#f26a4f"], [0, "#fde74c"]];

type Stops = [number, string][];

interface Scale {
  /** Value to the position on the scale (such as log10 for speed). */
  at: (v: number) => number;
  stops: Stops;
  /** Legend ticks: value and label. */
  ticks: [number, string][];
  unit: string;
}

const PUOR = ["#8073ac", "#b2abd2", "#f7f7f7", "#fdb863", "#e08214"];

// The Okabe-Ito colours (Okabe and Ito 2008, Color Universal Design), chosen
// to stay distinct from one another with the common colour-vision
// deficiencies. The scales below run through them in hue order, so each
// band of values gets its own hue and the middle of a scale stands out, not
// only its ends.
const OI = { blue: "#0072B2", sky: "#56B4E9", green: "#009E73", yellow: "#F0E442", orange: "#E69F00", vermillion: "#D55E00", purple: "#CC79A7" };

const spread = (lo: number, hi: number, colours: string[]): Stops =>
  colours.map((c, i) => [lo + ((hi - lo) * i) / (colours.length - 1), c]);

/** Stops at given values, placed on the scale by `at`. */
const at = (f: (v: number) => number, pairs: [number, string][]): Stops => pairs.map(([v, c]) => [f(v), c]);

const logSpeed = (v: number) => Math.log10(Math.max(Math.abs(v), 0.01));
const rootSalinity = (v: number) => Math.sqrt(Math.max(v, 0));
const logSediment = (v: number) => Math.log10(Math.max(v, 0.5));
const logDepth = (v: number) => Math.log10(Math.max(v, 0.5));
const logRi = (v: number) => Math.log10(Math.max(v, 0.005));

export const SCALES: Partial<Record<Layer, Scale>> = {
  speed: {
    at: logSpeed,
    stops: at(logSpeed, [[0.01, OI.blue], [0.05, OI.sky], [0.2, OI.green], [0.5, OI.yellow], [1, OI.orange], [2, OI.vermillion]]),
    ticks: [[0.01, "0.01"], [0.05, "0.05"], [0.2, "0.2"], [0.5, "0.5"], [1, "1"], [2, "2"]],
    unit: "m/s",
  },
  // Hue changes where water temperature matters to the river's salmon: 13.3 °C
  // (56 °F), the daily limit set for winter-run Chinook below the dams (State
  // Water Board Order 90-5; NMFS's biological opinions), 16 °C, and 20 °C, the
  // usual upper limit for migrating salmon (EPA Region 10, 2003, Temperature
  // Water Quality Standards guidance).
  temperature: {
    at: (v) => v,
    stops: [[6, OI.blue], [10, OI.sky], [13.3, OI.green], [16, OI.yellow], [20, OI.orange], [24, OI.vermillion]],
    ticks: [[6, "6"], [10, "10"], [13.3, "13.3"], [16, "16"], [20, "20"], [24, "24"]],
    unit: "°C",
  },
  // Fresh water to the sea on a square-root scale, so the low end, where the
  // Delta's water is, is not squeezed into one colour. Hue changes at the
  // Venice System's classes of brackish water (Symposium on the
  // Classification of Brackish Waters, Venice, 1958): fresh below 0.5 psu,
  // oligohaline to 5 (X2, 2 psu, inside it), mesohaline to 18, polyhaline to
  // 30, then sea water; so where fresh and salt water mix stands out.
  salinity: {
    at: rootSalinity,
    stops: at(rootSalinity, [[0, OI.blue], [0.5, OI.sky], [2, OI.green], [5, OI.yellow], [18, OI.orange], [30, OI.vermillion], [34, OI.purple]]),
    ticks: [[0.5, "0.5"], [2, "2"], [5, "5"], [18, "18"], [30, "30"]],
    unit: "psu",
  },
  // How strongly salt layers the water (#181): Fischer's estuarine Richardson
  // number on a log scale, its hue changing at the published thresholds
  // (Fischer et al. 1979, ch. 7): well mixed below 0.08 (blue to green),
  // partly mixed to 0.8 (yellow to orange), strongly stratified above
  // (vermillion to purple), where a depth-averaged model smears a salt wedge.
  // Fresh water has no salt to layer it: nought, shown well mixed.
  mixing: {
    at: logRi,
    stops: at(logRi, [[0.005, OI.blue], [0.025, OI.sky], [0.08, OI.green], [0.25, OI.yellow], [0.8, OI.orange], [2.5, OI.vermillion], [10, OI.purple]]),
    ticks: [[0.01, "0.01"], [0.08, "0.08"], [0.8, "0.8"], [10, "10"]],
    unit: "Ri_E",
  },
  // Suspended sediment, the Delta model's mud (issues #16, #17): from about 1
  // mg/L in clear water to hundreds in a storm, so on a log scale. The hue
  // changes at even steps of that scale (1, 3, 10, 30, 100, 300 mg/L); unlike
  // temperature and salinity, no thresholds are implied.
  sediment: {
    at: logSediment,
    stops: at(logSediment, [[1, OI.blue], [3, OI.sky], [10, OI.green], [30, OI.yellow], [100, OI.orange], [300, OI.vermillion]]),
    ticks: [[1, "1"], [3, "3"], [10, "10"], [30, "30"], [100, "100"], [300, "300"]],
    unit: "mg/L",
  },
  level: { at: (v) => v, stops: spread(-1, 1, PUOR), ticks: [[-1, "−1"], [0, "mean"], [1, "+1"]], unit: "m from its mean level" },
  // The water's depth over the bed (issue #48): from a metre over a shoal to
  // tens of metres in the Bay's channels, so on a log scale, shallow warm and
  // deep cool, changing hue at even steps of the scale; no thresholds implied.
  depth: {
    at: logDepth,
    stops: at(logDepth, [[0.5, OI.vermillion], [1, OI.orange], [2, OI.yellow], [5, OI.green], [10, OI.sky], [20, OI.blue], [50, OI.purple]]),
    ticks: [[0.5, "0.5"], [1, "1"], [2, "2"], [5, "5"], [10, "10"], [20, "20"], [50, "50"]],
    unit: "m deep",
  },
};

/** The water's colour where it is over its flood stage (issue #48): red, faded with certainty like the rest. */
export const FLOOD_WATER = "#ff2a1a";
/** The shore's colour by the water's category against its flood stage: below, action
 * (close to flood), minor flood (over), moderate and major (over by more). Okabe-Ito
 * colours rising in warning (yellow, orange, vermillion, purple), with a pale blue
 * for below so a quiet river does not shout. */
export const FLOOD_SHORE = ["#9ad1f5", OI.yellow, OI.orange, OI.vermillion, OI.purple];
/** Over flood stage: minor flood and above. */
export const FLOOD_OVER = 2;

const parseRgb = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
// Only the fixed palette is cached: interpolated particle colours must not
// accumulate in an unbounded cache as the field changes over time.
const paletteRgb = new Map(
  [...Object.values(SCALES).flatMap((s) => s.stops.map(([, h]) => h)), "#9aa7b4"].map((h) => [h, parseRgb(h)]),
);
const rgb = (h: string) => paletteRgb.get(h) ?? parseRgb(h);
const byteHex = Array.from({ length: 256 }, (_, i) => i.toString(16).padStart(2, "0"));
const channelHex = (v: number) => {
  const n = Math.round(Math.max(0, Math.min(255, v)));
  return byteHex[n] ?? n.toString(16).padStart(2, "0");
};
const grey = rgb("#9aa7b4");

function tint(r: number, g: number, b: number, certainty?: number): string {
  if (certainty === undefined) return "#" + channelHex(r) + channelHex(g) + channelHex(b);
  const c = Math.max(0, Math.min(1, certainty));
  // Preserve the two rounding steps of fade(colour(...), certainty). Rounding
  // only at the end changes the visible colour near a channel boundary.
  return "#" + channelHex(Math.round(r) * c + grey[0] * (1 - c))
    + channelHex(Math.round(g) * c + grey[1] * (1 - c))
    + channelHex(Math.round(b) * c + grey[2] * (1 - c));
}

/** Fade a fixed colour toward neutral as certainty falls (spec 8.4). */
export function fade(colour: string, certainty: number): string {
  const a = rgb(colour);
  return tint(a[0], a[1], a[2], certainty);
}

/** Interpolate and fade in RGB so the frame loop never has to parse its own hex output. */
export function colour(layer: Layer, v: number, certainty?: number): string {
  const fixed = (h: string) => certainty === undefined ? h : fade(h, certainty);
  if (layer === "plain" || layer === "contaminant") return fixed(NEUTRAL);
  const s = SCALES[layer];
  if (!s || !Number.isFinite(v)) return fixed(MISSING);
  const x = s.at(v), stops = s.stops;
  if (x <= stops[0][0]) return fixed(stops[0][1]);
  for (let i = 1; i < stops.length; i++) {
    if (x <= stops[i][0]) {
      const [x0, c0] = stops[i - 1], [x1, c1] = stops[i];
      const f = (x - x0) / (x1 - x0);
      const a = rgb(c0), b = rgb(c1);
      return tint(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f, certainty);
    }
  }
  return fixed(stops[stops.length - 1][1]);
}

/** The legend's gradient as a CSS background, and where each tick sits on it (0 to 1). */
export function legend(layer: Layer): { gradient: string; ticks: [number, string][]; unit: string } | null {
  const s = SCALES[layer];
  if (!s) return null;
  const lo = s.stops[0][0], hi = s.stops[s.stops.length - 1][0];
  const gradient = `linear-gradient(to right, ${s.stops.map(([x, c]) => `${c} ${(((x - lo) / (hi - lo)) * 100).toFixed(1)}%`).join(", ")})`;
  return { gradient, ticks: s.ticks.map(([v, label]) => [(s.at(v) - lo) / (hi - lo), label]), unit: s.unit };
}
