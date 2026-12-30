// What a picked part is, and its own values, read-only (#177): from its
// reach's published geometry (docs/format.md, "Reach geometry"), its block's
// descriptor (blocks.json) where a value holds for every part of the block,
// and the region's handoffs. A value nothing publishes is listed as such.

import { poolShape } from "../poolShape";
import type { Block, Blocks } from "./model";
import { crossing, humanize, isLine, isNetwork, type Iface, type PartRef, type Reach } from "./parts";

export type T = (key: string, fill?: Record<string, string | number>) => string;

export interface Row {
  label: string;
  value?: string;
  /** Other parts named here, each picked by a click. */
  links?: { text: string; part: PartRef }[];
  /** Not published: shown as such. */
  missing?: boolean;
  warn?: boolean;
}
export interface Description {
  title: string;
  sub: string;
  rows: Row[];
  /** The block it belongs to, if any. */
  block?: string;
}

const fmt = (x: number, d = 1) => x.toLocaleString("en-US", { maximumFractionDigits: d, minimumFractionDigits: 0 });

/** Values a network's block sets once for every channel (its descriptor, blocks.json, or the file it names), by reach. */
export type Every = Record<string, { manning?: number; dispersion_m?: number }>;

/** What every interface at a part is, for linking to it. */
const ifaceLinks = (list: Iface[]) => list.map((i) => ({ text: `${i.from} → ${i.to}`, part: { type: "interface", id: i.id } as PartRef }));

