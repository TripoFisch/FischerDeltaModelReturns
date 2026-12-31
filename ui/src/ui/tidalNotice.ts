import text from "../../../text/en.json" with { type: "json" };
import type { ReachEntry } from "../compute-interface/format";

// Extract only the known boundary conventions from network_run's published
// assumptions. Never put free-form station notes or diagnostics on the map.
export function tidalInputs(reach: ReachEntry, fmt: (seconds: number) => string): string {
  const rows = (reach.assumptions ?? []).map(a => a.how).filter((s): s is string => typeof s === "string");
  const times = (pattern: RegExp) => rows.map(s => {
    const when = s.match(pattern)?.[1];
    const ms = Date.parse(when ?? "");
    return Number.isFinite(ms) && new Date(ms).toISOString().slice(0, 16) + "Z" === when ? ms / 1000 : NaN;
  }).filter(Number.isFinite);
  const fitted = times(/uses a tide fitted to earlier water levels after (\d{4}-\d\d-\d\dT\d\d:\d\dZ)\./);
  const heldLevel = times(/holds the last forecast level through (\d{4}-\d\d-\d\dT\d\d:\d\dZ)\./);
  const notes: string[] = [];
  if (heldLevel.length && Math.min(...heldLevel) === Math.min(...fitted)) {
    notes.push(text.tidal_held_fitted.replace("{time}", fmt(Math.min(...heldLevel))));
  } else {
    if (heldLevel.length) notes.push(text.tidal_held_level.replace("{time}", fmt(Math.min(...heldLevel))));
    if (fitted.length) notes.push(text.tidal_fitted.replace("{time}", fmt(Math.min(...fitted))));
    else if (rows.some(s => s.includes("tide prediction moved by"))) notes.push(text.tidal_predicted);
  }
  if (rows.some(s => s.includes("discharge: held at its last value"))) notes.push(text.tidal_flow_held);
  if (rows.some(s => s.includes("catchment held at baseflow"))) notes.push(text.tidal_baseflow);
  if (rows.some(s => s.includes("discharge comes from modelled rainfall and runoff"))) notes.push(text.tidal_rainfall);
  return notes.join(" ");
}
