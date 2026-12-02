// Part of a block (#178): a part's own values, and carving a part out as a
// block of its own, as the model editor draws and keeps them. The runner
// makes them (fdmr_plugins.carve, fdmr_runner.whatif): a part's values in the
// region's parts.toml, a carved block's descriptor and its parent's ports at
// each cut. Here they are only drafted, shown and kept as what-if edits; the
// cuts drawn are worked out the runner's way, from the published geometry.

import type { LineGeometry, NetworkGeometry } from "../../compute-interface/format";
import type { PortRow } from "./model";
import { isLine, isNetwork, type Iface, type LonLat, type PartRef, type Reach } from "./parts";

/** A part, as a what-if names it: channels of a network by id, or a stretch of a river by chainage (m). */
export type Parts = { channels: string[] } | { stretch: { from_m: number; to_m: number } };
export type PartValue = "manning" | "dispersion_factor";
export type PartEdit = { block: string; change: "part"; parts: Parts; name: PartValue; to: number; published?: number };
export type CarveEdit = { block: string; change: "carve"; id: string; title: string; parts: Parts; values: Partial<Record<PartValue, number>> };

/** A part's values: the range a what-if may set, and the kinds of water that take each (fdmr_plugins.carve PART_VALUES). */
export const PART_VALUES: Record<PartValue, { min: number; max: number; network: boolean; river: boolean }> = {
  manning: { min: 0.005, max: 0.2, network: true, river: false },
  dispersion_factor: { min: 0.05, max: 20, network: true, river: true },
};
export const okValue = (name: PartValue, v: number | null | undefined): v is number =>
  typeof v === "number" && Number.isFinite(v) && v >= PART_VALUES[name].min && v <= PART_VALUES[name].max;
/** A new block's id, as the runner takes it. */
export const okId = (id: string) => /^[a-z][a-z0-9_-]{0,47}$/.test(id);

type Channel = NetworkGeometry["elements"][number];
/** A channel's id as the runner names it: the network's own (an open-data network's), else its number (DWR's). */
export const channelId = (e: Channel) => e.name ?? String(e.id);

/** The part a picked channel or river element is. */
export function partsOf(p: PartRef, reaches: Reach[]): Parts | null {
  if (p.type !== "channel" && p.type !== "element") return null;
  const g = reaches.find((r) => r.id === p.reach)?.g;
  if (!g) return null;
  if (p.type === "channel" && isNetwork(g)) return g.elements[p.index] ? { channels: [channelId(g.elements[p.index])] } : null;
  if (p.type === "element" && isLine(g)) {
    const e = g.elements[p.index];
    return e ? { stretch: { from_m: e.start_m, to_m: e.end_m } } : null;
  }
  return null;
}

export const partsKey = (p: Parts) => ("channels" in p ? p.channels.join(",") : `${p.stretch.from_m}-${p.stretch.to_m}`);
export const partsText = (p: Parts) =>
  "channels" in p ? (p.channels.length === 1 ? `channel ${p.channels[0]}` : `channels ${p.channels.join(", ")}`)
  : `${+(p.stretch.from_m / 1000).toFixed(2)}–${+(p.stretch.to_m / 1000).toFixed(2)} km`;

/** A draft carve grown part by part: channels added or taken away, or a river's stretch widened to take an element. */
export function grow(have: Parts | null, add: Parts): Parts {
  if (!have) return add;
  if ("channels" in have && "channels" in add) {
    const c = add.channels[0];
    return { channels: have.channels.includes(c) ? have.channels.filter((x) => x !== c) : [...have.channels, c] };
  }
  if ("stretch" in have && "stretch" in add)
    return { stretch: { from_m: Math.min(have.stretch.from_m, add.stretch.from_m), to_m: Math.max(have.stretch.to_m, add.stretch.to_m) } };
  return add;
}

/** Where a network's part meets the rest of it: each junction (its published id) shared by a channel in the part and one out of it. */
export function cutNodes(g: NetworkGeometry, channels: string[]): number[] {
  const inside = new Set(channels);
  const ins = new Set<number>(), outs = new Set<number>();
  for (const e of g.elements) for (const n of [e.up, e.down]) (inside.has(channelId(e)) ? ins : outs).add(n);
  return [...ins].filter((n) => outs.has(n));
}

