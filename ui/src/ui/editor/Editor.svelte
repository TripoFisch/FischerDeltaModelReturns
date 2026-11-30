<script lang="ts">
  // The model editor (#131): the model alone, as its lines, nodes and meshes,
  // with no basemap and no water moving. Every part that computes is a block
  // (docs/contract.md); pick one to change the law it uses for a process,
  // from those the maths register allows, or any value its descriptor
  // carries, each shown with its source. Edits are kept as a what-if
  // specification (docs/format.md, "Model edits"): anyone can download it, or
  // turn it into a patch to the region's data for a pull request; only the
  // owner, with a key kept in this browser, can send it to the runner, which
  // runs it beside the live forecast (#130, fdmr_runner.whatif). Events (a
  // dam's release set, an island's levee breached) are added here too: they
  // change no block, and run only as a what-if.
  import { onMount } from "svelte";
  import { Map as MapLibre, setWorkerUrl, type ExpressionSpecification, type GeoJSONSource } from "maplibre-gl";
  import mapWorkerUrl from "maplibre-gl/dist/maplibre-gl-worker.mjs?url";
  import "maplibre-gl/dist/maplibre-gl.css";
  import type { LineGeometry, MeshGeometry, NetworkGeometry } from "../../compute-interface/format";
  import { data, json, own, page, region, regionLink, settleRegion, sourceLink, t, type ModelVersion } from "../site";
  import { choices, editKey, features, islands as readIslands, isScenario, releaseReaches, whatIf, type Block, type Blocks, type Edit, type Feature, type Island, type ValueRow } from "./model";
  import { proposal } from "./patch";
  import { graph as toGraph, relax, type Graph } from "./schematic";
  import Schematic from "./Schematic.svelte";
  import Version from "../Version.svelte";

  setWorkerUrl(mapWorkerUrl);

  let mapEl: HTMLDivElement;
  let map: MapLibre | null = null;
  let blocks = $state<Blocks | null>(null);
  let index = $state<{ cycle?: string; model_version?: ModelVersion; release?: string } | null>(null);
  let problem = $state<string | null>(null);
  let drawing = $state(true);
  let selected = $state<string | null>(null);
  let hover = $state<string | null>(null);
  let title = $state("");
  let saved = $state<string | null>(null);
  // Edits are kept in this browser, per region, once the region is settled.
  const store = () => `fdmr-model-edits-${region}`;
  let edits = $state<Record<string, Edit>>({});
  let editsLoaded = $state(false);
  // Geographic, or the schematic graph for dense parts.
  let layout = $state<"map" | "graph">("map");
  let schematic = $state<Graph | null>(null);
  let reachGeoms: { block: string; kind: string; g: LineGeometry | NetworkGeometry | MeshGeometry }[] = [];
  // The owner's key for sending a what-if to the runner: kept in this browser only, never sent anywhere else.
  const KEY = "fdmr-owner-key";
  let ownerKey = $state(localStorage.getItem(KEY) ?? "");
  let keyOpen = $state(false);
  let keyDraft = $state("");
  let sending = $state<string | null>(null);
  let problems = $state<string[]>([]);
  // Events a what-if can add (#130): the reaches whose dam release can be set, and the islands whose levee can be breached.
  let releasable = $state<{ reach: string; gauge: string }[]>([]);
  let breachable = $state<Island[]>([]);
  // Number fields bind as numbers (null when blank), times as "YYYY-MM-DDTHH:MM" read as UTC.
  let release = $state<{ reach: string; flow: number | null; from: string; to: string }>({ reach: "", flow: null, from: "", to: "" });
  let breach = $state<{ island: string; at: string; width: number | null; invert: number | null }>({ island: "", at: "", width: null, invert: null });
  // The what-ifs the runner has published for this region (data/<region>/whatif/index.json), newest first.
  let runs = $state<{ id: string; title: string; finished?: string; edits?: number }[]>([]);
  // The what-if sent last from this browser, followed until it is done (its status is public, by its id).
  interface Job {
    id: string;
    statusUrl: string;
    title: string;
    status: string;
    started?: string;
    finished?: string;
    seconds?: number;
    published?: string;
    error?: string;
    outcomes?: { edit: string; made: boolean; how?: string; why?: string }[];
    checked?: string;
  }
  let job = $state<Job | null>(null);
  const JOB = () => `fdmr-whatif-job-${region}`;
  // The left column stops above the bar at the foot, however tall the bar grows.
  let footHeight = $state(108);
  const POLL_MS = 45_000; // the runner asks for a check every 30 to 60 s: a run that reaches the Delta takes up to an hour

  const regionBlocks = $derived(blocks?.regions[region]?.blocks ?? []);
  const block = $derived(regionBlocks.find((b) => b.id === selected) ?? null);
  // A block edited, or the reach whose dam release an event sets.
  const reachBlock = $derived(new Map(regionBlocks.filter((b) => b.reach).map((b) => [b.reach!, b.id])));
  const edited = $derived(new Set(Object.values(edits).flatMap((e) => (!isScenario(e) ? [e.block] : e.change === "dam-release" ? [reachBlock.get(e.reach) ?? ""] : []))));
  const count = $derived(Object.keys(edits).length);

  // The palette's instrument colours: the model in Dolphin grey on Obsidian,
  // the block picked in Reticle Glow, a block edited in Cadmium.
  const C = { ground: "#10171a", line: "#8e99a0", node: "#525d64", mesh: "#84bec4", pick: "#97c798", edit: "#fa742a" };
  const extent = new Map<string, [number, number, number, number]>();
  // Room for the left column, the drawer and the bar at the foot.
  const PAD = { top: 40, bottom: 150, left: 400, right: 60 };
  function pickBlock(id: string) {
    selected = id;
    const b = extent.get(id);
    if (map && b) map.fitBounds(b, { padding: { ...PAD, right: Math.min(470, innerWidth / 3) }, maxZoom: 12, duration: 600 });
  }
  const BASE = own("");

  function colourBy(normal: string): ExpressionSpecification {
    return ["case", ["==", ["get", "block"], selected ?? ""], C.pick, ["in", ["get", "block"], ["literal", [...edited]]], C.edit, normal] as unknown as ExpressionSpecification;
  }
  function restyle() {
    if (!map?.getLayer("lines")) return;
    map.setPaintProperty("lines", "line-color", colourBy(C.line));
    map.setPaintProperty("mesh-wire", "line-color", colourBy(C.mesh));
    map.setPaintProperty("pools", "line-color", colourBy(C.mesh));
    map.setPaintProperty("nodes", "circle-color", colourBy(C.node));
    map.setPaintProperty("mesh-wire", "line-opacity", ["case", ["==", ["get", "block"], selected ?? ""], 0.75, 0.32] as unknown as ExpressionSpecification);
  }
  $effect(() => {
    void selected;
    void edited;
    restyle();
  });
  $effect(() => {
    if (editsLoaded) localStorage.setItem(store(), JSON.stringify(edits));
  });

  onMount(async () => {
    // The region first (from the address or the path), then only its own files.
    const b = await json<Blocks>(own("blocks.json"));
    settleRegion(Object.keys(b?.regions ?? {}));
    edits = JSON.parse(localStorage.getItem(store()) ?? "{}");
    editsLoaded = true;
    const ix = await json<{ cycle: string; model_version: ModelVersion; release?: string; reaches: { id: string; kind?: string; dims?: number }[]; handoffs?: { from: string; to: string; at_m?: number }[] }>(data("current/index.json"));
    blocks = b;
    index = ix;
    resumeJob();
    void loadEvents(ix);
    if (!b || !b.regions[region]) {
      problem = t("editor_no_blocks");
      return;
    }
    if (!ix) {
      problem = t("editor_no_cycle");
      return;
    }
    const byReach = new Map(b.regions[region].blocks.filter((x) => x.reach).map((x) => [x.reach!, x.id]));
    const geoms = await Promise.all(ix.reaches.map(async (r) => [r, await json<LineGeometry | NetworkGeometry | MeshGeometry>(data(`current/geometry/${r.id}.json`))] as const));
    const feats: Feature[] = [];
    for (const [r, g] of geoms) if (g && byReach.has(r.id)) feats.push(...features(byReach.get(r.id)!, r.kind ?? "", g));
    reachGeoms = geoms.filter(([r, g]) => g && byReach.has(r.id)).map(([r, g]) => ({ block: byReach.get(r.id)!, kind: r.kind ?? "", g: g! }));
    // Each block's extent, to fit the view to it when it is picked, and the whole model's.
    for (const [r, g] of geoms) {
      const id = byReach.get(r.id);
      if (!g || !id) continue;
      const pts: number[][] = "lon" in g ? g.lon.map((x, i) => [x, g.lat[i]]) : "nodes" in g ? g.nodes.map((n) => [n.lon, n.lat]) : g.lines.flat();
      const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
      if (xs.length) extent.set(id, [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)]);
    }
    const all = [...extent.values()];
    const whole: [number, number, number, number] | undefined = all.length
      ? [Math.min(...all.map((b) => b[0])), Math.min(...all.map((b) => b[1])), Math.max(...all.map((b) => b[2])), Math.max(...all.map((b) => b[3]))]
      : undefined;
    map = new MapLibre({
      container: mapEl,
      style: { version: 8, glyphs: `${BASE}basemap/assets/fonts/{fontstack}/{range}.pbf`, sources: {}, layers: [{ id: "ground", type: "background", paint: { "background-color": C.ground } }] },
      bounds: whole,
      fitBoundsOptions: { padding: PAD },
      attributionControl: false,
    });
    map.on("load", () => {
      const m = map!;
      m.addSource("model", { type: "geojson", data: { type: "FeatureCollection", features: feats } });
      const part = (...p: string[]) => ["in", ["get", "part"], ["literal", p]] as unknown as ExpressionSpecification;
      m.addLayer({ id: "mesh-fill", type: "fill", source: "model", filter: part("mesh", "pool"), paint: { "fill-color": C.mesh, "fill-opacity": 0.04 } });
      m.addLayer({ id: "mesh-wire", type: "line", source: "model", filter: part("mesh"), paint: { "line-color": C.mesh, "line-width": 0.4, "line-opacity": 0.32 } });
      m.addLayer({ id: "pools", type: "line", source: "model", filter: part("pool"), paint: { "line-color": C.mesh, "line-width": 1 } });
      m.addLayer({
        id: "lines", type: "line", source: "model", filter: part("river", "channel", "canal"), layout: { "line-join": "round", "line-cap": "round" },
        paint: {
          "line-color": C.line,
          "line-width": ["interpolate", ["linear"], ["zoom"], 7, ["match", ["get", "part"], "river", 1.6, 0.9], 12, ["match", ["get", "part"], "river", 3, 2]] as unknown as ExpressionSpecification,
          "line-dasharray": ["match", ["get", "part"], "canal", ["literal", [2, 1]], ["literal", [1, 0]]] as unknown as ExpressionSpecification,
        },
      });
      m.addLayer({ id: "nodes", type: "circle", source: "model", filter: part("node"), paint: { "circle-color": C.node, "circle-radius": ["interpolate", ["linear"], ["zoom"], 7, 1, 12, 3] as unknown as ExpressionSpecification } });
      // A wide, invisible line over the thin ones, so a channel is easy to pick.
      m.addLayer({ id: "hit", type: "line", source: "model", filter: part("river", "channel", "canal"), paint: { "line-color": "#000", "line-opacity": 0, "line-width": 12 } });
      restyle();
      drawing = false;
      const at = (p: { x: number; y: number }) => {
        const f = m.queryRenderedFeatures([[p.x - 4, p.y - 4], [p.x + 4, p.y + 4]], { layers: ["hit", "nodes", "pools", "mesh-fill"] })[0];
        return (f?.properties as { block?: string } | undefined)?.block ?? null;
      };
      m.on("click", (e) => (selected = at(e.point)));
      m.on("mousemove", (e) => {
        hover = at(e.point);
        m.getCanvas().style.cursor = hover ? "pointer" : "";
      });
      void (m.getSource("model") as GeoJSONSource);
    });
  });

  // --- Edits ----------------------------------------------------------------------------------

  function setLaw(b: Block, process: string, published: string, to: string) {
    const e: Edit = { block: b.id, change: "law", process, published, to };
    const k = editKey(e);
    const next = { ...edits };
    if (to === published) delete next[k];
    else next[k] = e;
    edits = next;
  }
  function lawNow(b: Block, process: string, published: string): string {
    const e = edits[`${b.id}/law/${process}`];
    return e && e.change === "law" ? e.to : published;
  }

  /** How a value is edited: a number, a word, a switch, or JSON for anything with parts. */
  function shape(v: ValueRow): "number" | "text" | "bool" | "json" {
    if (typeof v.value === "number") return "number";
    if (typeof v.value === "string") return "text";
    if (typeof v.value === "boolean") return "bool";
    return "json";
  }
  const shown = (x: unknown) => (typeof x === "string" ? x : JSON.stringify(x, null, 1));
  function valueNow(b: Block, v: ValueRow): unknown {
    const e = edits[`${b.id}/value/${v.name}`];
    return e && e.change === "value" ? e.to : v.value;
  }
  let jsonProblem = $state<Record<string, string>>({});
  function setValue(b: Block, v: ValueRow, raw: string) {
    const k = `${b.id}/value/${v.name}`;
    let to: unknown = raw;
    const s = shape(v);
    if (s === "number") {
      to = raw.trim() === "" ? null : Number(raw);
      if (Number.isNaN(to)) return;
    } else if (s === "bool") {
      to = raw === "true";
    } else if (s === "json") {
      try {
        to = raw.trim() === "" ? v.value : JSON.parse(raw);
        jsonProblem = { ...jsonProblem, [k]: "" };
      } catch {
        jsonProblem = { ...jsonProblem, [k]: t("editor_bad_json") };
        return;
      }
    }
    const next = { ...edits };
    if (JSON.stringify(to) === JSON.stringify(v.value)) delete next[k];
    else next[k] = { block: b.id, change: "value", name: v.name, file: v.file, at: v.at, sources: v.sources, published: v.value ?? v.summary ?? null, to };
    edits = next;
  }
  function setSupplied(b: Block, port: string, quantity: string, published: string, to: string) {
    const e: Edit = { block: b.id, change: "port", port, quantity, published, to };
    const k = editKey(e);
    const next = { ...edits };
    if (to.trim() === published) delete next[k];
    else next[k] = { ...e, to: to.trim() };
    edits = next;
  }
  const suppliedNow = (b: Block, port: string, q: string, published: string) => {
    const e = edits[`${b.id}/port/${port}/${q}`];
    return e && e.change === "port" ? e.to : published;
  };
  function undo(k: string) {
    const next = { ...edits };
    delete next[k];
    edits = next;
  }
  function save() {
    if (!blocks) return;
    const spec = whatIf(region, title.trim() || t("editor_untitled"), blocks, { cycle: index?.cycle, model_version: index?.model_version, release: index?.release }, Object.values(edits));
    const name = `whatif-${region}-${stamp()}.json`;
    download(name, JSON.stringify(spec, null, 1) + "\n", "application/json");
    saved = t("editor_saved", { name });
  }
  function showGraph() {
    if (!schematic && reachGeoms.length) {
      const g = toGraph(reachGeoms);
      relax(g);
      schematic = g;
    }
    layout = "graph";
  }
  function download(name: string, text: string, type: string) {
    const url = URL.createObjectURL(new Blob([text], { type }));
    const a = document.createElement("a");
    a.href = url;
    a.download = name;
    a.click();
    URL.revokeObjectURL(url);
  }
  const stamp = () => new Date().toISOString().slice(0, 16).replace(/[:]/g, "");
  async function propose() {
    if (!blocks) return;
    const read = async (p: string) => {
      try {
        const r = await fetch(own(p), { cache: "no-store" });
        return r.ok ? await r.text() : null;
      } catch {
        return null;
      }
    };
    const out = await proposal(title.trim() || t("editor_untitled"), region, blocks, Object.values(edits), read);
    const name = `whatif-${region}-${stamp()}.patch`;
    download(name, out.text, "text/x-diff");
    saved = t("editor_proposed", { name, n: out.applied, m: out.manual.length });
  }
  // --- Events (#130) ---------------------------------------------------------------------------
  /** What the region lets a what-if do to it: its release reaches (region.toml) and its islands (islands.toml). */
  async function loadEvents(ix: { cycle?: string; handoffs?: { from: string; to: string; at_m?: number }[] } | null) {
    const text = async (p: string) => {
      try {
        const r = await fetch(own(p), { cache: "no-store" });
        return r.ok ? await r.text() : null;
      } catch {
        return null;
      }
    };
    const [rt, it, list] = await Promise.all([
      text(`region-data/${region}/region.toml`),
      text(`region-data/${region}/islands.toml`),
      json<{ whatifs?: { id: string; title: string; finished?: string; edits?: number }[] }>(data("whatif/index.json")),
    ]);
    const joins = new Set((ix?.handoffs ?? []).filter((h) => h.at_m !== undefined).map((h) => h.from));
    releasable = rt ? releaseReaches(rt, joins) : [];
    breachable = it ? readIslands(it) : [];
    runs = list?.whatifs ?? [];
    const from = (ix?.cycle ?? new Date().toISOString()).slice(0, 16);
    release = { reach: releasable[0]?.reach ?? "", flow: null, from, to: "" };
    breach = { island: breachable[0]?.id ?? "", at: from, width: null, invert: null };
  }
  /** A time typed as UTC (datetime-local, read as UTC) in the specification's form. */
  const utc = (v: string) => (v ? `${v.slice(0, 16)}Z` : "");
  const given = (v: number | null | undefined) => (typeof v === "number" && Number.isFinite(v) ? v : undefined);
  function addRelease() {
    const flow = given(release.flow);
    if (!release.reach || !release.from || flow === undefined || flow < 0 || flow > 20_000) return;
    const e: Edit = { change: "dam-release", reach: release.reach, flow_m3s: flow, from: utc(release.from), to: release.to ? utc(release.to) : null };
    edits = { ...edits, [editKey(e)]: e };
  }
  function addBreach() {
    if (!breach.island || !breach.at) return;
    const w = given(breach.width), z = given(breach.invert);
    const e: Edit = { change: "levee-breach", island: breach.island, at: utc(breach.at), ...(w !== undefined && w > 0 ? { width_m: w } : {}), ...(z !== undefined ? { invert_m: z } : {}) };
    edits = { ...edits, [editKey(e)]: e };
  }
  const islandName = (id: string) => breachable.find((i) => i.id === id)?.name ?? id;
  const breachIsland = $derived(breachable.find((i) => i.id === breach.island));

  // --- Sending to the runner (#130, docs/format.md "Model edits") -------------------------------
  // POST the specification with the owner's key as a bearer token; the runner queues it and says where its status is.
  const ENDPOINT = own("runner/whatif");
  async function send() {
    if (!blocks || !ownerKey) return;
    const spec = whatIf(region, title.trim() || t("editor_untitled"), blocks, { cycle: index?.cycle, model_version: index?.model_version, release: index?.release }, Object.values(edits));
    sending = t("editor_sending");
    problems = [];
    try {
      const r = await fetch(ENDPOINT, { method: "POST", headers: { "Content-Type": "application/json", Authorization: `Bearer ${ownerKey}` }, body: JSON.stringify(spec) });
      const body = (await r.json().catch(() => ({}))) as { id?: string; status?: string; status_url?: string; error?: string; problems?: string[] };
      if (r.status === 202 && body.id) {
        sending = null;
        follow({ id: body.id, statusUrl: body.status_url ?? `runner/whatif/${body.id}`, title: spec.title, status: body.status ?? "queued" });
      } else if (r.status === 400) {
        sending = t("editor_send_invalid");
        problems = body.problems?.length ? body.problems : [body.error ?? String(r.status)];
      } else if (r.status === 401 || r.status === 403) sending = t("editor_send_refused");
      else if (r.status === 404 || r.status === 405) sending = t("editor_send_not_yet");
      else if (r.status === 411 || r.status === 413) sending = t("editor_send_too_big");
      else if (r.status === 429) sending = t("editor_send_busy");
      else sending = t("editor_send_failed", { status: r.status });
    } catch {
      sending = t("editor_send_unreached");
    }
  }
  let pollTimer: ReturnType<typeof setTimeout> | null = null;
  /** Follow a what-if sent: kept in this browser, so a reload carries on following it. */
  function follow(j: Job) {
    job = j;
    localStorage.setItem(JOB(), JSON.stringify(j));
    if (pollTimer) clearTimeout(pollTimer);
    if (j.status === "queued" || j.status === "running") pollTimer = setTimeout(check, POLL_MS);
  }
  async function check() {
    pollTimer = null;
    if (!job) return;
    const r = await fetch(own(job.statusUrl), { cache: "no-store" }).catch(() => null);
    if (r?.status === 404) {
      follow({ ...job, status: "lost" });
      return;
    }
    const s = r?.ok ? ((await r.json().catch(() => null)) as Record<string, unknown> | null) : null;
    if (!s) {
      follow(job); // not reached this time: ask again later
      return;
    }
    const str = (k: string) => (typeof s[k] === "string" ? (s[k] as string) : undefined);
    follow({
      ...job,
      status: str("status") ?? job.status,
      started: str("started"),
      finished: str("finished"),
      seconds: typeof s.seconds === "number" ? s.seconds : undefined,
      published: str("published"),
      error: str("error"),
      outcomes: Array.isArray(s.edits) ? (s.edits as Job["outcomes"]) : job.outcomes,
      checked: new Date().toISOString().slice(11, 16),
    });
    if (job?.status === "done") {
      const list = await json<{ whatifs?: { id: string; title: string; finished?: string; edits?: number }[] }>(data("whatif/index.json"));
      runs = list?.whatifs ?? runs;
    }
  }
  function resumeJob() {
    try {
      const j = JSON.parse(localStorage.getItem(JOB()) ?? "null") as Job | null;
      if (j?.id && j.statusUrl) {
        job = j;
        if (j.status === "queued" || j.status === "running") void check();
      }
    } catch {
      localStorage.removeItem(JOB());
    }
  }
  function dismissJob() {
    if (pollTimer) clearTimeout(pollTimer);
    job = null;
    localStorage.removeItem(JOB());
  }
  /** The map, opened on a what-if's file set. */
  const whatifLink = (id: string) => `${page("")}&whatif=${encodeURIComponent(id)}`;
  function saveKey() {
    ownerKey = keyDraft.trim();
    if (ownerKey) localStorage.setItem(KEY, ownerKey);
    else localStorage.removeItem(KEY);
    keyDraft = "";
    keyOpen = false;
  }
  const blockName = (id: string) => regionBlocks.find((b) => b.id === id)?.name ?? id;
  const when = (iso: string) => iso.replace("T", " ").replace(/Z$/, " UTC");
  const editText = (e: Edit) =>
    e.change === "dam-release" ? t("editor_edit_release", { flow: e.flow_m3s.toLocaleString("en-US"), from: when(e.from), to: e.to ? when(e.to) : t("editor_release_to_end") })
    : e.change === "levee-breach" ? t("editor_edit_breach", { at: when(e.at) }) + (e.width_m !== undefined || e.invert_m !== undefined ? ` (${[e.width_m !== undefined ? `${e.width_m} m wide` : "", e.invert_m !== undefined ? `bottom ${e.invert_m} m` : ""].filter(Boolean).join(", ")})` : "")
    : e.change === "law" ? t("editor_edit_law", { process: e.process, from: e.published, to: e.to })
    : e.change === "value" ? t("editor_edit_value", { name: e.name })
    : t("editor_edit_port", { port: e.port, q: e.quantity, to: e.to });