export function describe(p: PartRef, reaches: Reach[], ifaces: Iface[], blocks: Block[], b: Blocks | null, t: T,
                         kinds: Record<string, { channels?: string; pools?: Record<string, string> }> = {}, every: Every = {}): Description | null {
  const blockOf = (reach: string) => blocks.find((x) => x.reach === reach);
  const nameOf = (reach: string) => blockOf(reach)?.name ?? reach;
  if (p.type === "interface") return describeIface(p.id, ifaces, reaches, blocks, b, t);
  const r = reaches.find((x) => x.id === p.reach);
  if (!r) return null;
  const blk = blockOf(r.id);
  const sub = t("editor_part_of", { block: nameOf(r.id), reach: r.id });
  const missing = (label: string): Row => ({ label, value: t("editor_part_unpublished"), missing: true });
  if (isNetwork(r.g)) {
    const g = r.g;
    const chanLink = (i: number) => ({ text: String(g.elements[i].id), part: { type: "channel", reach: r.id, index: i } as PartRef });
    const nodeLink = (id: number) => ({ text: String(id), part: { type: "node", reach: r.id, id } as PartRef });
    const toBay = ifaces.find((i) => i.from === r.id && i.kind === "line");
    if (p.type === "channel") {
      const e = g.elements[p.index];
      if (!e) return null;
      const rows: Row[] = [{ label: t("editor_part_number"), value: String(e.id) }];
      if (e.name) rows.push({ label: t("editor_part_name"), value: humanize(e.name) });
      rows.push({ label: t("editor_part_length"), value: `${fmt(e.end_m / 1000, 2)} km` });
      rows.push(e.width_m !== undefined ? { label: t("editor_part_width"), value: `${fmt(e.width_m)} m` } : missing(t("editor_part_width")));
      const n = e.manning ?? every[r.id]?.manning;
      rows.push(n !== undefined ? { label: t("editor_part_manning"), value: e.manning !== undefined ? fmt(n, 4) : t("editor_part_every", { v: fmt(n, 4) }) } : missing(t("editor_part_manning")));
      const d = e.dispersion_m ?? every[r.id]?.dispersion_m;
      rows.push(d !== undefined ? { label: t("editor_part_dispersion"), value: e.dispersion_m !== undefined ? `${fmt(d, 0)} m` : t("editor_part_every", { v: `${fmt(d, 0)} m` }) } : missing(t("editor_part_dispersion")));
      rows.push(e.bottom_m ? { label: t("editor_part_section"), value: t("editor_part_bottom", { up: fmt(e.bottom_m[0], 2), down: fmt(e.bottom_m[1], 2) }) } : missing(t("editor_part_section")));
      rows.push({ label: t("editor_part_ends"), links: [nodeLink(e.up), nodeLink(e.down)], value: t("editor_part_ends_note") });
      const gates = g.gates?.filter((x) => x.channel === e.id) ?? [];
      if (gates.length) rows.push({ label: t("editor_part_gates"), value: gates.map((x) => t("editor_part_gate_at", { name: humanize(x.name), node: x.node })).join("; ") });
      const kind = kinds[r.id]?.channels;
      if (kind) rows.push({ label: t("editor_part_place"), value: kind });
      if (toBay?.h.owned?.includes(e.id)) rows.push({ label: t("editor_part_in_mesh"), value: t("editor_part_owned", { mesh: toBay.to }), links: ifaceLinks([toBay]) });
      const cut = toBay?.h.cuts?.find((c) => c.element === e.id);
      if (toBay && cut) rows.push({ label: t("editor_part_in_mesh"), value: t("editor_part_cut", { pct: Math.round(cut.at * 100), end: t(cut.inside === "down" ? "editor_part_down" : "editor_part_up"), mesh: toBay.to }), links: ifaceLinks([toBay]) });
      return { title: t("editor_part_channel", { id: e.id }) + (e.name ? `, ${humanize(e.name)}` : ""), sub, rows, block: blk?.id };
    }
    if (p.type === "node") {
      const nd = g.nodes.find((x) => x.id === p.id);
      if (!nd) return null;
      const rows: Row[] = [{ label: t("editor_part_number"), value: String(nd.id) }];
      if (nd.name) rows.push({ label: t("editor_part_name"), value: humanize(nd.name) });
      rows.push({ label: t("editor_part_kind"), value: t(nd.kind === "flow_boundary" ? "editor_node_flow" : nd.kind === "stage_boundary" ? "editor_node_stage" : "editor_node_junction") });
      const joined = g.elements.map((e, i) => [e, i] as const).filter(([e]) => e.up === nd.id || e.down === nd.id);
      rows.push({ label: t("editor_part_channels", { n: joined.length }), links: joined.map(([, i]) => chanLink(i)), value: joined.length ? undefined : t("editor_part_none") });
      const pools = (g.links ?? []).filter((l) => l.node === nd.id).map((l) => l.pool);
      if (pools.length) rows.push({ label: t("editor_part_pools"), links: pools.map((id) => ({ text: humanize(id), part: { type: "pool", reach: r.id, id } })) });
      const ex = (g.exports ?? []).filter((x) => x.node === nd.id);
      if (ex.length) rows.push({ label: t("editor_part_exports"), value: ex.map((x) => x.label ?? x.name).join("; ") });
      const gates = g.gates?.filter((x) => x.node === nd.id) ?? [];
      if (gates.length) rows.push({ label: t("editor_part_gates"), value: gates.map((x) => humanize(x.name) + (x.channel !== undefined ? ` (${t("editor_part_channel", { id: x.channel })})` : x.pool ? ` (${humanize(x.pool)})` : "")).join("; ") });
      else if (!g.gates) rows.push(missing(t("editor_part_gates")));
      else rows.push({ label: t("editor_part_gates"), value: t("editor_part_none") });
      const here = ifaces.filter((i) => (i.to === r.id && i.h.node === nd.id) || i.marks.some((m) => (m.sides.from && "node" in m.sides.from && m.sides.from.reach === r.id && m.sides.from.node === nd.id) || (m.sides.to && "node" in m.sides.to && m.sides.to.reach === r.id && m.sides.to.node === nd.id)));
      if (here.length) rows.push({ label: t("editor_part_ifaces"), links: ifaceLinks(here) });
      const port = blk?.ports.find((x) => x.id === String(nd.id));
      if (port) rows.push({ label: t("editor_part_port"), value: port.note ?? port.joins });
      else if (nd.kind === "flow_boundary") rows.push({ label: t("editor_part_port"), value: t("editor_node_no_port") });
      return { title: t("editor_part_node", { id: nd.id }) + (nd.name ? `, ${humanize(nd.name)}` : ""), sub, rows, block: blk?.id };
    }
    if (p.type === "pool") {
      const pool = g.pools?.find((x) => x.id === p.id);
      if (!pool) return null;
      const rows: Row[] = [{ label: t("editor_part_pool_id"), value: pool.id }];
      rows.push({ label: t("editor_part_area"), value: t("editor_part_area_v", { km2: fmt(pool.area_m2 / 1e6, 2), acres: fmt(pool.area_m2 / 4046.856, 0) }) });
      rows.push(pool.bottom_m !== undefined ? { label: t("editor_part_bottom_pool"), value: `${fmt(pool.bottom_m, 2)} m` } : missing(t("editor_part_bottom_pool")));
      const kind = kinds[r.id]?.pools?.[pool.id];
      if (kind) rows.push({ label: t("editor_part_place"), value: kind });
      rows.push({ label: t("editor_part_joins", { n: pool.nodes.length }), links: pool.nodes.map(nodeLink) });
      const ex = (g.exports ?? []).filter((x) => x.pool === pool.id);
      if (ex.length) rows.push({ label: t("editor_part_exports"), value: ex.map((x) => x.label ?? x.name).join("; ") });
      const gates = g.gates?.filter((x) => x.pool === pool.id) ?? [];
      if (gates.length) rows.push({ label: t("editor_part_gates"), value: gates.map((x) => t("editor_part_gate_at", { name: humanize(x.name), node: x.node })).join("; ") });
      if (!poolShape(pool)) rows.push({ label: t("editor_part_outline"), value: t("editor_part_no_outline") });
      return { title: humanize(pool.id), sub, rows, block: blk?.id };
    }
  }
  if (isLine(r.g) && p.type === "element") {
    const g = r.g, e = g.elements[p.index];
    if (!e) return null;
    const n = g.elements.length;
    const rows: Row[] = [
      { label: t("editor_part_index"), value: t("editor_part_index_v", { i: p.index + 1, n }) },
      { label: t("editor_part_along"), value: t("editor_part_along_v", { a: fmt(e.start_m / 1000, 1), b: fmt(e.end_m / 1000, 1), total: fmt(g.elements[n - 1].end_m / 1000, 1) }) },
      { label: t("editor_part_length"), value: `${fmt((e.end_m - e.start_m) / 1000, 2)} km` },
    ];
    rows.push(e.width_m !== undefined ? { label: t("editor_part_width"), value: `${fmt(e.width_m)} m` } : missing(t("editor_part_width")));
    if (e.fickian_m !== undefined) rows.push({ label: t("editor_part_fickian"), value: `${fmt(e.fickian_m / 1000, 1)} km` });
    const form = (g as { form?: { turn_deg?: number[]; abs_turn_deg?: number[]; sinuosity?: number[] } }).form;
    if (form?.sinuosity?.[p.index] !== undefined) rows.push({ label: t("editor_part_sinuosity"), value: fmt(form.sinuosity[p.index], 3) });
    if (form?.abs_turn_deg?.[p.index] !== undefined) rows.push({ label: t("editor_part_bending"), value: t("editor_part_bending_v", { abs: fmt(form.abs_turn_deg[p.index], 0), net: fmt(form.turn_deg?.[p.index] ?? 0, 0) }) });
    rows.push({ label: t("editor_part_river_values"), value: t("editor_part_river_values_v") });
    const joins = ifaces.filter((i) => i.to === r.id && i.h.at_m !== undefined && i.h.at_m >= e.start_m && (i.h.at_m < e.end_m || (p.index === n - 1 && i.h.at_m <= e.end_m)));
    if (joins.length) rows.push({ label: t("editor_part_joined_here"), links: ifaceLinks(joins) });
    if (p.index === n - 1) {
      const out = ifaces.filter((i) => i.from === r.id);
      if (out.length) rows.push({ label: t("editor_part_hands_on"), links: ifaceLinks(out) });
    }
    return { title: t("editor_part_element", { i: p.index + 1 }), sub, rows, block: blk?.id };
  }
  return null;
}

