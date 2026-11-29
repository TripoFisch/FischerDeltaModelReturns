<script lang="ts">
  // Past interventions run with and without (tools/validation/experiments,
  // fdmr_runner.experiment): for each station, the measured monthly means
  // against the model as it was and as it would have been without the action.
  import { t } from "../site";
  import type { Experiment, ExpStation as Station } from "./data";

  let { experiments }: { experiments: Experiment[] } = $props();

  const W = 170, H = 92, L = 6, R = 6, T = 8, B = 16;
  const MONTHS = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"];
  function chart(s: Station, e: Experiment) {
    const m = s.monthly ?? {};
    const months = [...new Set(Object.values(m).flatMap((o) => Object.keys(o)))].sort();
    const vals = Object.values(m).flatMap((o) => Object.values(o)).filter((v): v is number => typeof v === "number");
    if (!months.length || !vals.length) return null;
    const lo = Math.min(...vals), hi = Math.max(...vals);
    const x = (i: number) => L + (months.length === 1 ? 0.5 : i / (months.length - 1)) * (W - L - R);
    const y = (v: number) => T + (1 - (v - lo) / (hi - lo || 1)) * (H - T - B);
    const line = (key: string) => {
      const o = m[key] ?? {};
      let d = "", pen = false;
      months.forEach((mo, i) => {
        const v = o[mo];
        if (typeof v !== "number") { pen = false; return; }
        d += `${pen ? "L" : "M"}${x(i).toFixed(1)},${y(v).toFixed(1)}`;
        pen = true;
      });
      return d;
    };
    // The months the action was in place, shaded.
    const a = e.in_place[0].slice(0, 7), b = e.in_place[1].slice(0, 7);
    const ia = months.findIndex((mo) => mo >= a), ib = months.reduce((last, mo, i) => (mo <= b ? i : last), -1);
    return {
      months, lo, hi,
      measured: line("measured"), built: line(e.as_built), without: line(e.without),
      band: ia >= 0 && ib >= ia ? [x(ia) - 4, x(ib) + 4] : null,
      x,
    };
  }
  const n0 = (v: number) => (Math.abs(v) >= 100 ? Math.round(v).toLocaleString("en-US") : v.toPrecision(3));
  const unit = (u: string) => (u === "uS/cm" ? "µS/cm" : u === "m3/s" ? "m³/s" : u);
</script>

{#each experiments as e (e.name)}
  {@const built = e.scenarios.find((s) => s.name === e.as_built)}
  {@const without = e.scenarios.find((s) => s.name === e.without)}
  <article class="exp">
    <header>
      <h3>{e.title}</h3>
      <p class="what">{e.what.split(". ")[0]}.</p>
      <p class="meta">
        {t("review_exp_in_place", { from: e.in_place[0], to: e.in_place[1] })}.
        {#each e.runs as r}
          <span class="run">{t("review_exp_run", { label: e.scenarios.find((s) => s.name === r.scenario)?.label ?? r.scenario, code: r.model_version?.code?.slice(0, 7) ?? "?", min: Math.round(r.seconds / 60) })}</span>
        {/each}
      </p>
    </header>
    <div class="key">
      <span><i class="measured"></i>{t("review_exp_measured")}</span>
      <span><i class="built"></i>{built?.label}</span>
      <span><i class="without"></i>{without?.label}</span>
      <span><i class="band"></i>{t("review_exp_band")}</span>
    </div>
    <div class="grid">
      {#each e.stations as s (s.station + s.quantity)}
        {@const c = chart(s, e)}
        {@const ip = s.scenarios[e.as_built]?.in_place}
        {@const wo = s.scenarios[e.without]?.in_place}
        <figure class:closer={s.closer === e.as_built}>
          <figcaption><b>{s.place}</b> <span>{s.station}, {s.quantity}, {unit(s.unit)}</span></figcaption>
          {#if c}
            <svg viewBox={`0 0 ${W} ${H}`} width={W} height={H} role="img" aria-label={`${s.place}: monthly means`}>
              {#if c.band}<rect x={c.band[0]} y={T - 4} width={c.band[1] - c.band[0]} height={H - T - B + 8} class="band" />{/if}
              <path d={c.without} class="without" />
              <path d={c.built} class="built" />
              <path d={c.measured} class="measured" />
              {#each c.months as mo, i}
                <text x={c.x(i)} y={H - 4} text-anchor="middle" class="tick">{MONTHS[+mo.slice(5, 7) - 1]}</text>
              {/each}
            </svg>
          {/if}
          {#if ip?.measures && wo?.measures}
            <p class="nums">
              {t("review_exp_rmse", { built: n0(ip.measures.rmse), without: n0(wo.measures.rmse) })}
              {#if s.effect}<br />{t("review_exp_effect", { mean: n0(s.effect.mean), unit: unit(s.unit) })}{/if}
            </p>
          {/if}
        </figure>
      {/each}
    </div>
  </article>
{/each}

<style>
  .exp { margin: 0 0 2.5rem; }
  h3 { font-size: 1.1rem; margin: 0 0 0.2rem; font-weight: 650; }
  .what { margin: 0 0 0.3rem; max-width: 72ch; }
  .meta { margin: 0; color: var(--page-ink-muted); font-size: 0.82rem; max-width: 80ch; }
  .meta .run { margin-left: 0.4em; }
  .key { display: flex; flex-wrap: wrap; gap: 0.3rem 1.2rem; margin: 0.8rem 0 0.6rem; font-size: 0.82rem; }
  .key i { display: inline-block; width: 16px; height: 0; border-top: 2px solid; margin-right: 6px; vertical-align: 3px; }
  .key i.measured { border-color: var(--page-ink); }
  .key i.built { border-color: #1f6a73; }
  .key i.without { border-color: #c2501f; border-top-style: dashed; }
  .key i.band { height: 10px; border: 0; background: var(--dolphin-100); vertical-align: -1px; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(176px, 1fr)); gap: 1rem 0.8rem; }
  figure { margin: 0; }
  figcaption { font-size: 0.8rem; line-height: 1.3; min-height: 2.6em; }
  figcaption span { color: var(--page-ink-muted); }
  svg { display: block; max-width: 100%; height: auto; }
  path { fill: none; stroke-linejoin: round; }
  path.measured { stroke: var(--page-ink); stroke-width: 2; }
  path.built { stroke: #1f6a73; stroke-width: 1.6; }
  path.without { stroke: #c2501f; stroke-width: 1.4; stroke-dasharray: 4 3; }
  rect.band { fill: var(--dolphin-100); }
  .tick { font-size: 8.5px; fill: var(--page-ink-muted); }
  .nums { margin: 0.2rem 0 0; font-size: 0.76rem; color: var(--page-ink-muted); font-variant-numeric: tabular-nums; }
</style>