/** Where a river's stretch is cut: its two ends, but not the reach's own top or end. */
export function cutPlaces(g: LineGeometry, from_m: number, to_m: number): number[] {
  const end = g.elements.length ? g.elements[g.elements.length - 1].end_m : Infinity;
  return [from_m, to_m].filter((x) => x > 0 && x < end - 1);
}

function along(g: LineGeometry, at_m: number): { at: LonLat; boundary: number } | null {
  const k = g.elements.findIndex((e) => at_m <= e.end_m);
  const i = k < 0 ? g.elements.length - 1 : k;
  const e = g.elements[i], line = g.lines[i];
  if (!e || !line?.length) return null;
  const near = at_m - e.start_m < e.end_m - at_m;
  return { at: near ? line[0] : line[line.length - 1], boundary: near ? i : i + 1 };
}

/** Each carve's cuts as interfaces, drawn and listed as the region's own are: "parent → carved block, cut at …". */
export function cutIfaces(carves: CarveEdit[], reaches: Reach[], parentReach: (block: string) => string | undefined): Iface[] {
  const out: Iface[] = [];
  for (const c of carves) {
    const reach = parentReach(c.block);
    const r = reaches.find((x) => x.id === reach);
    if (!r) continue;
    const port = (id: string, joins: string): PortRow => ({ id, kind: "cut", joins, role: "shares", quantities: [] });
    if (isNetwork(r.g) && "channels" in c.parts) {
      const g = r.g;
      for (const n of cutNodes(g, c.parts.channels)) {
        const nd = g.nodes.find((x) => x.id === n);
        if (!nd) continue;
        const name = nd.name ?? String(n);
        out.push({
          id: `cut:${c.id}@${name}`, from: c.block, to: c.id, kind: "node", place: `cut at ${name}`, h: { from: c.block, to: c.id, node: n },
          marks: [{ geometry: { type: "Point", coordinates: [nd.lon, nd.lat] }, at: [nd.lon, nd.lat], sides: { from: { reach: r.id, node: n }, to: { reach: r.id, node: n } } }],
          ports: { from: port(`${c.id}@${name}`, `${c.id}:cut:${name}`), to: port(name, `${c.block}:cut:${c.id}@${name}`) },
        });
      }
    } else if (isLine(r.g) && "stretch" in c.parts) {
      const g = r.g;
      for (const x of cutPlaces(g, c.parts.stretch.from_m, c.parts.stretch.to_m)) {
        const a = along(g, x);
        if (!a) continue;
        const km = `${+(x / 1000).toFixed(2)} km`;
        out.push({
          id: `cut:${c.id}@${x}`, from: c.block, to: c.id, kind: "reach", place: `cut at ${km}`, h: { from: c.block, to: c.id, at_m: x },
          marks: [{ geometry: { type: "Point", coordinates: a.at }, at: a.at, sides: { from: { reach: r.id, boundary: a.boundary }, to: { reach: r.id, boundary: a.boundary } } }],
          ports: { from: port(`${c.id}@${x}`, `${c.id}:cut:${x}`), to: port(String(x), `${c.block}:cut:${c.id}@${x}`) },
        });
      }
    }
  }
  return out;
}

/** Which carve takes each part key (parts.ts partKey: `channel:<reach>:<i>`, `element:<reach>:<i>`), for drawing it as its own block. */
export function carvedKeys(carves: CarveEdit[], reaches: Reach[], parentReach: (block: string) => string | undefined): Map<string, string> {
  const out = new Map<string, string>();
  for (const c of carves) {
    const r = reaches.find((x) => x.id === parentReach(c.block));
    if (!r) continue;
    if (isNetwork(r.g) && "channels" in c.parts) {
      const want = new Set(c.parts.channels);
      r.g.elements.forEach((e, i) => want.has(channelId(e)) && out.set(`channel:${r.id}:${i}`, c.id));
    } else if (isLine(r.g) && "stretch" in c.parts) {
      const { from_m, to_m } = c.parts.stretch;
      r.g.elements.forEach((e, i) => {
        const mid = (e.start_m + e.end_m) / 2;
        if (from_m <= mid && mid < to_m) out.set(`element:${r.id}:${i}`, c.id);
      });
    }
  }
  return out;
}
