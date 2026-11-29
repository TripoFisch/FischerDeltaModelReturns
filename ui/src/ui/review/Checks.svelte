<script lang="ts">
  // The region's checks of its models against measurements (tools/validation/checks.toml,
  // gathered by tools/review_data.py): what each tests, what was held out, and
  // the dye clouds where the region has them, drawn as the cloud's timing and spread.
  import { sourceLink, t } from "../site";
  import type { RegionChecks } from "./data";

  let { checks }: { checks: RegionChecks } = $props();
  const linkify = (s: string) =>
    s.split(/(ref:[a-z][a-z0-9_]*)/).map((part) => (part.startsWith("ref:") ? sourceLink(part) : { label: part, href: null }));
  const repo = (p: string) => sourceLink(p).href;

  // Dye: each run's cloud as a bar from (centroid - spread) to (centroid + spread), the peak marked.
  const dye = $derived(checks.dye ? Object.entries(checks.dye.reaches) : []);
  const lo = $derived(Math.min(...dye.flatMap(([, rs]) => rs.map((r) => r.centroid_d - r.spread_d)), 99));
  const hi = $derived(Math.max(...dye.flatMap(([, rs]) => rs.map((r) => r.centroid_d + r.spread_d)), 0));
  const X = (d: number) => 140 + ((d - lo) / (hi - lo || 1)) * 380;
</script>

<div class="cat">
  {#each checks.checks as c (c.id)}
    <article>
      <h3>{c.quantity}</h3>
      <p class="kind">{c.kind}{c.period ? `, ${c.period}` : ""}</p>
      {#if c.held_out}<p><b>{t("review_held_out")}</b> {c.held_out}</p>{/if}
      {#if c.data}<p class="data">{#each linkify(c.data) as p}{#if p.href}<a href={p.href}>{p.label}</a>{:else}{p.label}{/if}{/each}</p>{/if}
      {#if c.results}<p class="data"><a href={repo(c.results)}>{c.results}</a></p>{/if}
    </article>
  {/each}
</div>

{#if dye.length}
  <h3 class="dye">{t("review_dye")}</h3>
  <p class="sub">{t("review_dye_sub", { engine: checks.dye!.engine })}</p>
  <svg viewBox={`0 0 540 ${dye.reduce((n, [, rs]) => n + rs.length * 16 + 22, 6)}`} width="540" class="dyechart" role="img" aria-label={t("review_dye")}>
    {#each dye as [reach, runs], k}
      {@const y0 = dye.slice(0, k).reduce((n, [, rs]) => n + rs.length * 16 + 22, 6)}
      <text x="0" y={y0 + 10} class="reach">{reach}</text>
      {#each runs as r, i}
        {@const y = y0 + 22 + i * 16}
        <text x="132" y={y + 4} text-anchor="end" class="run" class:measured={r.run === "measured"}>{r.run}</text>
        <line x1={X(r.centroid_d - r.spread_d)} x2={X(r.centroid_d + r.spread_d)} y1={y} y2={y} class:measured={r.run === "measured"} />
        <circle cx={X(r.centroid_d)} cy={y} r="3.2" class:measured={r.run === "measured"} />
        <path d={`M${X(r.peak_d)},${y - 5}v10`} class="peak" />
        <text x="530" y={y + 4} text-anchor="end" class="num">{r.shape_rmse_per_d === null ? "" : r.shape_rmse_per_d.toFixed(3)}</text>
      {/each}
    {/each}
  </svg>
  <p class="sub">{t("review_dye_key")}</p>
{/if}

<style>
  .cat { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 1.4rem 2rem; }
  article { border-top: 2px solid var(--page-ink); padding-top: 0.5rem; font-size: 0.84rem; line-height: 1.45; }
  h3 { font-size: 0.98rem; margin: 0 0 0.15rem; font-weight: 650; }
  article p { margin: 0 0 0.35rem; }
  .kind { color: var(--page-ink-muted); }
  .data { color: var(--page-ink-muted); font-size: 0.78rem; overflow-wrap: anywhere; }
  a { color: var(--page-link); }
  h3.dye { margin-top: 2rem; }
  .sub { margin: 0 0 0.8rem; font-size: 0.84rem; color: var(--page-ink-muted); max-width: 72ch; }
  .dyechart { display: block; max-width: 100%; height: auto; font-size: 10px; font-variant-numeric: tabular-nums; }
  .reach { font-weight: 650; fill: var(--page-ink); font-size: 11px; }
  .run { fill: var(--page-ink-muted); }
  .run.measured { fill: var(--page-ink); font-weight: 600; }
  line { stroke: #6fb3bb; stroke-width: 3; stroke-linecap: round; }
  line.measured { stroke: var(--page-ink); }
  circle { fill: #1f6a73; }
  circle.measured { fill: var(--page-ink); }
  .peak { stroke: #c2501f; stroke-width: 1.4; }
  .num { fill: var(--page-ink-muted); }
</style>
