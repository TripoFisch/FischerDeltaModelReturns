export interface RiverEntry {
  channel: number;
  at_m: number;
}

/** Preserve the outgoing branch at a through junction. At a terminal
 * boundary the sole channel can run towards the river, as in Venice.
 * Use solver metres here, independent of the mapped polyline length. */
export function riverEntry(elements: readonly { up: number; down: number; end_m: number }[], node: number): RiverEntry | undefined {
  const head = elements.findIndex(e => e.up === node);
  if (head >= 0) return { channel: head, at_m: 0 };
  const tail = elements.findIndex(e => e.down === node);
  if (tail < 0 || elements.some((e, i) => i !== tail && e.down === node)) return;
  const length = elements[tail].end_m;
  if (Number.isFinite(length) && length > 0) return { channel: tail, at_m: length };
}
