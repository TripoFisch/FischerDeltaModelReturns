<script lang="ts">
  // The schematic view (#131): the model's graph, relaxed so dense parts open
  // up (schematic.ts). Drag to move, wheel to zoom. A click picks a part
  // (#177): a channel, a river's element, a junction, a pool or an interface,
  // and with it its block.
  import { locate, type Graph, type SEdge } from "./schematic";
  import { parseKey, type PartRef } from "./parts";

  interface Props {
    graph: Graph;
    selected: string | null;
    /** The part picked (parts.ts partKey). */
    picked: string | null;
    edited: Set<string>;
    /** Blocks carved out of another by a what-if edit (#178), drawn in their own colour. */
    carved?: Set<string>;
    colours: { line: string; node: string; mesh: string; pick: string; edit: string; iface: string; join: string; warn: string; carve?: string };
    /** Each interface's label, by its id. */
    labels: Map<string, string>;
    onpick: (block: string | null, part: PartRef | null) => void;
    onhover: (text: string | null) => void;
    /** Screen pixels the drawer takes on the right, when one is open. */
    right?: number;
    /** A part to bring into view: its key, and a count that changes each time it is asked. */
    focus?: { key: string; n: number } | null;
  }
  let { graph, selected, picked, edited, carved = new Set(), colours, labels, onpick, onhover, right = 0, focus = null }: Props = $props();

  const xs = $derived(graph.nodes.map((n) => n.x)), ys = $derived(graph.nodes.map((n) => n.y));
  const bounds = $derived([Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)]);
  // The view: centre and kilometres across, starting with the whole graph (with room for the panels).
  let view = $state<{ cx: number; cy: number; w: number } | null>(null);
  let el: SVGSVGElement;
  let box = $state({ w: 1000, h: 700 });
  // Room the panels take: the left column on a wide screen, the drawer on the right, the bar at the foot.
  const leftPad = $derived(box.w > 760 ? 400 : 0);
  // The whole graph in the space the panels leave.
  const fit = $derived.by(() => {
    const bw = bounds[2] - bounds[0], bh = bounds[3] - bounds[1];
    const freeW = Math.max(200, box.w - leftPad - right), freeH = Math.max(200, box.h - 170);
    const kmPerPx = Math.max(bw / freeW, bh / freeH) * 1.08;
    const w = kmPerPx * box.w;
    return { cx: (bounds[0] + bounds[2]) / 2 - ((leftPad - right) / 2) * kmPerPx, cy: (bounds[1] + bounds[3]) / 2 + (170 / 2 - 12) * kmPerPx, w };
  });
  const v = $derived(view ?? fit);
  const h = $derived(v.w * (box.h / box.w));
  const unit = $derived(v.w / box.w); // km per screen pixel
  // The interfaces' labels once zoomed in: at the whole model's scale they would crowd, so only a join that doesn't meet is labelled.
  const labelled = $derived(v.w < fit.w * 0.45);

  // Bring a part into view, at a scale where its neighbours can be picked too.
  let lastFocus = 0;
  $effect(() => {
    if (!focus || focus.n === lastFocus) return;
    lastFocus = focus.n;
    const at = locate(graph, focus.key);
    if (!at) return;
    const whole = fit.w;
    const w = Math.min(whole, Math.max(at.span * 4, whole / 12));
    const k = w / box.w;
    view = { cx: at.x - ((leftPad - right) / 2) * k, cy: at.y + (170 / 2 - 12) * k, w };
  });

  // With a part picked, its block is drawn only a shade lighter, so the part itself stands out.
  const colour = (block: string, normal: string) =>
    block === selected ? (picked ? colours.join : colours.pick) : carved.has(block) ? (colours.carve ?? colours.edit) : edited.has(block) ? colours.edit : normal;
  /** Is this edge the part picked: a channel by its key, a river's element by the stretch that holds it. */
  function edgePicked(e: SEdge): boolean {
    if (!picked) return false;
    if (e.key === picked && e.kind !== "join") return true;
    if (e.kind === "river" && picked.startsWith("element:") && e.elems) {
      const p = parseKey(picked);
      return !!p && p.type === "element" && p.reach === e.reach && e.elems[0] <= p.index && p.index < e.elems[1];
    }
    return false;
  }

  /** The point clicked, in the graph's km. */
  function at(ev: MouseEvent): [number, number] {
    const r = el.getBoundingClientRect();
    return [v.cx - v.w / 2 + ((ev.clientX - r.left) / r.width) * v.w, v.cy - h / 2 + ((ev.clientY - r.top) / r.height) * h];
  }
  /** The part an edge is: a channel, a pool's link, an interface's join, or the river's element under the click. */
  function edgePart(e: SEdge, ev: MouseEvent): PartRef | null {
    if (e.kind === "river" && e.reach && e.elems) {
      const a = graph.nodes[e.a], b = graph.nodes[e.b];
      const [x, y] = at(ev);
      const dx = b.x - a.x, dy = b.y - a.y;
      const f = Math.min(0.9999, Math.max(0, ((x - a.x) * dx + (y - a.y) * dy) / (dx * dx + dy * dy || 1)));
      return { type: "element", reach: e.reach, index: e.elems[0] + Math.floor(f * (e.elems[1] - e.elems[0])) };
    }
    return e.key ? parseKey(e.key) : null;
  }
  const edgeHover = (e: SEdge) => (e.iface ? labels.get(e.iface) ?? e.iface : e.key?.startsWith("channel:") ? `${e.block}: ${e.key.split(":")[0]} ${e.key.split(":")[2]}` : e.block);

  function wheel(e: WheelEvent) {
    e.preventDefault();
    const [px, py] = at(e);
    const k = Math.exp(e.deltaY * 0.0015);
    view = { cx: px + (v.cx - px) * k, cy: py + (v.cy - py) * k, w: v.w * k };
  }
  let drag: { x: number; y: number; cx: number; cy: number; moved: boolean } | null = null;
  function down(e: PointerEvent) {
    drag = { x: e.clientX, y: e.clientY, cx: v.cx, cy: v.cy, moved: false };
  }
  function move(e: PointerEvent) {
    if (!drag) return;
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (Math.abs(dx) + Math.abs(dy) > 3) drag.moved = true;
    view = { cx: drag.cx - dx * unit, cy: drag.cy - dy * unit, w: v.w };
  }
  let moved = false;
  function up(e: PointerEvent) {
    const was = drag;
    drag = null;
    moved = !!was?.moved;
    if (was && !was.moved && !(e.target as Element).closest("[data-block]")) onpick(null, null);
  }
  const pick = (block: string, part: PartRef | null) => {
    if (!moved) onpick(block, part);
  };
