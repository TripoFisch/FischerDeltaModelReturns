// An outfall's own flow against the channel's where it enters (#160,
// specification 3.3). The model does not add a release's own flow to the
// channel's: the parcels move with the channel's water as it was. Where an
// effluent's flow is more than a few percent of the channel's, the app says so.

/** The share of the channel's flow above which the app says so: specification
 * 3.3's "more than a few percent", taken as 5 % (FDMR's choice). */
export const OUTFALL_SHARE_SAID = 0.05;

/** The channel's flow is averaged over the outfall's run, but no longer than
 * this, s: a tidal day (the M2 tide twice, 2 × 12.42 h, NOAA's tidal
 * constituents; rounded up to 25 h), so a tidal channel's ebb and flood both count. */
export const CHANNEL_WINDOW_S = 25 * 3600;

/** Every this many seconds over the window, the channel's water is read. */
export const CHANNEL_STEP_S = 900;

export interface Outfall {
  /** The outfall's own flow, m³/s: its volume over its run. */
  flow: number;
  /** The channel's flow where it enters, m³/s: the mean of speed × depth × width over the window, either way. */
  channel: number;
}

/** The times the channel's water is read for an outfall starting at `start`,
 * over the `span` s from it that its run covers and the water is known: a tidal day at most. */
export function channelTimes(start: number, span: number): number[] {
  const n = Math.max(0, Math.floor(Math.min(span, CHANNEL_WINDOW_S) / CHANNEL_STEP_S));
  return Array.from({ length: n + 1 }, (_, i) => start + i * CHANNEL_STEP_S);
}

/** An effluent's flow and the channel's, from its volume (m³) over its run (s),
 * the water's speed (m/s, either way) and depth (m) at each time read, and the
 * channel's width (m). Null where it runs for no time, or the channel's flow
 * cannot be worked out (no width, or no reading of speed and depth). */
export function outfallFlows(volume: number, duration: number, water: { speed: number; depth: number }[], width: number | null | undefined): Outfall | null {
  if (!(duration > 0) || !(volume > 0) || !(width !== null && width !== undefined && width > 0)) return null;
  const q = water.filter((w) => Number.isFinite(w.speed) && Number.isFinite(w.depth)).map((w) => Math.abs(w.speed) * w.depth * width);
  if (!q.length) return null;
  return { flow: volume / duration, channel: q.reduce((a, b) => a + b, 0) / q.length };
}

/** Whether to say the outfall's flow is more than a few percent of the channel's. */
export function outfallSaid(o: Outfall | null | undefined): boolean {
  return !!o && o.flow > OUTFALL_SHARE_SAID * o.channel;
}
