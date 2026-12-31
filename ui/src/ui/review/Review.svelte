<script lang="ts">
  // The review page (#131): how this region's model did. Each night the
  // runner scores every day's forecast of every later day at every check
  // point (validation/forecasts.json); this draws them as a matrix of issue
  // day by target day, by lead day, and point by point, beside the
  // experiments run with and without past interventions and the region's
  // other checks. Display only: every number is the runner's.
  import { onMount, tick } from "svelte";
  import { data, json, own, page, region, regionLink, settleRegion, t, type ModelVersion } from "../site";
  import {
    byLead, cells, colour, dayAxis, isSkill, legendStops, MEASURES, rows, span, stationSeries, versionsSeen,
    type Cell, type Experiment, type Forecasts, type Measure, type Point, type RegionChecks, type Row, type SeriesFile,
  } from "./data";
  import { tidalRegions, validTidal, type TidalReport } from "./tidal";
  import pkg from "../../../package.json";
  import Scorecard from "./Scorecard.svelte";
  import { measuredRows, regionScore, type ScoreFile, type RunChecks } from "./scorecard";
  import Matrix from "./Matrix.svelte";
  import LeadCurve from "./LeadCurve.svelte";
  import Experiments from "./Experiments.svelte";
  import Checks from "./Checks.svelte";
  import Emulator, { type EmulatorSkill } from "./Emulator.svelte";
  import Series from "./Series.svelte";
  import Version from "../Version.svelte";
  import { solverOnly, mapFolder, forecastKind, kindVersion, type Versions } from "../versions";
  import { regionWord } from "../regionText";

  let tidal = $state<TidalReport | null>(null);
  let forecasts = $state<Forecasts | null>(null);
  let all = $state<Row[]>([]);
  const release = pkg.version;
  let scores = $state<ScoreFile | null>(null);
  let selected = $state("");
  const card = $derived(regionScore(scores, selected, release));
  let index = $state<RunChecks & { cycle?: string; model_version?: ModelVersion; release?: string; versions?: Versions } | null>(null);
  let experiments = $state<Experiment[]>([]);
  let checks = $state<RegionChecks | null>(null);
  let emulator = $state<EmulatorSkill | null>(null);
  let regions = $state<[string, string][]>([]);
  let loaded = $state(false);

  let kind = $state("live");
  let quantity = $state<string | null>(null);
  let measure = $state<Measure>("rmse");
  let point = $state<number | null>(null);
  let target = $state<string | null>(null);
  let hovered = $state<Cell | null>(null);
  // Each station hour by hour (validation/series.json, #146): read when a station is first picked.
  let seriesFile = $state<SeriesFile | null | "loading" | "none">(null);
  let issue = $state<string | null>(null);

  // A turbidity gauge scored as sediment is "ssc (from turbidity_ntu)": one quantity, ssc.
  // Keep sections without a holdout out of independent station medians.
  const quantityOf = (p: Point) => p.role === "section" && p.parameter === "water_level_cm"
    ? "section_level_cm" : p.role === "regional" && p.parameter === "hourly_change_cm"
    ? "regional_change_cm" : p.parameter.replace(/ \(from .*\)$/, "");
  const UNITS: Record<string, string> = { water_level_cm: "cm", section_level_cm: "cm", hourly_change_cm: "cm", regional_change_cm: "cm", discharge: "m³/s", water_temperature: "°C", specific_conductance: "µS/cm", salinity: "psu", ssc: "mg/L" };
  const tidalNames: Record<string, string> = { water_level_cm: "Water level", section_level_cm: "Water level · no independent holdout", hourly_change_cm: "Hourly water level change", regional_change_cm: "Hourly change outside the strait" };
  const qName = (q: string) => tidalNames[q] ?? (t(`reading_${q}`) !== `reading_${q}` ? t(`reading_${q}`) : q === "ssc" ? t("review_ssc") : q);

  function scorecardFile() {
    return json<ScoreFile>("/sturgeon/scorecards/" + release + ".json");
  }

  onMount(async () => {
    // The region first (from the address or the path), then only its own files.
    const blocks = await json<{ regions: Record<string, { name: string }> }>(own("blocks.json"));
    settleRegion(Object.keys(blocks?.regions ?? {}));
    selected = region;
    const [f, ix, exps, val, emu, file, tidalFile] = await Promise.all([
      json<Forecasts>(data("validation/forecasts.json")),
      json<{ cycle: string; model_version: ModelVersion; release?: string; versions?: Versions }>(data(`${mapFolder(selected)}/index.json`)),
      json<{ experiments: { name: string }[] }>(data("experiments/index.json")),
      json<{ regions: Record<string, RegionChecks> }>(own("validation.json")),
      json<EmulatorSkill>(data("validation/emulator.json")),
      scorecardFile(),
      tidalRegions.has(selected) ? json<TidalReport>(data("validation/tidal-forecasts.json")) : null,
    ]);
    emulator = emu && Array.isArray(emu.groups) && emu.stations ? emu : null;
    scores = file;
    tidal = validTidal(tidalFile, selected) ? tidalFile : null;
    forecasts = f && f.region === selected && Array.isArray(f.points) && Array.isArray(f.rows) &&
      Array.isArray(f.columns) && Number.isFinite(f.generated) ? f : null;
    all = forecasts ? measuredRows(forecasts, rows(forecasts)) : [];
    index = ix;
    checks = val?.regions[region] ?? null;
    regions = Object.entries(blocks?.regions ?? {}).map(([id, r]) => [id, r.name]);
    // Show published forecasts first. A longer replay archive is a separate test.
    const daysOf = (k: string) => new Set(all.filter((r) => r.kind === k).map((r) => r.issue_day)).size;
    const preferred = forecastKind(selected);
    kind = daysOf(preferred) ? preferred : daysOf("live") ? "live" : daysOf("tidal") ? "tidal" : ([...new Set(all.map((r) => r.kind))].sort((a,b) => daysOf(b) - daysOf(a))[0] ?? "live");
    const qs = quantities(kind);
    quantity = qs[0]?.[0] ?? null;
    loaded = true;
    if (exps?.experiments?.length) {
      const got = await Promise.all(exps.experiments.map((e) => json<Experiment>(data(`experiments/${e.name}.json`))));
      experiments = got.filter((e): e is Experiment => !!e && Array.isArray(e.stations));
    }
    // An address ending #experiments (the old experiments.html sends its links here, #154):
    // the section is drawn only now, so the browser could not scroll to it on load.
    if (location.hash === "#experiments") { await tick(); document.getElementById("experiments")?.scrollIntoView(); }
  });

  /** The quantities scored for this kind of cycle, with how many points each. */
  function quantities(k: string): [string, number][] {
    const n = new Map<string, Set<number>>();
    for (const r of all) if (r.kind === k) {
      const q = quantityOf(forecasts!.points[r.point]);
      (n.get(q) ?? n.set(q, new Set()).get(q)!).add(r.point);
    }
    return [...n].map(([q, s]) => [q, s.size] as [string, number]).sort((a, b) => b[1] - a[1]);
  }
  const qList = $derived(forecasts ? quantities(kind) : []);
  const kinds = $derived([...new Set(all.map((r) => r.kind))].sort().reverse());
  const scope = $derived(all.filter((r) => r.kind === kind && quantity !== null && quantityOf(forecasts!.points[r.point]) === quantity));
  const hasSource = $derived(scope.some((r) => typeof r.skill_vs_source === "number"));
  const hasPersistence = $derived(scope.some((r) => typeof r.skill_vs_persistence === "number"));
  const pointsHere = $derived([...new Set(scope.map((r) => r.point))]);
  const shown = $derived(point === null ? scope : scope.filter((r) => r.point === point));
  const days = $derived(dayAxis(scope));
  const sp = $derived(span(scope, measure));
  const grid = $derived(cells(shown, measure));
  const lead = $derived(byLead(shown, measure));
  const perPoint = $derived(new Map(pointsHere.map((p) => [p, byLead(scope.filter((r) => r.point === p), measure)])));
  const overall = $derived(new Map(pointsHere.map((p) => {
    const ls = perPoint.get(p)!;
    const vs = ls.map((l) => l.value).filter((v): v is number => v !== null);
    return [p, vs.length ? vs.reduce((a, b) => a + b, 0) / vs.length : null];
  })));
  const ranked = $derived([...pointsHere].sort((a, b) => {
    const x = overall.get(a), y = overall.get(b);
    if (x == null || y == null) return Number(x == null) - Number(y == null);
    return isSkill(measure) ? y - x : Math.abs(x) - Math.abs(y);
  }));
  function choose(k: string, q: string | null) {
    kind = k;
    quantity = q;
    point = target = hovered = issue = null;
    measure = "rmse";
  }
  const lastTarget = $derived(days.length ? days[days.length - 1] : null);
  const chosenTarget = $derived(target && days.includes(target) ? target : lastTarget);
  const column = $derived(
    [...grid.values()].filter((c) => c.target === chosenTarget).sort((a, b) => a.lead - b.lead),
  );
  const versions = $derived(forecasts ? versionsSeen(forecasts, kind) : []);
  const unit = $derived(quantity ? UNITS[quantity] ?? "" : "");
  const leadDomain = $derived<[number, number]>(isSkill(measure) ? [-1, 1] : sp);
  // A true minus sign: it reads as one at small sizes, where a hyphen does not.
  const fmt = (v: number | null, d = 2) => (v === null ? "–" : (Math.abs(v) >= 100 ? Math.round(v).toLocaleString("en-US") : v.toFixed(d)).replace(/^-/, "−"));
  /** A kind of forecast as the buttons name it: a model version's live forecasts by its name, where the region publishes several (#172). */
  function kindLabel(k: string): string {
    if (k === "tidal") return "Published tidal forecasts";
    if (solverOnly(selected) && (k === "live" || k === "live:ours")) return k === "live" ? "Shared reaches + DSM2 Delta" : "Sturgeon Delta";
    const v = index?.versions && index.versions.list.length > 1 ? kindVersion(index.versions, k) : null;
    if (v) return t("review_kind_version", { name: v.name });
    return k.startsWith("live:") ? t("review_kind_version", { name: k.slice(5) }) : t(`review_kind_${k}`);
  }
  const short = (v: ModelVersion | undefined) => (v ? `${v.code.slice(0, 7)} / ${v.region.slice(0, 7)} / ${v.calibration.slice(0, 7)}` : "?");
  const measureText = (m: Measure) => t(`review_measure_${m}`);
  const valueText = (v: number | null) => (v === null ? "–" : isSkill(measure) ? fmt(v) : `${fmt(v)} ${unit}`);

  function comparisonText(cell: Cell) {
    if (cell.value === null) return t("review_no_comparison");
    if (cell.model_rmse === null) return t("review_partial_pairs", { n: cell.pairs });
    if (cell.baseline_rmse === null)
      return t("review_model_only", { model: fmt(cell.model_rmse), unit });
    return t("review_cell_rmse", {
      model: fmt(cell.model_rmse), base: fmt(cell.baseline_rmse), unit,
      comparison: t(measure === "skill_vs_source" ? "review_bar_source" : "review_bar_persistence"),
    });
  }

  function pick(p: number | null) {
    point = point === p ? null : p;
    hovered = null;
    if (kind !== "tidal" && point !== null && seriesFile === null) {
      seriesFile = "loading";
      json<SeriesFile>(data("validation/series.json")).then((f) => (seriesFile = f && Array.isArray(f.points) ? f : "none"));
    }
  }
  const hourly = $derived(point !== null && forecasts && typeof seriesFile === "object" && seriesFile ? stationSeries(seriesFile, forecasts.points[point]) : null);
  // The forecast drawn: the one pointed at in the matrix, else the one picked, else the day before the chosen day's.
  const issueShown = $derived.by(() => {
    const have = new Set(hourly?.forecasts.filter((f) => f.kind === kind).map((f) => f.issue_day) ?? []);
    if (hovered && have.has(hovered.issue)) return hovered.issue;
    if (issue && have.has(issue)) return issue;
    const before = column.filter((c) => c.lead >= 1 && have.has(c.issue));
    return before[0]?.issue ?? [...have].sort().pop() ?? null;
  });
  function spark(p: number): string {
    const ls = perPoint.get(p) ?? [];
    const max = Math.max(1, ...ls.map((l) => l.lead));
    let d = "", pen = false;
    for (const l of ls) {
      if (l.value === null) { pen = false; continue; }
      const [lo, hi] = leadDomain;
      const y = 2 + (1 - (Math.max(lo, Math.min(hi, l.value)) - lo) / (hi - lo || 1)) * 18;
      d += `${pen ? "L" : "M"}${(2 + (l.lead / max) * 76).toFixed(1)},${y.toFixed(1)}`;
      pen = true;
    }
    return d;
  }
  const zeroY = $derived(2 + (1 - (0 - leadDomain[0]) / (leadDomain[1] - leadDomain[0] || 1)) * 18);
