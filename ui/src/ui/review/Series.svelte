<script lang="ts">
  // One station hour by hour (#146): what was measured, one issue day's
  // forecast of the hours after it, persistence (the reading when it was
  // made, held) and the source model's own forecast where the reach has one;
  // the other days' forecasts faint behind. Display only: every number is
  // the runner's (validation/series.json).
  import { t } from "../site";
  import type { Sample, StationSeries } from "./data";

  interface Props {
    series: StationSeries;
    /** The forecasts of this kind of cycle (live or hindcast). */
    kind: string;
    /** The issue day drawn strong, and the target day shaded (from the matrix). */
    issue: string | null;
    target: string | null;
    unit: string;
    onissue: (day: string) => void;
  }
  let { series, kind, issue, target, unit, onissue }: Props = $props();

  const DAY = 86_400;
  const H = 260, L = 48, R = 12, T = 14, B = 30;
  let width = $state(900);
  let whole = $state(false);
  let at = $state<number | null>(null);

  const ours = $derived(series.forecasts.filter((f) => f.kind === kind));
  const chosen = $derived(ours.find((f) => f.issue_day === issue) ?? ours[ours.length - 1] ?? null);
  const chosenIndex = $derived(chosen ? ours.indexOf(chosen) : -1);
  const last = (vs: Sample[]) => vs[vs.length - 1]?.[0] ?? 0;
  const t0 = $derived(series.measured[0]?.[0] ?? 0);
  const t1 = $derived(last(series.measured));
  // This forecast: from a day before it was made to its last hour scored; or the whole window.
  const domain = $derived<[number, number]>(
    whole || !chosen ? [t0, t1] : [Math.max(t0, chosen.cycle - DAY), Math.min(t1, Math.max(chosen.cycle + DAY, last(chosen.values)))],
  );
  const inside = (vs: Sample[]) => vs.filter(([tt, v]) => v !== null && tt >= domain[0] && tt <= domain[1]).map(([, v]) => v as number);
  const yDomain = $derived.by<[number, number]>(() => {
    const vs = [...inside(series.measured), ...(chosen ? [...inside(chosen.values), ...inside(chosen.source ?? [])] : [])];
    if (chosen?.persistence != null) vs.push(chosen.persistence);
    if (!vs.length) return [0, 1];
    let lo = Math.min(...vs), hi = Math.max(...vs);
    const pad = (hi - lo || Math.abs(hi) * 0.1 || 1) * 0.08;
    return [lo - pad, hi + pad];
  });
  const x = (tt: number) => L + ((tt - domain[0]) / (domain[1] - domain[0] || 1)) * (width - L - R);
  const y = (v: number) => T + (1 - (v - yDomain[0]) / (yDomain[1] - yDomain[0] || 1)) * (H - T - B);

  /** A line through the samples, broken where there is none or more than `gap` seconds between. */
  function path(vs: Sample[], gap = 3 * 3600): string {
    let d = "", prev: number | null = null;
    for (const [tt, v] of vs) {
      if (v === null || tt < domain[0] - gap || tt > domain[1] + gap) { prev = null; continue; }
      d += `${prev !== null && tt - prev <= gap ? "L" : "M"}${x(tt).toFixed(1)},${y(v).toFixed(1)}`;
      prev = tt;
    }
    return d;
  }
  // Beyond two days ahead the forecast is kept six-hourly: joined across those steps.
  const fpath = (vs: Sample[]) => path(vs, 6 * 3600 + 60);

  const day = (tt: number) => new Date(tt * 1000).toISOString().slice(0, 10);
  const span = $derived(domain[1] - domain[0]);
  const xTicks = $derived.by(() => {
    const every = span > 20 * DAY ? 5 : span > 8 * DAY ? 2 : 1;
    const out: number[] = [];
    for (let tt = Math.ceil(domain[0] / DAY) * DAY; tt <= domain[1]; tt += DAY) if (Math.round(tt / DAY) % every === 0) out.push(tt);
    return out;
  });
  // Round values about four apart: steps of 1, 2 or 5 times a power of ten.
  const yStep = $derived.by(() => {
    const raw = (yDomain[1] - yDomain[0]) / 4, e = Math.floor(Math.log10(raw));
    return [1, 2, 5, 10].map((m) => m * 10 ** e).find((s) => s >= raw)!;
  });
  const yTicks = $derived.by(() => {
    const out: number[] = [];
    for (let v = Math.ceil(yDomain[0] / yStep) * yStep; v <= yDomain[1]; v += yStep) out.push(v);
    return out;
  });
  const label = (tt: number) => new Date(tt * 1000).toLocaleDateString("en-US", { month: "short", day: "numeric", timeZone: "UTC" });
  // As many decimals as the values were kept to; a true minus sign.
  const decimals = $derived(Math.max(0, Math.min(4, -Math.floor(Math.log10(series.q) + 1e-9))));
  const fmt = (v: number | null, d = decimals) => (v === null ? "–" : v.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d }).replace(/^-/, "−"));
  const targetBand = $derived(target ? Date.parse(`${target}T00:00Z`) / 1000 : null);

  /** The value of a series nearest a time, if one is within `within` seconds. */
  function near(vs: Sample[] | null, tt: number, within: number): number | null {
    if (!vs) return null;
    let best: Sample | null = null;
    for (const s of vs) if (s[1] !== null && Math.abs(s[0] - tt) <= within && (!best || Math.abs(s[0] - tt) < Math.abs(best[0] - tt))) best = s;
    return best ? best[1] : null;
  }
  const readout = $derived.by(() => {
    if (at === null) return null;
    const ahead = chosen && at >= chosen.cycle ? at - chosen.cycle : null;
    const within = ahead !== null && ahead >= 2 * DAY ? 3 * 3600 : 1800;
    return {
      when: `${label(at)} ${new Date(at * 1000).toISOString().slice(11, 16)} UTC`,
      measured: near(series.measured, at, 1800),
      forecast: ahead !== null ? near(chosen!.values, at, within) : null,
      source: ahead !== null ? near(chosen!.source, at, within) : null,
      persistence: ahead !== null && ahead <= last(chosen!.values) - chosen!.cycle ? chosen!.persistence : null,
      ahead,
    };
  });
  function move(e: PointerEvent) {
    const r = (e.currentTarget as SVGElement).getBoundingClientRect();
    const px = ((e.clientX - r.left) / r.width) * width;
    if (px < L || px > width - R) { at = null; return; }
    at = Math.round((domain[0] + ((px - L) / (width - L - R)) * (domain[1] - domain[0])) / 3600) * 3600;
  }
  const step = (k: number) => { const f = ours[chosenIndex + k]; if (f) onissue(f.issue_day); };
  const aheadText = (s: number) => (s < 2 * DAY ? t("review_series_hours_ahead", { n: Math.round(s / 3600) }) : t("review_series_days_ahead", { n: (s / DAY).toFixed(1) }));
