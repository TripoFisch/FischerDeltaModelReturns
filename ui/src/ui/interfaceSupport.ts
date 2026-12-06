import type { Index } from "../compute-interface/format";

export interface InterfaceGap {
  from: string;
  to: string;
  channels: string[];
}

/** Published interface declarations, independent of parcel counts and fields.
 * Older empty joins do not by themselves establish a missing expected crossing. */
export function interfaceGaps(index: Pick<Index, "handoffs">): InterfaceGap[] {
  return (index.handoffs ?? [])
    .filter((h) => h.support === "unsupported" || h.support === "partial" || !!h.unsupported?.length)
    .map((h) => ({ from: h.from, to: h.to, channels: [...new Set((h.unsupported ?? []).map((c) => c.name || c.channel))] }));
}