</script>

<svg
  bind:this={el}
  bind:clientWidth={box.w}
  bind:clientHeight={box.h}
  viewBox={`${v.cx - v.w / 2} ${v.cy - h / 2} ${v.w} ${h}`}
  class="schematic"
  role="application"
  aria-label="The model as a graph"
  onwheel={wheel}
  onpointerdown={down}
  onpointermove={move}
  onpointerup={up}
>
  {#each graph.edges as e, i (i)}
    {@const a = graph.nodes[e.a]}
    {@const b = graph.nodes[e.b]}
    {#if e.kind === "join"}
      <line x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke={e.flagged ? colours.warn : picked === e.key ? colours.pick : colours.join}
        stroke-width={1.4 * unit} stroke-dasharray={`${3 * unit} ${2 * unit}`} />
    {:else}
      <line x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke={edgePicked(e) ? colours.pick : colour(e.block, e.kind === "link" ? colours.mesh : colours.line)}
        stroke-width={(edgePicked(e) ? 3.4 : e.kind === "river" ? 2.2 : e.kind === "link" ? 1 : 1.4) * unit}
        stroke-dasharray={e.kind === "canal" ? `${4 * unit} ${2 * unit}` : e.kind === "link" ? `${1.5 * unit} ${1.5 * unit}` : undefined} />
    {/if}
    <line x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke="transparent" stroke-width={12 * unit} data-block={e.block}
      role="presentation" onclick={(ev) => pick(e.block, edgePart(e, ev))} onmouseenter={() => onhover(edgeHover(e))} onmouseleave={() => onhover(null)} />
  {/each}
  {#each graph.nodes as n, i (i)}
    {#if n.mesh}
      <circle cx={n.x} cy={n.y} r={16 * unit} fill="none" stroke={colour(n.block, colours.mesh)} stroke-width={2 * unit} data-block={n.block}
        role="presentation" onclick={() => pick(n.block, null)} onmouseenter={() => onhover(n.block)} onmouseleave={() => onhover(null)} />
      <circle cx={n.x} cy={n.y} r={11 * unit} fill={colour(n.block, colours.mesh)} opacity="0.25" pointer-events="none" />
    {:else if n.pool}
      <circle cx={n.x} cy={n.y} r={(picked === n.key ? 7 : 5) * unit} fill={picked === n.key ? colours.pick : colours.mesh} fill-opacity={picked === n.key ? 0.9 : 0.35}
        stroke={colour(n.block, colours.mesh)} stroke-width={1.2 * unit} data-block={n.block} role="presentation"
        onclick={() => pick(n.block, n.key ? parseKey(n.key) : null)} onmouseenter={() => onhover(n.key?.split(":")[2] ?? n.block)} onmouseleave={() => onhover(null)} />
    {:else if n.iface}
      {@const s = (picked === n.key ? 7 : 5) * unit}
      <rect x={n.x - s} y={n.y - s} width={2 * s} height={2 * s} transform={`rotate(45 ${n.x} ${n.y})`}
        fill={picked === n.key ? colours.pick : n.flagged ? colours.warn : colours.iface} stroke="#10171a" stroke-width={0.8 * unit}
        data-block={n.block} role="presentation" onclick={() => pick(n.block, { type: "interface", id: n.iface! })}
        onmouseenter={() => onhover(labels.get(n.iface!) ?? n.iface!)} onmouseleave={() => onhover(null)} />
      {#if labelled || n.flagged || picked === n.key}
        <text x={n.x + 9 * unit} y={n.y + 3.5 * unit} font-size={10.5 * unit} fill={n.flagged ? colours.warn : colours.iface} class="label" pointer-events="none">
          {(n.flagged ? "⚠ " : "") + (labels.get(n.iface) ?? n.iface)}
        </text>
      {/if}
    {:else}
      <circle cx={n.x} cy={n.y} r={(picked === n.key ? 4 : 1.8) * unit} fill={picked === n.key ? colours.pick : colour(n.block, colours.node)} pointer-events="none" />
      {#if n.key}
        <circle cx={n.x} cy={n.y} r={5 * unit} fill="transparent" data-block={n.block} role="presentation"
          onclick={() => pick(n.block, n.key ? parseKey(n.key) : null)} onmouseenter={() => onhover(`${n.block}: ${n.key?.split(":")[0]} ${n.key?.split(":")[2]}`)} onmouseleave={() => onhover(null)} />
      {/if}
    {/if}
  {/each}
</svg>

<style>
  .schematic { position: absolute; inset: 0; width: 100%; height: 100%; cursor: grab; touch-action: none; }
  .schematic:active { cursor: grabbing; }
  line[data-block], circle[data-block], rect[data-block] { cursor: pointer; }
  .label { font-family: system-ui, sans-serif; paint-order: stroke; stroke: #10171a; stroke-width: 0.35em; stroke-linejoin: round; }
</style>
