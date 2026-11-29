<script lang="ts">
  // The schematic view (#131): the model's graph, relaxed so dense parts open
  // up (schematic.ts). Drag to move, wheel to zoom; pick an edge for its block.
  import type { Graph } from "./schematic";

  interface Props {
    graph: Graph;
    selected: string | null;
    edited: Set<string>;
    colours: { line: string; node: string; mesh: string; pick: string; edit: string };
    onpick: (block: string | null) => void;
    onhover: (block: string | null) => void;
    /** Screen pixels the drawer takes on the right, when one is open. */
    right?: number;
  }
  let { graph, selected, edited, colours, onpick, onhover, right = 0 }: Props = $props();

  const xs = $derived(graph.nodes.map((n) => n.x)), ys = $derived(graph.nodes.map((n) => n.y));
  const bounds = $derived([Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)]);
  // The view: centre and kilometres across, starting with the whole graph (with room for the panels).
  let view = $state<{ cx: number; cy: number; w: number } | null>(null);
  let el: SVGSVGElement;
  let box = $state({ w: 1000, h: 700 });
  // The whole graph in the space the panels leave: 400 px on the left, the drawer's on the right, 170 at the foot.
  const fit = $derived.by(() => {
    const bw = bounds[2] - bounds[0], bh = bounds[3] - bounds[1];
    const freeW = Math.max(200, box.w - 400 - right), freeH = Math.max(200, box.h - 170);
    const kmPerPx = Math.max(bw / freeW, bh / freeH) * 1.08;
    const w = kmPerPx * box.w;
    return { cx: (bounds[0] + bounds[2]) / 2 - ((400 - right) / 2) * kmPerPx, cy: (bounds[1] + bounds[3]) / 2 + (170 / 2 - 12) * kmPerPx, w };
  });
  const v = $derived(view ?? fit);
  const h = $derived(v.w * (box.h / box.w));
  const unit = $derived(v.w / box.w); // km per screen pixel

  const colour = (block: string, normal: string) => (block === selected ? colours.pick : edited.has(block) ? colours.edit : normal);

  function wheel(e: WheelEvent) {
    e.preventDefault();
    const r = el.getBoundingClientRect();
    const px = v.cx - v.w / 2 + ((e.clientX - r.left) / r.width) * v.w;
    const py = v.cy - h / 2 + ((e.clientY - r.top) / r.height) * h;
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
  function up(e: PointerEvent) {
    const was = drag;
    drag = null;
    if (was && !was.moved && !(e.target as Element).closest("[data-block]")) onpick(null);
  }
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
    <line x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke={colour(e.block, colours.line)}
      stroke-width={(e.kind === "river" ? 2.2 : 1.4) * unit} stroke-dasharray={e.kind === "canal" ? `${4 * unit} ${2 * unit}` : undefined} />
    <line x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke="transparent" stroke-width={12 * unit} data-block={e.block}
      role="presentation" onclick={() => onpick(e.block)} onmouseenter={() => onhover(e.block)} onmouseleave={() => onhover(null)} />
  {/each}
  {#each graph.nodes as n, i (i)}
    {#if n.mesh}
      <circle cx={n.x} cy={n.y} r={16 * unit} fill="none" stroke={colour(n.block, colours.mesh)} stroke-width={2 * unit} data-block={n.block}
        role="presentation" onclick={() => onpick(n.block)} onmouseenter={() => onhover(n.block)} onmouseleave={() => onhover(null)} />
      <circle cx={n.x} cy={n.y} r={11 * unit} fill={colour(n.block, colours.mesh)} opacity="0.25" pointer-events="none" />
    {:else}
      <circle cx={n.x} cy={n.y} r={1.8 * unit} fill={colour(n.block, colours.node)} pointer-events="none" />
    {/if}
  {/each}
</svg>

<style>
  .schematic { position: absolute; inset: 0; width: 100%; height: 100%; cursor: grab; touch-action: none; }
  .schematic:active { cursor: grabbing; }
  line[data-block], circle[data-block] { cursor: pointer; }
</style>
