// The time strip's own drawing, shared by the map and the help page: the
// slider's track shaded by certainty, and the play speeds offered. Display
// only: the certainty comes from the compute engine.

/** Hours of the water's motion played per second, as the speed menu offers them. */
export const SPEEDS = [0.5, 1, 2, 6, 12];

/** The track's colour: the palette's Phosphor Gridline, solid to now and fading with certainty after it (specification 3.4). */
const TRACK_PAST = "var(--phosphor-gridline)";
const trackAhead = (certainty: number) => `rgba(86, 158, 86, ${(0.15 + 0.85 * certainty).toFixed(2)})`; // Phosphor Gridline, fading

/** The slider's track as a CSS background: full colour for model history, fading through the forecast.
 * This display convention does not imply historical model fields are known without error. */
export function certaintyTrack(start: number, end: number, now: number, step: number, certainty: number[]): string {
  const span = end - start;
  if (span <= 0) return "";
  const pct = (s: number) => ((s - start) / span) * 100;
  const stops = [`${TRACK_PAST} 0%`, `${TRACK_PAST} ${pct(now).toFixed(2)}%`];
  const every = Math.max(1, Math.floor(certainty.length / 40));
  for (let i = 0; i < certainty.length; i += every) {
    const s = start + i * step;
    if (s <= now) continue;
    stops.push(`${trackAhead(certainty[i])} ${pct(s).toFixed(2)}%`);
  }
  return `background: linear-gradient(to right, ${stops.join(", ")});`;
}