</script>

<div class="series">
  <div class="bar">
    <div class="pick">
      <button onclick={() => step(-1)} disabled={chosenIndex <= 0} aria-label={t("review_series_earlier")}>‹</button>
      <label>
        <span>{t("review_series_made")}</span>
        <select value={chosen?.issue_day ?? ""} onchange={(e) => onissue((e.currentTarget as HTMLSelectElement).value)}>
          {#each ours as f (f.issue_day)}<option value={f.issue_day}>{f.issue_day}</option>{/each}
        </select>
      </label>
      <button onclick={() => step(1)} disabled={chosenIndex < 0 || chosenIndex >= ours.length - 1} aria-label={t("review_series_later")}>›</button>
    </div>
    <div class="seg" role="radiogroup" aria-label={t("review_series_span")}>
      <button class:on={!whole} role="radio" aria-checked={!whole} onclick={() => (whole = false)}>{t("review_series_this")}</button>
      <button class:on={whole} role="radio" aria-checked={whole} onclick={() => (whole = true)}>{t("review_series_all", { n: Math.round((t1 - t0) / DAY) })}</button>
    </div>
  </div>

  <div class="plot" bind:clientWidth={width}>
    <svg viewBox={`0 0 ${width} ${H}`} width={width} height={H} role="img" aria-label={t("review_series_label")}
      onpointermove={move} onpointerleave={() => (at = null)}>
      <defs><clipPath id="series-clip"><rect x={L} y={T - 4} width={width - L - R} height={H - T - B + 8} /></clipPath></defs>
      {#if targetBand !== null && targetBand + DAY > domain[0] && targetBand < domain[1]}
        <rect x={x(Math.max(domain[0], targetBand))} y={T} width={x(Math.min(domain[1], targetBand + DAY)) - x(Math.max(domain[0], targetBand))} height={H - T - B} class="target" />
      {/if}
      {#each yTicks as v}
        <line x1={L} x2={width - R} y1={y(v)} y2={y(v)} class="grid" />
        <text x={L - 6} y={y(v) + 3} text-anchor="end" class="tick">{fmt(v, Math.max(0, -Math.floor(Math.log10(yStep) + 1e-9)))}</text>
      {/each}
      {#each xTicks as tt}
        <line x1={x(tt)} x2={x(tt)} y1={T} y2={H - B} class="grid" />
        <text x={x(tt)} y={H - B + 14} text-anchor="middle" class="tick">{label(tt)}</text>
      {/each}
      <text x={4} y={T - 3} class="axis">{unit}</text>
      <text x={width - R} y={H - 3} text-anchor="end" class="axis">UTC</text>
      <g clip-path="url(#series-clip)">
        {#each ours as f (f.issue_day)}
          {#if f !== chosen}<path d={fpath(f.values)} class="other" />{/if}
        {/each}
        <path d={path(series.measured)} class="measured" />
        {#if chosen}
          {#if chosen.persistence !== null}
            <line x1={x(chosen.cycle)} x2={x(last(chosen.values))} y1={y(chosen.persistence)} y2={y(chosen.persistence)} class="persist" />
          {/if}
          {#if chosen.source}<path d={fpath(chosen.source)} class="source" />{/if}
          <path d={fpath(chosen.values)} class="forecast" />
          <line x1={x(chosen.cycle)} x2={x(chosen.cycle)} y1={T} y2={H - B} class="made" />
        {/if}
        {#if at !== null}<line x1={x(at)} x2={x(at)} y1={T} y2={H - B} class="cursor" />{/if}
      </g>
      {#if chosen && x(chosen.cycle) >= L && x(chosen.cycle) <= width - R}
        <text x={x(chosen.cycle) + 4} y={T + 9} class="axis">{t("review_series_made_at", { when: new Date(chosen.cycle * 1000).toISOString().slice(11, 16) })}</text>
      {/if}
    </svg>
  </div>

  <div class="key" aria-hidden="true">
    <span><i></i>{t("review_series_measured")}</span>
    <span><i class="k-forecast"></i>{t("review_series_forecast", { day: chosen?.issue_day ?? "" })}</span>
    <span><i class="k-persist"></i>{t("review_series_key_persistence")}</span>
    {#if chosen?.source}<span><i class="k-source"></i>{t("review_series_key_source")}</span>{/if}
    <span><i class="k-other"></i>{t("review_series_others")}</span>
  </div>
  <p class="readout" aria-live="polite">
    {#if readout}
      <b>{readout.when}</b>{#if readout.ahead !== null}, {aheadText(readout.ahead)}{/if}:
      {t("review_series_measured_short")} {fmt(readout.measured)};
      {t("review_series_forecast_short")} {fmt(readout.forecast)}{#if readout.persistence !== null}; {t("review_series_persistence")} {fmt(readout.persistence)}{/if}{#if chosen?.source}; {t("review_series_source")} {fmt(readout.source)}{/if} {unit}
    {:else}
      {t("review_series_hover")}
    {/if}
  </p>
</div>

<style>
  .series { margin-top: 0.4rem; }
  .bar { display: flex; flex-wrap: wrap; gap: 0.6rem 1.4rem; align-items: center; margin-bottom: 0.5rem; font-size: 0.85rem; }
  .pick { display: flex; align-items: center; gap: 0.35rem; }
  .pick label { display: flex; align-items: center; gap: 0.4rem; color: var(--page-ink-muted); }
  .pick select { font: inherit; color: var(--page-ink); background: var(--page-ground); border: 1px solid var(--page-line); border-radius: 4px; padding: 0.2rem 0.35rem; font-variant-numeric: tabular-nums; }
  .pick button { font: inherit; width: 1.8rem; height: 1.8rem; border: 1px solid var(--page-line); background: transparent; color: var(--page-ink); border-radius: 4px; cursor: pointer; line-height: 1; }
  .pick button:disabled { opacity: 0.35; cursor: default; }
  .seg { display: flex; gap: 0.3rem; }
  .seg button { font: inherit; border: 1px solid var(--page-line); background: transparent; color: var(--page-ink); padding: 0.22rem 0.65rem; border-radius: 999px; cursor: pointer; }
  .seg button.on { background: var(--page-ink); color: var(--page-ground); border-color: var(--page-ink); }
  button:focus-visible, select:focus-visible { outline: 2px solid var(--oscilloscope-deep); outline-offset: 2px; }
  .plot { width: 100%; }
  svg { display: block; width: 100%; height: auto; font-variant-numeric: tabular-nums; touch-action: pan-y; }
  .grid { stroke: var(--dolphin-200); stroke-width: 0.6; }
  .tick { font-size: 10px; fill: var(--page-ink-muted); }
  .axis { font-size: 10px; fill: var(--page-ink-muted); }
  .target { fill: var(--page-mark); opacity: 0.55; }
  .other { fill: none; stroke: var(--dolphin-300); stroke-width: 0.8; opacity: 0.7; }
  .measured { fill: none; stroke: var(--page-ink); stroke-width: 1.5; }
  .forecast { fill: none; stroke: #1f6a73; stroke-width: 2.2; }
  .source { fill: none; stroke: #9a5a2c; stroke-width: 1.6; stroke-dasharray: 5 3; }
  .persist { stroke: var(--page-ink-muted); stroke-width: 1.2; stroke-dasharray: 2 3; }
  .made { stroke: #1f6a73; stroke-width: 1; stroke-dasharray: 1 2; }
  .cursor { stroke: var(--page-ink); stroke-width: 0.6; opacity: 0.5; }
  .key { display: flex; flex-wrap: wrap; gap: 0.2rem 1rem; font-size: 0.78rem; color: var(--page-ink-muted); margin: 0.3rem 0 0.2rem; }
  .key i { display: inline-block; width: 18px; height: 0; vertical-align: middle; margin-right: 5px; border-top: 2px solid var(--page-ink); }
  .key .k-forecast { border-top: 3px solid #1f6a73; }
  .key .k-persist { border-top: 2px dotted var(--page-ink-muted); }
  .key .k-source { border-top: 2px dashed #9a5a2c; }
  .key .k-other { border-top: 1px solid var(--dolphin-300); }
  .readout { min-height: 2.8em; font-size: 0.85rem; line-height: 1.4; margin: 0.3rem 0 0; font-variant-numeric: tabular-nums; }
</style>
