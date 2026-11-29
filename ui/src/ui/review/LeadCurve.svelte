<script lang="ts">
  // A measure by lead day: one line per series, the chosen ones strong, the
  // rest faint behind them, with the line where the baseline is matched.
  interface Series {
    id: string;
    values: [number, number | null][];
    strong?: boolean;
    colour?: string;
    dash?: boolean;
  }
  interface Props {
    series: Series[];
    domain: [number, number];
    /** Where to draw the reference line (0 for skill and bias). */
    zero?: number | null;
    yLabel: string;
    width?: number;
    height?: number;
  }
  let { series, domain, zero = 0, yLabel, width = 360, height = 190 }: Props = $props();

  const L = 40, R = 10, T = 12, B = 28;
  const leads = $derived([...new Set(series.flatMap((s) => s.values.map(([l]) => l)))].sort((a, b) => a - b));
  const maxLead = $derived(Math.max(1, ...leads));
  const x = (l: number) => L + (l / maxLead) * (width - L - R);
  const y = (v: number) => T + (1 - (Math.max(domain[0], Math.min(domain[1], v)) - domain[0]) / (domain[1] - domain[0] || 1)) * (height - T - B);
  function path(vs: [number, number | null][]): string {
    let d = "", pen = false;
    for (const [l, v] of vs) {
      if (v === null) { pen = false; continue; }
      d += `${pen ? "L" : "M"}${x(l).toFixed(1)},${y(v).toFixed(1)}`;
      pen = true;
    }
    return d;
  }
  const yTicks = $derived([domain[0], (domain[0] + domain[1]) / 2, domain[1]]);
  const fmt = (v: number) => (Math.abs(v) >= 100 ? v.toFixed(0) : Math.abs(v) >= 10 ? v.toFixed(1) : v.toFixed(2).replace(/\.?0+$/, "") || "0");
</script>

<svg viewBox={`0 0 ${width} ${height}`} {width} {height} class="lead" role="img" aria-label={yLabel}>
  {#each yTicks as v}
    <line x1={L} x2={width - R} y1={y(v)} y2={y(v)} class="grid" />
    <text x={L - 5} y={y(v) + 3} text-anchor="end" class="tick">{fmt(v)}</text>
  {/each}
  {#if zero !== null && zero >= domain[0] && zero <= domain[1]}
    <line x1={L} x2={width - R} y1={y(zero)} y2={y(zero)} class="zero" />
  {/if}
  {#each leads as l}
    {#if l % 2 === 0 || maxLead <= 7}
      <text x={x(l)} y={height - B + 13} text-anchor="middle" class="tick">{l}</text>
    {/if}
  {/each}
  <text x={width - R} y={height - 3} text-anchor="end" class="axis">days ahead</text>
  <text x={4} y={T - 2} class="axis">{yLabel}</text>
  {#each series.filter((s) => !s.strong) as s (s.id)}
    <path d={path(s.values)} class="faint" />
  {/each}
  {#each series.filter((s) => s.strong) as s (s.id)}
    <path d={path(s.values)} class="strong" style:stroke={s.colour} class:dash={s.dash} />
    {#each s.values as [l, v]}
      {#if v !== null}<circle cx={x(l)} cy={y(v)} r="2.4" style:fill={s.colour} class="dot" />{/if}
    {/each}
  {/each}
</svg>

<style>
  .lead { display: block; max-width: 100%; height: auto; font-variant-numeric: tabular-nums; }
  .grid { stroke: var(--dolphin-200); stroke-width: 0.6; }
  .zero { stroke: var(--page-ink); stroke-width: 1; stroke-dasharray: 3 2; }
  .tick { font-size: 9.5px; fill: var(--page-ink-muted); }
  .axis { font-size: 10px; fill: var(--page-ink-muted); }
  .faint { fill: none; stroke: var(--dolphin-300); stroke-width: 0.8; }
  .strong { fill: none; stroke: var(--page-ink); stroke-width: 2; }
  .strong.dash { stroke-dasharray: 4 3; stroke-width: 1.6; }
  .dot { fill: var(--page-ink); }
</style>