function describeIface(id: string, ifaces: Iface[], reaches: Reach[], blocks: Block[], b: Blocks | null, t: T): Description | null {
  const i = ifaces.find((x) => x.id === id);
  if (!i) return null;
  const nameOf = (reach: string) => blocks.find((x) => x.reach === reach)?.name ?? reach;
  const rows: Row[] = [{ label: t("editor_iface_kind"), value: t(`editor_iface_${i.kind}_long`) }];
  if (i.place) rows.push({ label: t("editor_iface_place"), value: i.place });
  const h = i.h;
  const to = reaches.find((r) => r.id === i.to);
  if (h.node !== undefined) rows.push({ label: t("editor_iface_at_node"), links: [{ text: String(h.node), part: { type: "node", reach: i.to, id: h.node } }] });
  if (h.at_m !== undefined && to && isLine(to.g)) {
    const k = to.g.elements.findIndex((e) => h.at_m! <= e.end_m);
    rows.push({ label: t("editor_iface_at_m"), value: t("editor_iface_at_m_v", { km: fmt(h.at_m / 1000, 1), reach: i.to }), links: [{ text: t("editor_part_element", { i: (k < 0 ? to.g.elements.length - 1 : k) + 1 }), part: { type: "element", reach: i.to, index: k < 0 ? to.g.elements.length - 1 : k } }] });
  }
  if (h.share !== undefined) rows.push({ label: t("editor_iface_share"), value: `${fmt(h.share * 100, 1)}%` });
  if (h.owned) rows.push({ label: t("editor_iface_owned"), value: t("editor_iface_owned_v", { n: h.owned.length, cuts: h.cuts?.length ?? 0, mesh: i.to }) });
  if (h.meshes) rows.push({ label: t("editor_iface_edges"), value: t("editor_iface_edges_v", { edges: h.edges ?? 0, shared: h.shared ?? 0 }) });
  if (h.outlets) {
    const from = reaches.find((r) => r.id === i.from);
    const ex = from && isNetwork(from.g) ? from.g.exports ?? [] : [];
    rows.push({ label: t("editor_iface_outlets"), value: h.outlets.map((o) => `${ex.find((x) => x.name === o.export)?.label ?? o.export} → ${t("editor_part_node", { id: o.node })}`).join("; ") });
  }
  if (i.overlap_km !== undefined) rows.push({ label: t("editor_iface_unjoined"), value: t("editor_iface_overlap", { km: fmt(i.overlap_km, 1), from: i.from }), warn: true });
  else if (i.gap_km !== undefined) rows.push({ label: t("editor_iface_unjoined"), value: t("editor_iface_gap", { km: fmt(i.gap_km, 1), from: i.from }), warn: true });
  // What crosses: the contract's quantities on both sides (blocks.json, check_contract.py).
  const q = (name: string) => {
    const d = b?.quantities?.[name];
    return d?.unit && d.unit !== "1" ? `${name} (${d.unit})` : name;
  };
  const c = crossing(i);
  if (i.ports.from || i.ports.to) {
    rows.push({ label: t("editor_iface_crosses"), value: c.crosses.length ? c.crosses.map(q).join(", ") : t("editor_part_none") });
    for (const s of c.supplied) rows.push({ label: t("editor_iface_supplied", { side: s.side === "from" ? i.from : i.to }), value: `${q(s.quantity)}: ${s.from.join(", ")}` });
    for (const s of c.oneSided) rows.push({ label: t("editor_iface_one_sided", { side: s.side === "from" ? i.from : i.to }), value: q(s.quantity), warn: true });
    if (i.ports.from) rows.push({ label: t("editor_iface_port", { block: i.from, port: i.ports.from.id }), value: [i.ports.from.role, i.ports.from.note].filter(Boolean).join(". ") });
    if (i.ports.to) rows.push({ label: t("editor_iface_port", { block: i.to, port: i.ports.to.id }), value: [i.ports.to.role, i.ports.to.note].filter(Boolean).join(". ") });
  } else rows.push({ label: t("editor_iface_crosses"), value: t("editor_iface_no_ports"), missing: true });
  return { title: `${nameOf(i.from).split(",")[0]} → ${nameOf(i.to).split(",")[0]}`, sub: ifaceLabel(i, t), rows };
}

/** An interface's label: its two reaches, its kind and where, e.g. "river → delta at node 330". */
export function ifaceLabel(i: Iface, t: T): string {
  const h = i.h;
  const where = i.kind === "node" ? t("editor_iface_node", { node: h.node ?? "" })
    : i.kind === "reach" ? t("editor_iface_reach", { km: fmt((h.at_m ?? 0) / 1000, 1) })
    : i.kind === "split" ? t("editor_iface_split", { pct: fmt((h.share ?? 0) * 100, 0) })
    : t(`editor_iface_${i.kind}`);
  return `${i.from} → ${i.to} ${where}`;
}

/** The region's words for where an interface is, short: no aside in brackets, nothing after a colon. */
export const placeShort = (s?: string) => (s ?? "").replace(/\s*\([^)]*\)/g, "").split(":")[0].trim();