</script>

<div class="shell">
  <nav class="top">
    <a href="/sturgeon/">{t("sturgeon_nav")}</a>
    <a class="home" href={page("")}>{t("editor_to_map")}</a>
    <span class="here">{t("review_nav")}</span>
    <a href={page("editor/")}>{t("editor_nav")}</a>
    <a href={page("help/")}>{t("help_title")}</a>
    <a href="/sturgeon/lab-notebook/">{t("notebook_nav")}</a>
    <a href="https://tripofisch.com/privacy/" rel="privacy-policy" title={t("privacy_about")}>{t("privacy_nav")}</a>
    <span class="regions">
      {#each regions as [id, name]}
        {@const item = regionScore(scores, id, release)}
        <a href={item && location.pathname.startsWith("/sturgeon/") ? "/sturgeon/" + encodeURIComponent(item.slug) + "/validation/?region=" + encodeURIComponent(id) : regionLink(id)} class:on={id === selected} title={name}>{item?.name ?? name.split(",")[0]}</a>
      {/each}
    </span>
  </nav>

  {#if !loaded}
    <p class="note">{t("review_loading")}</p>
  {:else}
    <header class="lede">
      <div class="score-links"><span>Forecast results · Viewer {release}</span>
        <a href="/sturgeon/#section-bakeoff-release">Compare all nine regions →</a>
      </div>
      <h1>{card?.name ?? regions.find(([id]) => id === selected)?.[1] ?? selected}</h1>
    </header>
    <Scorecard region={selected} {release} {card} run={index} {tidal} {forecasts} rows={all} />
  {/if}

  {#if loaded && forecasts && all.length}
  <details class="history">
    <summary>Explore the daily scores by station and forecast date</summary>
    {#if kind === "tidal"}
      <p>Each square compares forecasts published on one UTC date with readings on another or the same date. For each reading we take the latest eligible forecast from that issue day, up to 48 hours ahead. A two-day date difference can be less than 48 hours. Blank squares have no matched readings.</p>
      <p class="note">These gauges have no verified last-reading baseline in the tidal archive. Boundary gauges help drive the model. Regional proxies measure nearby water. Gauge sections without an independent holdout appear separately from independent stations.</p>
    {:else}
      <p>{t("review_intro")}</p>
    {/if}
    {#if solverOnly(selected)}
      <p class="note">Sturgeon Delta shows only the Delta gauges. Choose “Shared reaches + DSM2 Delta” for the rivers,
        Bay and coast, which both runs share. Only its Delta values come from DSM2.
        Use the <a href="/sturgeon/#model-comparisons">paired comparison</a> to see which Delta forecast was closer.</p>
    {:else if index?.versions && index.versions.list.length > 1}
      <p class="note">{t("review_versions_note", { own: [...new Set(index.versions.list.flatMap((v) => v.own))].map((r) => regionWord(region, `reach_${r}`) ?? r).join(", ") })}</p>
    {/if}
    <section class="controls" aria-label={t("review_controls")}>
      <div class="seg" role="radiogroup" aria-label={t("review_kind")}>
        <span>{t("review_kind")}</span>
        {#each kinds as k}<button class:on={kind === k} role="radio" aria-checked={kind === k} onclick={() => { choose(k,quantities(k)[0]?.[0] ?? null); }}>{kindLabel(k)}</button>{/each}
      </div>
      <div class="seg" role="radiogroup" aria-label={t("review_quantity")}>
        <span>{t("review_quantity")}</span>
        {#each qList as [q, n]}<button class:on={quantity === q} role="radio" aria-checked={quantity === q} onclick={() => { choose(kind,q); }}>{qName(q)} <small>{n}</small></button>{/each}
      </div>
      <div class="seg" role="radiogroup" aria-label={t("review_measure")}>
        <span>{t("review_measure")}</span>
        {#each MEASURES.filter((m) => (m !== "skill_vs_source" || hasSource) && (m !== "skill_vs_persistence" || hasPersistence)) as m}<button class:on={measure === m} role="radio" aria-checked={measure === m} onclick={() => (measure = m)}>{measureText(m)}</button>{/each}
      </div>
    </section>

    {#if !scope.length}
      <p class="note">{kindLabel(kind)} · {t("review_missing_kind")}</p>
    {:else}
    <section class="main">
      <div class="matrixcol">
        <h2>{point === null ? t("review_all_points", { n: pointsHere.length, q: qName(quantity ?? "") }) : forecasts.points[point].name}</h2>
        <p class="sub">{point === null ? t("review_all_points_sub") : t("review_point_sub", { reach: forecasts.points[point].reach, site: forecasts.points[point].site, source: forecasts.points[point].source })}
          {#if point !== null}<button class="link" onclick={() => pick(null)}>{t("review_back_all")}</button>{/if}</p>
        <Matrix {days} size={Math.max(14, Math.min(46, Math.floor(560 / Math.max(1, days.length))))} cells={grid} {measure} span={sp} target={chosenTarget} {hovered} label={t("review_matrix_label")}
          onpick={(d) => (target = d)} onhover={(c) => (hovered = c)} />
        <div class="legend">
          {#each legendStops(measure, sp) as [v, c]}<span><i style:background={c}></i>{isSkill(measure) ? fmt(v, 1) : fmt(v)}</span>{/each}
          <em>{t(`review_legend_${measure}`, { unit })}</em>
        </div>
        <p class="readout" aria-live="polite">
          {#if hovered}
            {t("review_cell", { issue: hovered.issue, target: hovered.target, lead: hovered.lead })}:
            <b>{measureText(measure)} {valueText(hovered.value)}</b>;
            {#if kind === "tidal"}{hovered.pairs} matched pairs{:else}{comparisonText(hovered)}{/if}
            {#if hovered.points > 1}{t("review_cell_median", { n: hovered.points })}{/if}
          {:else}
            {t("review_hover")}
          {/if}
        </p>
      </div>

      <div class="side">
        <h2>{t("review_column", { day: chosenTarget ?? "" })}</h2>
        <p class="sub">{t("review_column_sub")}</p>
        <ol class="column">
          {#each column as c (c.issue)}
            <li class:sel={point !== null && issueShown === c.issue}>
              <button class="row" disabled={point === null || kind === "tidal"} onclick={() => (issue = c.issue)}
                title={point === null || kind === "tidal" ? undefined : t("review_series_show", { day: c.issue })}>
              <span class="lead">{c.lead === 0 ? t("review_same_day") : c.lead === 1 ? t("review_day_ahead") : t("review_days_ahead", { n: c.lead })}</span>
              <i style:background={colour(c.value, measure, sp)}></i>
              <span class="v">{valueText(c.value)}</span>
              {#if kind === "tidal"}<span>{c.pairs} pairs</span>
              {:else if c.model_rmse === null || c.baseline_rmse === null}
                <span title={comparisonText(c)}>{c.pairs ? c.pairs + " pairs" : "–"}</span>
              {:else}
              <span class="bars" title={comparisonText(c)}>
                <b style:width={`${Math.min(100, ((c.model_rmse ?? 0) / Math.max(c.model_rmse ?? 0, c.baseline_rmse ?? 0, 1e-9)) * 100)}%`}></b>
                <s style:width={`${Math.min(100, ((c.baseline_rmse ?? 0) / Math.max(c.model_rmse ?? 0, c.baseline_rmse ?? 0, 1e-9)) * 100)}%`}></s>
              </span>
              {/if}
              </button>
            </li>
          {:else}
            <li class="note">{t("review_column_none")}</li>
          {/each}
        </ol>
        {#if kind !== "tidal"}<p class="sub barkey"><b></b> {t("review_bar_model")} <s></s> {t(measure === "skill_vs_source" ? "review_bar_source" : "review_bar_persistence")}</p>{/if}

        <h2>{t("review_by_lead")}</h2>
        <LeadCurve
          yLabel={measureText(measure) + (isSkill(measure) ? "" : ` (${unit})`)}
          domain={leadDomain}
          zero={measure === "rmse" ? null : 0}
          series={[
            ...pointsHere.filter((p) => p !== point).map((p) => ({ id: String(p), values: (perPoint.get(p) ?? []).map((l) => [l.lead, l.value] as [number, number | null]) })),
            { id: "this", strong: true, values: lead.map((l) => [l.lead, l.value] as [number, number | null]) },
          ]}
        />
        <p class="sub">{point === null ? t("review_lead_sub_all") : t("review_lead_sub_point")}</p>
      </div>
    </section>

    {#if point !== null && kind !== "tidal"}
      <section class="hourly">
        <h2>{t("review_series_title", { name: forecasts.points[point].name })}</h2>
        <p class="sub wide">{t("review_series_sub")}</p>
        {#if seriesFile === "loading"}
          <p class="note">{t("review_series_loading")}</p>
        {:else if !hourly}
          <p class="note">{t("review_series_none")}</p>
        {:else}
          <Series series={hourly} {kind} issue={issueShown} target={chosenTarget} {unit} onissue={(d) => (issue = d)} />
        {/if}
      </section>
    {/if}

    <section class="points">
      <h2>{t("review_points", { q: qName(quantity ?? "") })}</h2>
      <p class="sub">{t("review_points_sub")}</p>
      <ul>
        {#each ranked as p (p)}
          {@const pt = forecasts.points[p]}
          <li>
            <button class:on={point === p} onclick={() => pick(p)} aria-pressed={point === p}>
              <svg viewBox="0 0 80 22" width="80" height="22" aria-hidden="true">
                <line x1="2" x2="78" y1={zeroY} y2={zeroY} class="z" />
                <path d={spark(p)} />
              </svg>
              <i style:background={colour(overall.get(p) ?? null, measure, sp)}></i>
              <span class="name">{pt.name}</span>
              <span class="where">{pt.reach}, {pt.site}</span>
              <span class="v">{valueText(overall.get(p) ?? null)}</span>
            </button>
          </li>
        {/each}
      </ul>
    </section>
    {/if}
  </details>
  {/if}

  {#if loaded && index?.model_version}
    <details class="build">
      <summary>Technical details about the run</summary>
      <p class="version">
        {#if index.release}<Version release={index.release} /> ·{/if}
        {t("review_version_now", { cycle: index.cycle ?? "", v: short(index.model_version) })}
      </p>
      {#if versions.length}
        <p>These identifiers track changes to the code, region and settings. Several can belong to one release.</p>
        {#each versions as v}<div class="version">{short(v.v)} · {v.from} to {v.to}</div>{/each}
      {/if}
    </details>
  {/if}

  {#if experiments.length}
    <section class="exps" id="experiments">
      <h2 class="big">{t("review_experiments")}</h2>
      <p class="sub wide">{t("review_experiments_sub")}</p>
      <Experiments {experiments} />
    </section>
  {/if}

  {#if emulator}
    <section class="emulator" id="emulator">
      <h2 class="big">{t("review_emulator")}</h2>
      <p class="sub wide">{t("review_emulator_sub")}</p>
      <Emulator skill={emulator} />
    </section>
  {/if}

  {#if checks}
    <section class="checks">
      <h2 class="big">{t("review_checks")}</h2>
      <p class="sub wide">{t("review_checks_sub")}</p>
      <Checks {checks} />
    </section>
  {/if}
</div>

<style>
  :global(body) { margin: 0; font-family: system-ui, sans-serif; color: var(--page-ink); background: var(--page-ground); }
  .shell { max-width: 1180px; margin: 0 auto; padding: 0 1.5rem 4rem; }
  .top { display: flex; flex-wrap: wrap; gap: 0.4rem 1.2rem; align-items: baseline; padding: 0.9rem 0; border-bottom: 1px solid var(--page-line); font-size: 0.9rem; }
  .top a { color: var(--page-link); text-decoration: none; }
  .top a:hover { text-decoration: underline; }
  .home { font-weight: 700; }
  .here { font-weight: 600; }
  .regions { display: flex; flex-wrap:wrap; gap:.45rem .9rem; width:100%; font-size:.83rem; }
  .score-links { display:flex; gap:.8rem; flex-wrap:wrap; margin-bottom:.8rem; color:var(--page-ink-muted); }
  .score-links a { color:var(--page-link); }
  details.build, details.history { border-block-start:1px solid var(--page-line); padding:.95rem 0; }
  details.build { margin-top:1rem; }
  summary { cursor:pointer; font-weight:600; color:var(--page-link); }
  .history > p,.build > p { font-size:.92rem; line-height:1.5; max-width:92ch; }
  @media(max-width:650px){.shell{padding:0 .9rem 3rem} .lede{padding-top:1rem}}
  .regions a.on { color: var(--page-ink); font-weight: 600; border-bottom: 2px solid var(--phosphor-gridline); }
  .lede { padding: 2.2rem 0 1.2rem; }
  h1 { font-size: clamp(1.8rem, 3.4vw, 2.6rem); line-height: 1.1; margin: 0 0 0.8rem; font-weight: 700; letter-spacing: -0.01em; }
  .version { font-size: 0.85rem; color: var(--page-ink-muted); }
  h2 { font-size: 1rem; margin: 0 0 0.2rem; font-weight: 650; }
  h2.big { font-size: 1.45rem; margin-top: 3rem; }
  .sub { margin: 0 0 0.8rem; font-size: 0.84rem; color: var(--page-ink-muted); max-width: 62ch; line-height: 1.45; }
  .sub.wide { max-width: 72ch; }
  .note { color: var(--page-ink-muted); }
  .controls { display: flex; flex-wrap: wrap; gap: 0.6rem 1.6rem; padding: 0.8rem 0 1.4rem; }
  .seg { display: flex; flex-wrap: wrap; align-items: center; gap: 0.3rem; font-size: 0.85rem; }
  .seg > span { color: var(--page-ink-muted); margin-right: 0.3rem; }
  .seg button { font: inherit; border: 1px solid var(--page-line); background: transparent; color: var(--page-ink); padding: 0.28rem 0.7rem; border-radius: 999px; cursor: pointer; }
  .seg button.on { background: var(--page-ink); color: var(--page-ground); border-color: var(--page-ink); }
  .seg button small { opacity: 0.65; margin-left: 0.15rem; }
  button:focus-visible, a:focus-visible { outline: 2px solid var(--oscilloscope-deep); outline-offset: 2px; }
  .main { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); gap: 2.4rem; align-items: start; }
  .legend { display: flex; flex-wrap: wrap; align-items: center; gap: 0.2rem 0.7rem; font-size: 0.78rem; margin: 0.5rem 0 0.3rem; font-variant-numeric: tabular-nums; }
  .legend i { display: inline-block; width: 14px; height: 10px; border-radius: 2px; margin-right: 4px; vertical-align: -1px; }
  .legend em { font-style: normal; color: var(--page-ink-muted); }
  .readout { min-height: 2.8em; font-size: 0.85rem; line-height: 1.4; margin: 0.3rem 0 0; }
  .link { font: inherit; background: none; border: 0; color: var(--page-link); cursor: pointer; padding: 0 0 0 0.4rem; text-decoration: underline; }
  ol.column { list-style: none; padding: 0; margin: 0 0 0.5rem; font-size: 0.84rem; font-variant-numeric: tabular-nums; }
  ol.column li { border-bottom: 1px solid var(--dolphin-100); }
  ol.column .row { width: 100%; display: grid; grid-template-columns: 7.5em 14px 6.5em 1fr; gap: 0.5rem; align-items: center; padding: 0.18rem 0.2rem; font: inherit; color: inherit; text-align: left; background: transparent; border: 0; }
  ol.column .row:not(:disabled) { cursor: pointer; }
  ol.column .row:not(:disabled):hover { background: var(--dolphin-100); }
  ol.column li.sel .row { background: var(--page-mark); box-shadow: inset 3px 0 0 #1f6a73; }
  .hourly { margin-top: 2.2rem; }
  ol.column i { width: 14px; height: 14px; border-radius: 2px; }
  .bars { display: grid; gap: 2px; }
  .bars b, .barkey b { display: block; height: 4px; background: var(--page-ink); border-radius: 2px; }
  .bars s, .barkey s { display: block; height: 4px; background: var(--dolphin-300); border-radius: 2px; text-decoration: none; }
  .barkey b, .barkey s { display: inline-block; width: 18px; vertical-align: middle; margin: 0 0.2rem 0 0.6rem; }
  .barkey b { margin-left: 0; }
  .side h2:not(:first-child) { margin-top: 1.6rem; }
  .points { margin-top: 2.4rem; }
  .points ul { list-style: none; padding: 0; margin: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 0 1.6rem; }
  .points button { width: 100%; display: grid; grid-template-columns: 80px 12px 1fr auto; grid-template-rows: auto auto; column-gap: 0.6rem; align-items: center; text-align: left; font: inherit; font-size: 0.84rem; background: transparent; border: 0; border-bottom: 1px solid var(--dolphin-100); padding: 0.35rem 0.2rem; cursor: pointer; color: var(--page-ink); }
  .points button:hover { background: var(--dolphin-100); }
  .points button.on { background: var(--page-mark); }
  .points svg { grid-row: span 2; }
  .points svg path { fill: none; stroke: var(--page-ink); stroke-width: 1.4; }
  .points svg .z { stroke: var(--dolphin-300); stroke-dasharray: 2 2; }
  .points i { grid-row: span 2; width: 12px; height: 12px; border-radius: 2px; }
  .points .name { font-weight: 550; }
  .points .where { grid-column: 3; color: var(--page-ink-muted); font-size: 0.76rem; }
  .points .v { grid-row: span 2; grid-column: 4; font-variant-numeric: tabular-nums; }
  @media (max-width: 860px) {
    .main { grid-template-columns: 1fr; }
    .regions { margin-left: 0; }
  }
</style>
