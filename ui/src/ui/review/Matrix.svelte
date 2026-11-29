<script lang="ts">
  // Each day's forecast of each later day: a row per issue day, a column per
  // target day, a square per forecast, coloured by the chosen measure. The
  // diagonal is the same day; each step right of it is a day further ahead.
  // Choosing a column picks a target day: how every earlier day forecast it.
  import { colour, type Cell, type Measure } from "./data";

  interface Props {
    days: string[];
    cells: Map<string, Cell>;
    measure: Measure;
    span: [number, number];
    target: string | null;
    hovered: Cell | null;
    size?: number;
    label: string;
    onpick: (target: string) => void;
    onhover: (c: Cell | null) => void;
  }
  let { days, cells, measure, span, target, hovered, size = 16, label, onpick, onhover }: Props = $props();

  const LEFT = 46, TOP = 30;
  const w = $derived(LEFT + days.length * size + 6);
  const h = $derived(TOP + days.length * size + 6);
  const short = (d: string) => `${+d.slice(8, 10)} ${["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][+d.slice(5, 7) - 1]}`;
  // A date label every week, and on the first and last day.
  const tick = (i: number) => i === 0 || i === days.length - 1 || (days.length - 1 - i) % 7 === 0;
  const col = $derived(target ? days.indexOf(target) : -1);

  function key(e: KeyboardEvent, d: string) {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      onpick(d);
    }
    const i = days.indexOf(d);
    if (e.key === "ArrowRight" && i < days.length - 1) onpick(days[i + 1]);
    if (e.key === "ArrowLeft" && i > 0) onpick(days[i - 1]);
  }
</script>

<svg viewBox={`0 0 ${w} ${h}`} width={w} height={h} role="group" aria-label={label} class="matrix">
  <text x={LEFT} y={11} class="axis">forecast of ⟶</text>
  <text x={4} y={TOP - 6} class="axis">made on</text>
  {#each days as d, i}
    {#if tick(i)}
      <text x={LEFT + i * size + size / 2} y={TOP - 6} class="tick" text-anchor="middle">{short(d)}</text>
      <text x={LEFT - 5} y={TOP + i * size + size * 0.7} class="tick" text-anchor="end">{short(d)}</text>
    {/if}
  {/each}
  {#if col >= 0}
    <rect x={LEFT + col * size - 1} y={TOP - 1} width={size + 2} height={(col + 1) * size + 2} class="column" />
  {/if}
  {#each days as issue, i}
    {#each days as tgt, j}
      {#if j >= i}
        {@const c = cells.get(`${issue}|${tgt}`)}
        {#if c}
          <rect
            x={LEFT + j * size + 0.5}
            y={TOP + i * size + 0.5}
            width={size - 1}
            height={size - 1}
            rx="1.5"
            fill={c.value === null ? "url(#none)" : colour(c.value, measure, span)}
            class:on={hovered?.issue === issue && hovered?.target === tgt}
            onmouseenter={() => onhover(c)}
            onmouseleave={() => onhover(null)}
            onclick={() => onpick(tgt)}
            role="presentation"
          />
        {:else}
          <rect x={LEFT + j * size + size / 2 - 0.75} y={TOP + i * size + size / 2 - 0.75} width="1.5" height="1.5" class="empty" />
        {/if}
      {/if}
    {/each}
  {/each}
  <!-- One focusable strip per target day: pick it by keyboard as by pointer. -->
  {#each days as d, j}
    <rect x={LEFT + j * size} y={TOP + days.length * size + 1} width={size} height="4" class="pick" class:chosen={j === col}
      tabindex="0" role="button" aria-label={`Forecasts of ${d}`} onclick={() => onpick(d)} onkeydown={(e) => key(e, d)} />
  {/each}
  <defs>
    <pattern id="none" width="4" height="4" patternUnits="userSpaceOnUse">
      <path d="M0 4 L4 0" stroke="#b4bec4" stroke-width="0.8" />
    </pattern>
  </defs>
</svg>

<style>
  .matrix { display: block; max-width: 100%; height: auto; font-variant-numeric: tabular-nums; }
  .axis { font-size: 10px; fill: var(--page-ink-muted); }
  .tick { font-size: 9.5px; fill: var(--page-ink-muted); }
  rect { cursor: pointer; }
  rect.on { stroke: var(--page-ink); stroke-width: 1.5; }
  rect.empty { fill: var(--dolphin-300); cursor: default; }
  rect.column { fill: none; stroke: var(--page-ink); stroke-width: 1; stroke-dasharray: 2 2; cursor: default; }
  rect.pick { fill: var(--dolphin-100); }
  rect.pick.chosen { fill: var(--page-ink); }
  rect.pick:focus-visible { outline: none; fill: var(--oscilloscope-deep); }
</style>
