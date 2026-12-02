// "Propose as a change" (#131): a what-if's edits as a patch to the region's
// own data files, ready for a pull request (`git apply` it in a checkout).
// The editor reads the files it changes from the app's copy of the region
// data (region-data/<region>/..., the build's copy of regions/<region>/), finds
// each edited value where its descriptor says it is set (`file`, `at`), and
// writes the new value there with a comment that names the what-if and the
// sources it departs from. An edit it cannot place exactly (a value set as a
// whole table, or a place it cannot find) is listed at the top for doing by
// hand: nothing is guessed.

import { partsText } from "./carve";
import { isScenario, type Blocks, type Edit } from "./model";

// --- Finding a value in TOML text ----------------------------------------------------------

interface Span {
  /** First and last line (0-based, inclusive) of `key = value`. */
  from: number;
  to: number;
  key: string;
  indent: string;
}

const keyOf = (line: string) => /^\s*("[^"]+"|[A-Za-z0-9_.-]+)\s*=/.exec(line)?.[1]?.replace(/^"|"$/g, "") ?? null;
const header = (line: string) => /^\s*(\[\[?)\s*([^\]]+?)\s*\]\]?\s*(#.*)?$/.exec(line);

/** Where a `key = value` that starts on line i ends: the value may run over lines in brackets. */
function valueEnd(lines: string[], i: number): number {
  let depth = 0, inStr: string | null = null;
  for (let j = i; j < lines.length; j++) {
    const s = j === i ? lines[j].slice(lines[j].indexOf("=") + 1) : lines[j];
    for (let k = 0; k < s.length; k++) {
      const c = s[k];
      if (inStr) {
        if (c === "\\" && inStr === '"') k++;
        else if (c === inStr) inStr = null;
      } else if (c === '"' || c === "'") inStr = c;
      else if (c === "#") break;
      else if (c === "[" || c === "{") depth++;
      else if (c === "]" || c === "}") depth--;
    }
    if (depth <= 0) return j;
  }
  return lines.length - 1;
}

/** The lines of each table: the top level, then every [table] and [[array of tables]] in order. */
function tables(lines: string[]): { name: string; array: boolean; from: number; to: number }[] {
  const out = [{ name: "", array: false, from: 0, to: lines.length - 1 }];
  lines.forEach((l, i) => {
    const h = header(l);
    if (h && !keyOf(l)) {
      out[out.length - 1].to = i - 1;
      out.push({ name: h[2].replace(/"/g, ""), array: h[1] === "[[", from: i + 1, to: lines.length - 1 });
    }
  });
  return out;
}

function keysIn(lines: string[], from: number, to: number): Span[] {
  const out: Span[] = [];
  for (let i = from; i <= to; i++) {
    const k = keyOf(lines[i]);
    if (k === null) continue;
    const end = valueEnd(lines, i);
    out.push({ from: i, to: end, key: k, indent: /^\s*/.exec(lines[i])![0] });
    i = end;
  }
  return out;
}

/** A key's value text as TOML gives it (for matching `id = "american"`). */
const valueText = (lines: string[], s: Span) => lines.slice(s.from, s.to + 1).join("\n").replace(/^[^=]*=\s*/, "").replace(/\s*#.*$/, "").trim();

/** Locate `at` (dotted keys; `name[k=v,...]` picks the tables of an array whose fields match) in TOML text. */
export function locate(text: string, at: string): Span | string {
  const lines = text.split("\n");
  const parts = at.split(".").map((p) => {
    const m = /^([A-Za-z0-9_-]+)(?:\[(.*)\])?$/.exec(p);
    return m ? { key: m[1], sel: m[2] ? Object.fromEntries(m[2].split(",").map((kv) => kv.split("=", 2))) : null } : null;
  });
  if (parts.some((p) => !p)) return `cannot read the place ${at}`;
  const ts = tables(lines);
  // The longest leading run of parts that names a table header, then the rest as keys within it.
  for (let n = parts.length - 1; n >= 0; n--) {
    const prefix = parts.slice(0, n).map((p) => p!.key).join(".");
    const cands = ts.filter((tb) => tb.name === prefix);
    if (!cands.length) continue;
    const sels = parts.slice(0, n).map((p) => p!.sel).filter(Boolean);
    let pick = cands;
    for (const sel of sels) {
      pick = pick.filter((tb) => Object.entries(sel!).every(([k, v]) => {
        const s = keysIn(lines, tb.from, tb.to).find((x) => x.key === k);
        return s && valueText(lines, s).replace(/^"|"$/g, "") === v;
      }));
    }
    if (pick.length !== 1) continue;
    const rest = parts.slice(n).map((p) => p!.key).join(".");
    const hit = keysIn(lines, pick[0].from, pick[0].to).find((s) => s.key === rest);
    if (hit) return hit;
    if (ts.some((tb) => tb.name === `${prefix ? prefix + "." : ""}${rest}`)) return `${at} is a whole table`;
  }
  return `could not find ${at}`;
}

// --- Writing TOML values -----------------------------------------------------------------------

const bare = (k: string) => (/^[A-Za-z0-9_-]+$/.test(k) ? k : JSON.stringify(k));
export function toml(v: unknown): string {
  if (v === null || v === undefined) return '""';
  if (typeof v === "string") return JSON.stringify(v);
  // Twelve significant digits: enough for any measured value, and no float noise (0.000847, not 0.0008470000000000001).
  if (typeof v === "number") return String(Number(v.toPrecision(12)));
  if (typeof v === "boolean") return String(v);
  if (Array.isArray(v)) return `[${v.map(toml).join(", ")}]`;
  return `{ ${Object.entries(v as Record<string, unknown>).map(([k, x]) => `${bare(k)} = ${toml(x)}`).join(", ")} }`;
}

// --- The patch ---------------------------------------------------------------------------------

interface Change { file: string; from: number; to: number; lines: string[] }

/** A unified diff of one file's changes, three lines of context, nearby changes in one hunk, as `git diff` writes it. */
function diff(path: string, before: string[], changes: Change[]): string {
  const C = 3;
  const cs = [...changes].sort((a, b) => a.from - b.from);
  const groups: Change[][] = [];
  for (const c of cs) {
    const g = groups[groups.length - 1];
    if (g && c.from - C <= g[g.length - 1].to + C + 1) g.push(c);
    else groups.push([c]);
  }
  const out = [`diff --git a/${path} b/${path}`, `--- a/${path}`, `+++ b/${path}`];
  let shift = 0;
  for (const g of groups) {
    const a0 = Math.max(0, g[0].from - C), a1 = Math.min(before.length - 1, g[g.length - 1].to + C);
    const body: string[] = [];
    let i = a0, removed = 0, added = 0;
    for (const c of g) {
      for (; i < c.from; i++) body.push(` ${before[i]}`);
      for (; i <= c.to; i++, removed++) body.push(`-${before[i]}`);
      for (const l of c.lines) { body.push(`+${l}`); added++; }
    }
    for (; i <= a1; i++) body.push(` ${before[i]}`);
    const oldLen = a1 - a0 + 1, newLen = oldLen - removed + added;
    out.push(`@@ -${a0 + 1},${oldLen} +${a0 + 1 + shift},${newLen} @@`, ...body);
    shift += newLen - oldLen;
  }
  return out.join("\n");
}

/** Region-data path in the app (region-data/<region>/...) of a repository path (regions/<region>/...). */
const served = (repoPath: string) => repoPath.replace(/^regions\//, "region-data/");

export async function proposal(
  title: string, region: string, blocks: Blocks, edits: Edit[], read: (path: string) => Promise<string | null>,
): Promise<{ text: string; applied: number; manual: string[] }> {
  const byId = new Map(blocks.regions[region]?.blocks.map((b) => [b.id, b]) ?? []);
  const files = new Map<string, { text: string; changes: Change[] }>();
  const manual: string[] = [];
  const day = new Date().toISOString().slice(0, 10);
  const note = (what: string) => `# What-if "${title}" (${day}): ${what}`;
  async function file(path: string) {
    if (!files.has(path)) {
      const text = await read(served(path));
      if (text === null) return null;
      files.set(path, { text, changes: [] });
    }
    return files.get(path)!;
  }
  for (const e of edits) {
    // An event (a dam's release, a levee breach) is run as a what-if, not written into the region's data.
    if (isScenario(e)) {
      const what = e.change === "dam-release" ? `${e.reach}: release set to ${e.flow_m3s} m3/s from ${e.from}` : `${e.island}: levee breached at ${e.at}`;
      manual.push(`${what} (an event, not a change to the region's data: it runs as a what-if)`);
      continue;
    }
    // Part of a block (#178): its values go in the region's parts.toml, a carve in a descriptor of its own with its
    // parent's ports at the cuts; the runner writes both (fdmr_plugins.carve), and checks the carve as the contract does.
    if (e.change === "part" || e.change === "carve") {
      const what = e.change === "part" ? `${e.block}: ${partsText(e.parts)}, ${e.name} ${e.to}`
        : `${e.block}: ${partsText(e.parts)} carved out as ${e.id}${Object.keys(e.values).length ? ` (${Object.entries(e.values).map(([k, v]) => `${k} ${v}`).join(", ")})` : ""}`;
      manual.push(`${what} (part of a block: run it as a what-if, or add it to regions/${region}/${e.change === "part" ? "parts.toml" : "blocks/"} as fdmr_plugins.carve writes it, with its source)`);
      continue;
    }
    const b = byId.get(e.block);
    if (e.change === "law") {
      const f = b ? await file(b.file) : null;
      const at = f ? locate(f.text, `block.laws.${e.process}`) : "no descriptor";
      if (!f || typeof at === "string") { manual.push(`${e.block}: law for ${e.process} to ${e.to} (${typeof at === "string" ? at : "no file"})`); continue; }
      f.changes.push({ file: b!.file, from: at.from, to: at.to, lines: [`${at.indent}${note(`${e.process} was ${e.published}; ${e.to} is from the maths register`)}`, `${at.indent}${bare(e.process)} = ${toml(e.to)}`] });
    } else if (e.change === "value") {
      const path = e.file ?? b?.file;
      const f = path ? await file(path) : null;
      const at = f && e.at ? locate(f.text, e.at) : "no place given";
      if (!f || typeof at === "string") { manual.push(`${e.block}: ${e.name} to ${JSON.stringify(e.to)} (${typeof at === "string" ? at : "no file"})`); continue; }
      const first = f.text.split("\n")[at.from];
      const key = first.replace(/=.*$/, "").trim();
      // The old line's own comment says where the old value came from: kept in the note, not on the new value.
      const said = at.from === at.to ? /\s#\s*(.*)$/.exec(first.replace(/"(?:[^"\\]|\\.)*"/g, '""'))?.[1] : undefined;
      f.changes.push({ file: path!, from: at.from, to: at.to, lines: [
        `${at.indent}${note(`was ${JSON.stringify(e.published)}${said ? ` (${said})` : ""}; departs from ${e.sources.join(", ") || "its source"}`)}`,
        // A whole number where the value was a fraction stays a float in TOML (1.0, not 1).
        `${at.indent}${key} = ${toml(e.to)}${typeof e.to === "number" && Number.isInteger(e.to) && typeof e.published === "number" && !Number.isInteger(e.published) ? ".0" : ""}`,
      ] });
    } else {
      // A port's supplied quantity: its entry in the port's `supplied = { ... }`.
      const f = b ? await file(b.file) : null;
      if (!f) { manual.push(`${e.block}: port ${e.port} ${e.quantity} from ${e.to} (no descriptor)`); continue; }
      const at = locate(f.text, `block.port[id=${e.port}].supplied`);
      if (typeof at === "string") { manual.push(`${e.block}: port ${e.port} ${e.quantity} from ${e.to} (${at})`); continue; }
      const lines = f.text.split("\n").slice(at.from, at.to + 1).join("\n");
      const re = new RegExp(`(\\b${e.quantity.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}\\s*=\\s*)"[^"]*"`);
      if (!re.test(lines)) { manual.push(`${e.block}: port ${e.port} ${e.quantity} from ${e.to} (not in its supplied table)`); continue; }
      f.changes.push({ file: b!.file, from: at.from, to: at.to, lines: [`${at.indent}${note(`port ${e.port}'s ${e.quantity} was ${e.published}`)}`, ...lines.replace(re, `$1${JSON.stringify(e.to)}`).split("\n")] });
    }
  }
  const head = [
    `What-if "${title}" for ${region}, proposed as a change to its region data (${day}).`,
    "Made by the model editor (#131). Apply in a checkout with `git apply`, check, and open a pull request.",
    "Every changed value departs from the source it had; say in the pull request where the new one comes from.",
    ...(manual.length ? ["", "Not in this patch, to do by hand:", ...manual.map((m) => `- ${m}`)] : []),
    "",
  ];
  let applied = 0;
  const diffs: string[] = [];
  for (const [path, f] of files) {
    if (!f.changes.length) continue;
    // Two edits to one place: the later one stands, as in the editor.
    const seen = new Map<number, Change>();
    for (const c of f.changes) seen.set(c.from, c);
    const cs = [...seen.values()];
    applied += cs.length;
    diffs.push(diff(path, f.text.split("\n"), cs));
  }
  return { text: [...head, ...diffs].join("\n") + "\n", applied, manual };
}