</script>

<div class="editor">
  <div class="map" bind:this={mapEl} class:hidden={layout === "graph"}></div>
  {#if layout === "graph" && schematic}
    <Schematic graph={schematic} {selected} {edited} colours={C} right={selected ? Math.min(450, innerWidth / 3) : 0} onpick={(b) => (selected = b)} onhover={(b) => (hover = b)} />
  {/if}

  <div class="left" style:bottom={`${footHeight + 22}px`}>
  <header class="card">
    <h1>{t("editor_title")}</h1>
    <p>{t("editor_intro")}</p>
    <nav>
      <a href={page("")}>{t("editor_to_map")}</a>
      <a href={page("validation/")}>{t("review_nav")}</a>
      {#each Object.entries(blocks?.regions ?? {}) as [id, r]}
        <a href={regionLink(id)} class:on={id === region}>{r.name.split(",")[0]}</a>
      {/each}
    </nav>
    <div class="layout" role="radiogroup" aria-label={t("editor_layout")}>
      <button role="radio" aria-checked={layout === "map"} class:on={layout === "map"} onclick={() => (layout = "map")}>{t("editor_layout_map")}</button>
      <button role="radio" aria-checked={layout === "graph"} class:on={layout === "graph"} disabled={drawing} onclick={showGraph}>{t("editor_layout_graph")}</button>
    </div>
    {#if index?.release || index?.model_version}<p class="release"><Version release={index.release} version={index.model_version} /></p>{/if}
    {#if problem}<p class="problem">{problem}</p>{:else if drawing}<p>{t("editor_drawing")}</p>{:else if layout === "graph"}<p>{t("editor_graph_note")}</p>{/if}
  </header>

  <nav class="list card" aria-label={t("editor_blocks")}>
    <h2>{t("editor_blocks")}</h2>
    <ul>
      {#each regionBlocks as b (b.id)}
        <li>
          <button class:on={selected === b.id} class:edited={edited.has(b.id)} class:hover={hover === b.id} onclick={() => pickBlock(b.id)}>
            {b.name ?? b.id}<small>{t(`editor_type_${b.type}`) !== `editor_type_${b.type}` ? t(`editor_type_${b.type}`) : b.type}</small>
          </button>
        </li>
      {/each}
    </ul>
  </nav>

  {#if releasable.length || breachable.length || runs.length}
    <section class="events card" aria-label={t("editor_events")}>
      {#if releasable.length || breachable.length}
        <h2>{t("editor_events")}</h2>
        <p class="hint">{t("editor_events_hint")}</p>
      {/if}
      {#if releasable.length}
        <details>
          <summary>{t("editor_release")}</summary>
          <div class="form">
            <label>{t("editor_release_reach")}
              <select bind:value={release.reach}>{#each releasable as r}<option value={r.reach}>{blockName(reachBlock.get(r.reach) ?? r.reach)} ({r.gauge})</option>{/each}</select></label>
            <label>{t("editor_release_flow")}<input type="number" min="0" max="20000" step="any" bind:value={release.flow} /></label>
            <label>{t("editor_release_from")}<input type="datetime-local" bind:value={release.from} /></label>
            <label>{t("editor_release_to")}<input type="datetime-local" bind:value={release.to} /></label>
            <button onclick={addRelease} disabled={given(release.flow) === undefined || !release.from}>{t("editor_release_add")}</button>
          </div>
          <p class="hint">{t("editor_release_note")}</p>
        </details>
      {/if}
      {#if breachable.length}
        <details>
          <summary>{t("editor_breach")}</summary>
          <div class="form">
            <label>{t("editor_breach_island")}
              <select bind:value={breach.island}>{#each breachable as i}<option value={i.id}>{i.name}</option>{/each}</select></label>
            <label>{t("editor_breach_at")}<input type="datetime-local" bind:value={breach.at} /></label>
            <label>{t("editor_breach_width")}<input type="number" min="1" step="any" bind:value={breach.width} placeholder={breachIsland?.width_m !== undefined ? String(breachIsland.width_m) : ""} /></label>
            <label>{t("editor_breach_invert")}<input type="number" step="any" bind:value={breach.invert} placeholder={breachIsland?.invert_m !== undefined ? String(breachIsland.invert_m) : ""} /></label>
            <button onclick={addBreach} disabled={!breach.at}>{t("editor_breach_add")}</button>
          </div>
          <p class="hint">{t("editor_breach_note")}</p>
        </details>
      {/if}
      {#if runs.length}
        <h2>{t("editor_runs")}</h2>
        <ul class="runs">
          {#each runs.slice(0, 5) as w (w.id)}
            <li><a href={whatifLink(w.id)}>{w.title || w.id}</a>{#if w.finished}<small>{when(w.finished)}</small>{/if}</li>
          {/each}
        </ul>
      {/if}
    </section>
  {/if}
  </div>

  {#if hover && hover !== selected}
    <p class="hovering">{blockName(hover)}</p>
  {/if}

  {#if block}
    <aside class="drawer" aria-label={block.name ?? block.id}>
      <button class="close" onclick={() => (selected = null)} aria-label={t("editor_close")}>×</button>
      <h2>{block.name ?? block.id}</h2>
      <p class="meta">{block.type}, {block.dims}D{block.kind ? `, ${block.kind}` : ""}.
        <a href={sourceLink(block.file).href}>{block.file}</a></p>
      {#if block.note}<p class="meta">{block.note}</p>{/if}

      <h3>{t("editor_maths")}</h3>
      <p class="hint">{t("editor_maths_hint")}</p>
      {#each block.laws as row (row.process)}
        {@const opts = choices(blocks!, block, row)}
        {@const now = lawNow(block, row.process, row.name)}
        {@const law = opts.find((o) => o.name === now)}
        <div class="law" class:changed={now !== row.name}>
          <div class="lawhead">
            <span class="process">{row.process}</span>
            {#if opts.length > 1}
              <select value={now} onchange={(e) => setLaw(block, row.process, row.name, (e.target as HTMLSelectElement).value)} aria-label={row.process}>
                {#each opts as o}<option value={o.name}>{o.name}{o.name === row.name ? ` (${t("editor_published")})` : ""}</option>{/each}
              </select>
            {:else}
              <span class="only">{now}</span>
            {/if}
          </div>
          {#if law?.what}<p class="what">{law.what}</p>{/if}
          {#if blocks!.laws[now]?.external}<p class="what">{t("editor_external", { model: blocks!.laws[now].external ?? "" })}</p>{/if}
          {#if law?.refs?.length}
            <p class="src">{#each law.refs as r}<a href={sourceLink(`ref:${r}`).href}>{r}</a>{/each}</p>
          {/if}
          {#if opts.length === 1}<p class="hint">{t("editor_one_law")}</p>{/if}
          {#if now !== row.name}<p class="dep">{t("editor_law_changed", { from: row.name })}</p>{/if}
        </div>
      {/each}

      <h3>{t("editor_settings")}</h3>
      <p class="hint">{t("editor_settings_hint")}</p>
      {#each block.values as v (v.name)}
        {@const k = `${block.id}/value/${v.name}`}
        {@const now = valueNow(block, v)}
        {@const s = shape(v)}
        <div class="value" class:changed={!!edits[k]}>
          <label for={k}>{v.name}{v.unit && v.unit !== "1" ? ` (${v.unit})` : ""}</label>
          {#if v.note}<p class="what">{v.note}</p>{/if}
          {#if s === "number"}
            <input id={k} type="number" step="any" value={now as number} onchange={(e) => setValue(block, v, (e.target as HTMLInputElement).value)} />
          {:else if s === "text"}
            <input id={k} type="text" value={now as string} onchange={(e) => setValue(block, v, (e.target as HTMLInputElement).value)} />
          {:else if s === "bool"}
            <input id={k} type="checkbox" checked={now as boolean} onchange={(e) => setValue(block, v, String((e.target as HTMLInputElement).checked))} />
          {:else}
            {#if v.value === undefined && v.summary}<p class="what">{v.summary}</p>{/if}
            <textarea id={k} rows={Math.min(8, shown(now ?? "").split("\n").length + 1)} placeholder={t("editor_json_placeholder")}
              onchange={(e) => setValue(block, v, (e.target as HTMLTextAreaElement).value)}>{now === undefined ? "" : shown(now)}</textarea>
            {#if jsonProblem[k]}<p class="problem">{jsonProblem[k]}</p>{/if}
          {/if}
          <p class="src">
            {t("editor_source")}
            {#each v.sources as src}{@const l = sourceLink(src)}{#if l.href}<a href={l.href}>{l.label}</a>{:else}<span>{l.label}</span>{/if}{/each}
            {#if v.file}<span class="at">{v.file.split("/").pop()}{v.at ? ` [${v.at}]` : ""}</span>{/if}
          </p>
          {#if edits[k]}<p class="dep">{t("editor_departs")} <button class="link" onclick={() => undo(k)}>{t("editor_undo")}</button></p>{/if}
        </div>
      {/each}

      {#if block.ports.some((p) => p.supplied && Object.keys(p.supplied).length)}
        <h3>{t("editor_boundaries")}</h3>
        <p class="hint">{t("editor_boundaries_hint")}</p>
        {#each block.ports.filter((p) => p.supplied && Object.keys(p.supplied).length) as p (p.id)}
          <div class="port">
            <p class="porthead"><b>{p.id}</b> {p.note ?? p.joins}</p>
            {#each Object.entries(p.supplied!) as [q, src]}
              {@const k = `${block.id}/port/${p.id}/${q}`}
              <div class="supplied" class:changed={!!edits[k]}>
                <label for={k}>{q}</label>
                <input id={k} type="text" value={suppliedNow(block, p.id, q, src)} onchange={(e) => setSupplied(block, p.id, q, src, (e.target as HTMLInputElement).value)} />
              </div>
            {/each}
          </div>
        {/each}
      {/if}
    </aside>
  {/if}

  <footer class="bar card" bind:clientHeight={footHeight}>
    <div class="count">
      {#if count}
        <b>{t("editor_count", { n: count })}</b>
        <ul class="edits">
          {#each Object.entries(edits) as [k, e] (k)}
            <li>
              {#if !isScenario(e)}<button class="link" onclick={() => pickBlock(e.block)}>{blockName(e.block)}</button>{:else if e.change === "dam-release"}<button class="link" onclick={() => pickBlock(reachBlock.get(e.reach) ?? e.reach)}>{blockName(reachBlock.get(e.reach) ?? e.reach)}</button>{:else}<b>{islandName(e.island)}</b>{/if}: {editText(e)}
              <button class="x" onclick={() => undo(k)} aria-label={t("editor_undo")}>×</button>
            </li>
          {/each}
        </ul>
      {:else}
        <b>{t("editor_none")}</b>
      {/if}
    </div>
    <div class="save">
      <input type="text" bind:value={title} placeholder={t("editor_title_placeholder")} aria-label={t("editor_title_placeholder")} />
      <button class="go" disabled={!count} onclick={save}>{t("editor_save")}</button>
      <button disabled={!count} onclick={propose}>{t("editor_propose")}</button>
      {#if ownerKey}<button class="send" disabled={!count} onclick={send}>{t("editor_send")}</button>{/if}
      {#if count}<button onclick={() => (edits = {})}>{t("editor_clear")}</button>{/if}
    </div>
    {#if job}
      <div class="job" aria-live="polite">
        <p>
          <b>{t("editor_job", { title: job.title, id: job.id })}</b>
          {#if job.status === "queued"}{t("editor_job_queued")}
          {:else if job.status === "running"}{t("editor_job_running", { started: job.started ? when(job.started) : "" })}
          {:else if job.status === "done"}{t("editor_job_done", { min: job.seconds !== undefined ? Math.max(1, Math.round(job.seconds / 60)) : "?" })} <a href={whatifLink(job.id)}>{t("editor_job_open")}</a>
          {:else if job.status === "failed"}{t("editor_job_failed", { error: job.error ?? "" })}
          {:else if job.status === "lost"}{t("editor_job_lost")}
          {:else}{job.status}{/if}
          {#if job.checked && (job.status === "queued" || job.status === "running")}<small>{t("editor_job_checked", { at: job.checked })}</small>{/if}
          <button class="link" onclick={dismissJob}>{t("editor_job_dismiss")}</button>
        </p>
        {#if job.outcomes?.length && job.status !== "queued" && job.status !== "running"}
          <ul class="outcomes">
            {#each job.outcomes as o}<li class:not={!o.made}><b>{o.made ? t("editor_job_made") : t("editor_job_not_made")}</b> {o.edit}{o.how || o.why ? `: ${o.how ?? o.why}` : ""}</li>{/each}
          </ul>
        {/if}
      </div>
    {/if}
    {#if problems.length}
      <div class="problems" role="alert">
        <p>{sending}</p>
        <ul>{#each problems as p}<li>{p}</li>{/each}</ul>
      </div>
    {/if}
    <p class="note">
      {(problems.length ? null : sending) ?? saved ?? (ownerKey ? t("editor_run_note_owner") : t("editor_run_note"))}
      {#if !keyOpen}
        <button class="link" onclick={() => (keyOpen = true)}>{ownerKey ? t("editor_key_change") : t("editor_key_owner")}</button>
      {:else}
        <span class="key">
          <input type="password" bind:value={keyDraft} placeholder={t("editor_key_placeholder")} aria-label={t("editor_key_placeholder")} autocomplete="off" />
          <button onclick={saveKey}>{keyDraft.trim() || !ownerKey ? t("editor_key_keep") : t("editor_key_forget")}</button>
          <button class="link" onclick={() => (keyOpen = false)}>{t("editor_close")}</button>
        </span>
      {/if}
    </p>
  </footer>
</div>

<style>
  :global(html, body, #app) { margin: 0; height: 100%; font-family: system-ui, sans-serif; color: var(--ink); background: var(--ground); }
  .editor { position: relative; height: 100%; overflow: hidden; }
  .map { position: absolute; inset: 0; }
  .map.hidden { visibility: hidden; }
  .layout { display: inline-flex; gap: 0; margin: 0.5rem 0 0.2rem; border: 1px solid var(--dolphin-500); border-radius: 6px; overflow: hidden; }
  .layout button { font: inherit; font-size: 0.8rem; background: transparent; color: var(--ink); border: 0; padding: 0.25rem 0.7rem; cursor: pointer; }
  .layout button.on { background: var(--chosen); }
  .key { display: inline-flex; gap: 0.4rem; align-items: center; margin-left: 0.6rem; }
  .events { align-self: flex-start; width: 17rem; box-sizing: border-box; flex: 0 1 auto; min-height: 0; overflow-y: auto; overflow-x: hidden; }
  .events h2 { font-size: 0.8rem; font-weight: 600; color: var(--ink-muted); margin: 0.2rem 0 0.3rem; }
  .events details { margin: 0.35rem 0; }
  .events summary { cursor: pointer; font-size: 0.85rem; }
  .events .form { display: grid; gap: 0.35rem; margin: 0.45rem 0 0.2rem; font-size: 0.8rem; }
  .events .form label { display: grid; gap: 0.15rem; }
  .events .form input, .events .form select { width: 100%; min-width: 0; box-sizing: border-box; font: inherit; background: var(--ground); color: var(--ink); border: 1px solid var(--dolphin-500); border-radius: 4px; padding: 0.2rem 0.35rem; }
  .events .form button { justify-self: start; }
  .runs { list-style: none; padding: 0; margin: 0.3rem 0 0; font-size: 0.8rem; }
  .runs li { display: flex; gap: 0.5rem; align-items: baseline; padding: 0.12rem 0; }
  .runs small { color: var(--ink-muted, inherit); opacity: 0.7; }
  .job { font-size: 0.82rem; margin: 0.3rem 0; }
  .job p { margin: 0; }
  .job small { opacity: 0.7; margin-left: 0.4rem; }
  .outcomes, .problems ul { margin: 0.25rem 0 0.3rem; padding-left: 1.1rem; font-size: 0.8rem; }
  .outcomes li.not b { color: #fa742a; }
  .problems { font-size: 0.82rem; margin: 0.3rem 0; }
  .problems p { margin: 0; }
  .problems ul { color: #fa742a; }
  .key input { width: 14rem; font: inherit; font-size: 0.8rem; background: var(--dolphin-600); color: var(--ink); border: 1px solid var(--dolphin-500); border-radius: 4px; padding: 0.2rem 0.4rem; }
  button.send { border-color: var(--cadmium-signal); }
  .card { background: var(--ground-veil); border: 1px solid var(--dolphin-600); border-radius: 8px; padding: 0.7rem 0.9rem; }
  .left { position: absolute; top: 12px; left: 12px; bottom: 130px; width: 22rem; display: flex; flex-direction: column; gap: 10px; pointer-events: none; }
  .left > * { pointer-events: auto; }
  h1 { font-size: 1.15rem; margin: 0 0 0.3rem; }
  header p { margin: 0 0 0.5rem; font-size: 0.82rem; line-height: 1.4; color: var(--ink-muted); }
  nav a { color: var(--link-on-dark); font-size: 0.82rem; margin-right: 0.8rem; text-decoration: none; }
  nav a.on { color: var(--ink); border-bottom: 2px solid var(--phosphor-gridline); }
  nav a:hover { text-decoration: underline; }
  .release { --version-link: var(--link-on-dark); font-size: 0.78rem !important; margin: 0.4rem 0 0 !important; }
  .problem { color: var(--warn-on-dark) !important; }
  .list { min-height: min(9rem, 100%); flex: 0 1 auto; overflow-y: auto; align-self: flex-start; max-width: 17rem; }
  .list h2, .drawer h3 { font-size: 0.8rem; font-weight: 600; color: var(--ink-muted); margin: 0 0 0.4rem; }
  .list ul { list-style: none; margin: 0; padding: 0; }
  .list button { width: 100%; text-align: left; font: inherit; font-size: 0.82rem; color: var(--ink); background: transparent; border: 0; border-left: 3px solid transparent; padding: 0.25rem 0.5rem; cursor: pointer; display: flex; justify-content: space-between; gap: 0.5rem; }
  .list button small { color: var(--ink-muted); font-size: 0.72rem; white-space: nowrap; }
  .list button:hover, .list button.hover { background: var(--dolphin-600); }
  .list button.on { border-left-color: var(--reticle-glow); background: rgba(151, 199, 152, 0.12); }
  .list button.edited { border-left-color: var(--cadmium-signal-light); }
  .hovering { position: absolute; left: 50%; top: 14px; transform: translateX(-50%); background: var(--ground-veil); padding: 0.3rem 0.7rem; border-radius: 6px; font-size: 0.85rem; margin: 0; pointer-events: none; }
  .drawer { position: absolute; top: 12px; right: 12px; bottom: 130px; width: min(27rem, calc(100% - 24px)); overflow-y: auto; background: var(--ground-veil-strong); border: 1px solid var(--dolphin-600); border-radius: 8px; padding: 0.9rem 1rem 1.2rem; }
  .drawer h2 { font-size: 1.1rem; margin: 0 2rem 0.3rem 0; }
  .drawer h3 { margin-top: 1.3rem; }
  .close { position: absolute; top: 0.5rem; right: 0.6rem; font-size: 1.3rem; background: none; border: 0; color: var(--ink-muted); cursor: pointer; }
  .meta { font-size: 0.78rem; color: var(--ink-muted); margin: 0 0 0.3rem; overflow-wrap: anywhere; }
  .meta a, .src a, .job a, .runs a { color: var(--link-on-dark); }
  .hint { font-size: 0.76rem; color: var(--ink-muted); margin: 0 0 0.5rem; line-height: 1.4; }
  .law, .value, .supplied { border-left: 3px solid var(--dolphin-600); padding: 0.35rem 0 0.35rem 0.6rem; margin: 0 0 0.5rem; }
  .law.changed, .value.changed, .supplied.changed { border-left-color: var(--cadmium-signal-light); }
  .lawhead { display: flex; align-items: center; gap: 0.6rem; flex-wrap: wrap; }
  .process { font-weight: 600; font-size: 0.86rem; min-width: 6rem; }
  .only { font-size: 0.84rem; }
  select, input[type="text"], input[type="number"], textarea { font: inherit; font-size: 0.82rem; background: var(--dolphin-600); color: var(--ink); border: 1px solid var(--dolphin-500); border-radius: 4px; padding: 0.25rem 0.4rem; max-width: 100%; box-sizing: border-box; }
  input[type="text"], input[type="number"], textarea { width: 100%; }
  textarea { font-family: ui-monospace, monospace; font-size: 0.74rem; resize: vertical; }
  label { display: block; font-weight: 600; font-size: 0.84rem; margin-bottom: 0.2rem; }
  .what { font-size: 0.78rem; color: var(--ink-muted); margin: 0.2rem 0 0.3rem; line-height: 1.4; }
  .src { font-size: 0.74rem; color: var(--ink-muted); margin: 0.3rem 0 0; display: flex; flex-wrap: wrap; gap: 0.2rem 0.6rem; }
  .src .at { color: var(--dolphin-400); }
  .dep { font-size: 0.76rem; color: var(--cadmium-signal-light); margin: 0.3rem 0 0; }
  .port { margin: 0 0 0.8rem; }
  .porthead { font-size: 0.78rem; color: var(--ink-muted); margin: 0 0 0.3rem; }
  .porthead b { color: var(--ink); }
  .supplied { display: grid; grid-template-columns: 7rem 1fr; align-items: center; gap: 0.5rem; }
  .supplied label { margin: 0; font-weight: 500; }
  .bar { position: absolute; left: 12px; right: 12px; bottom: 12px; display: grid; grid-template-columns: 1fr auto; gap: 0.3rem 1.2rem; align-items: start; }
  .count { font-size: 0.85rem; max-height: 4.6rem; overflow-y: auto; }
  .edits { list-style: none; margin: 0.2rem 0 0; padding: 0; font-size: 0.78rem; color: var(--ink-muted); }
  .save { display: flex; gap: 0.5rem; align-items: center; }
  .save input { width: 16rem; }
  button.go, .save button { font: inherit; font-size: 0.85rem; background: var(--control); color: var(--ink); border: 1px solid var(--control-edge); border-radius: 6px; padding: 0.35rem 0.9rem; cursor: pointer; }
  button.go { background: var(--chosen); border-color: var(--chosen-edge); }
  button:disabled { opacity: 0.45; cursor: default; }
  .note { grid-column: 1 / -1; margin: 0; font-size: 0.76rem; color: var(--ink-muted); }
  .link { font: inherit; background: none; border: 0; padding: 0; color: var(--link-on-dark); cursor: pointer; text-decoration: underline; }
  .x { background: none; border: 0; color: var(--ink-muted); cursor: pointer; }
  button:focus-visible, a:focus-visible, select:focus-visible, input:focus-visible, textarea:focus-visible { outline: 2px solid var(--chosen-edge); outline-offset: 1px; }
  @media (max-width: 760px) {
    .list { display: none; }
    .bar { grid-template-columns: 1fr; }
    .drawer { bottom: 190px; }
  }
</style>
