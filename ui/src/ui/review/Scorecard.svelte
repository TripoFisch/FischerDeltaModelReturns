<script lang="ts">
  import { forecastKind } from "../versions";
  import { cm, levelChecks, nextDay, type RegionScore, type RunChecks } from "./scorecard";
  import RegionReport from "./RegionReport.svelte";
  import GaugeOutlook from "./GaugeOutlook.svelte";
  import TidalScores from "./TidalScores.svelte";
  import { tidalRegions, type TidalReport } from "./tidal";
  import type { Forecasts, Row } from "./data";

  interface Props {
    region: string;
    release: string;
    card: RegionScore | null;
    run: RunChecks | null;
    tidal: TidalReport | null;
    forecasts: Forecasts | null;
    rows: Row[];
  }
  let { region, release, card, run, forecasts, tidal, rows }: Props = $props();
  const levels = $derived(levelChecks(run,region));
  const checks = $derived(levels.filter(r=>!r.input));
  const median = $derived(checks.length ? (checks[Math.floor(checks.length/2)].error +
    checks[Math.floor((checks.length-1)/2)].error)/2 : null);
  const rivals = $derived(checks.filter(r=>r.comparison !== null));
  const days = $derived(forecasts ? nextDay(forecasts,rows,run,forecastKind(region)) : []);
  const primary = $derived(card?.history[0]);
  const known: Record<string,[string,string]> = {
    discharge: ["River flow","m³/s"], specific_conductance: ["Electrical conductivity","µS/cm"],
    "ssc (from turbidity_fnu)": ["Sediment estimated from cloudiness (FNU)","mg/L"],
    "ssc (from turbidity_ntu)": ["Sediment estimated from cloudiness (NTU)","mg/L"],
    salinity: ["Salt content","psu"], water_temperature: ["Water temperature","°C"],
  };
  const day = (epoch: number) => new Date(epoch*1000).toLocaleDateString("en-GB",{day:"numeric",month:"short",year:"numeric",timeZone:"UTC"});
  const seriesName = (p: string) => known[p]?.[0] ?? p.replaceAll("_"," ");
</script>

{#if card}
  <section class="result" aria-label="Release scorecard">
    {#if card.report}
      <RegionReport report={card.report} />
    {:else}
    <div class="questions">
      <div>
        <h2>How close to measurements?</h2>
        <strong>{card.headline}</strong>
        <p>{card.observed}</p>
      </div>
      <div>
        <h2>Did we beat another model?</h2>
        <strong>{card.rival}</strong>
        <p>{card.comparison}</p>
      </div>
      <div>
        <h2>Did Sturgeon improve?</h2>
        {#if primary}
          <strong>{primary.steps[0].value} → {primary.steps[1].value}</strong>
          <p>{card.change} · {primary.steps[1].delta}</p>
          <p>{primary.steps[0].name} → {primary.steps[1].name}</p>
        {:else}
          <strong>N/A</strong>
          <p>{card.change}</p>
        {/if}
      </div>
    </div>
    {/if}
    <details class="history-report">
      <summary>Errors by version, earlier trials and sources</summary>
      <p>{card.context}</p>
      <p>{card.limit}</p>
      {#if card.history.length}
        <p>Compare steps within each test. Percentages show the change in error from the previous step. A trial is an experiment.</p>
        {#each card.history as history}
          <table>
            <caption>{history.title}</caption>
            <thead><tr><th>Version or trial</th><th>Error</th><th>Change</th></tr></thead>
            <tbody>
              {#each history.steps as step}
                <tr><td>{step.name}</td><td>{step.value}</td><td>{step.delta || "Starting point"}</td></tr>
              {/each}
            </tbody>
          </table>
        {/each}
      {/if}
      <p class="sources">{#each card.links as [name, url]}{#if url.startsWith("https://")}<a href={url}>{name} ↗</a>{/if}{/each}</p>
    </details>
    <p class="muted">Sturgeon {release} · Smaller errors are better. N/A means we lack a fair comparison. The dated report and the rolling results below may cover different periods.</p>
  </section>
{:else}
  <p class="muted">The release summary is unavailable here. <a href="/sturgeon/#section-bakeoff-release">See all nine model scorecards</a>.</p>
{/if}

{#if region === "sf-bay-delta"}
  <section>
    <h2>What changed in the Delta?</h2>
    <p>Across ten December replays, Sturgeon came closer than DSM2 on 30 of 31 salt records.
      The number of wins by more than 5% rose from 16 to 18. We won 13 of 14 comparisons
      away from starting gauges. DSM2 still edged us at Port Chicago.</p>
    <p>Holding the last reading beat Sturgeon on 17 of 24 complete records.
      At Old River’s Highway 4 gauge, our conductivity error fell from 95 to 78 µS/cm.
      At nearby Bacon Island, which supplies no starting readings, it fell from 108 to 99.
      Holding steady scored 15 and 20 respectively. Smaller errors are better.</p>
    <p>From December 15 to 25, both models predicted 20 spells of upstream flow
      at Sutter Slough. The gauge recorded none. We kept the existing flow calculation.</p>
    <p>These replays compare root mean square errors 6 to 119 hours ahead for salt.
      The forecasts above keep their original scores.
      <a href="/sturgeon/#delta-salt-replay">See the gauges and the comparison with DSM2</a>.</p>
  </section>
{/if}

{#if region === "puget-sound"}
  <GaugeOutlook forecast={run?.reaches?.find(r => r.id === "tidal")?.gauge_forecast} />
{/if}

{#if tidalRegions.has(region)}
  <TidalScores report={tidal} />
{/if}

{#if levels.length}
  <section class="recent">
    <h2>How closely did the map follow water levels?</h2>
    <p class="muted">Past seven days of the model run · {run?.cycle?.slice(0,4)}-{run?.cycle?.slice(4,6)}-{run?.cycle?.slice(6,8)} UTC</p>
    {#if median !== null}
      <p><strong>{cm(median)}</strong> {checks.length===1 ? "of water level error at " + checks[0].name + "." :
        "median water level error across " + checks.length + " gauges."}
        This replay uses measured conditions. It cannot tell us how accurate a forecast was in advance.</p>
    {:else}
      <p><strong>N/A for an independent check.</strong> The only available water levels also drive the simulation.</p>
    {/if}
    {#if levels.length > checks.length}
      <p>Stations marked “input” help set the water level in the model. We leave them out of the accuracy score.</p>
    {/if}
    {#if region === "puget-sound"}<p>The three-hour gauge forecast above adds a local correction. This check is for the map without that correction.</p>{/if}
    {#if checks.length > 1}
      <p>Largest error at {checks[0].name} ({cm(checks[0].error)}). Smallest at {checks[checks.length-1].name} ({cm(checks[checks.length-1].error)}).</p>
    {/if}
    <details open={levels.length <= 4}>
      <summary>Water levels by station</summary>
      <p class="muted">Error includes any steady offset. The last column shows how high or low the model ran on average.</p>
      <table>
        <thead><tr><th>Gauge</th><th>Readings</th><th>Error</th><th>Offset</th></tr></thead>
        <tbody>
          {#each levels as s}
            <tr><td>{s.name}{s.input ? " (input)" : ""}</td><td>{s.count.toLocaleString("en-US")}</td><td>{cm(s.error)}</td><td>{s.offset && s.offset>0 ? "+" : ""}{cm(s.offset)}</td></tr>
          {/each}
        </tbody>
      </table>
    </details>
    {#if rivals.length}
      <details open>
        <summary>How the tide compared with NOAA’s SSCOFS model</summary>
        <p class="muted">Both models use the same gauge times below. Removing the average level isolates the rise and fall of the tide. This changes the error measure.</p>
        <table>
          <thead><tr><th>Gauge</th><th>Pairs</th><th>Sturgeon</th><th>NOAA</th></tr></thead>
          <tbody>{#each rivals as s}{#if s.comparison}
            <tr><td>{s.name}</td><td>{s.comparison.readings.toLocaleString("en-US")}</td><td>{cm(s.comparison.ours_rmse_tide_m)}</td><td>{cm(s.comparison.rmse_tide_m)}</td></tr>
          {/if}{/each}</tbody>
        </table>
      </details>
    {/if}
  </section>
{/if}

{#if !tidalRegions.has(region) || days.length}
<section class="recent">
  <h2>How did forecasts for the next day do?</h2>
  {#if !forecasts}
    <p>The daily score file could not be loaded. The release checks above are separate.</p>
  {:else if days.length}
    <p class="muted">{forecasts.window_days} days ending {day(forecasts.generated)} UTC · Archived forecasts from the versions in use at the time.</p>
    <p>We compare each station’s forecast for the next calendar day with its readings. The simple alternative assumes the last reading stays the same. This is a separate test from beating another model.</p>
    {#if region === "sf-bay-delta"}<p>These are Sturgeon forecasts. Use the matched comparisons above to judge Sturgeon against DSM2 in the Delta.</p>{/if}
    <table class="forecast">
      <thead><tr><th>Measurement</th><th>Coverage</th><th>Median error</th><th>Better than no change</th></tr></thead>
      <tbody>
        {#each days as row}
          <tr>
            <td>
              {seriesName(row.parameter)}
              {#if row.stations <= 2}
                {#each row.names as name}<span class="gauge">{name}</span>{/each}
              {:else}
                <details class="gauges">
                  <summary>Which stations?</summary>
                  {#each row.names as name}<span class="gauge">{name}</span>{/each}
                </details>
              {/if}
            </td>
            <td>{row.stations} {row.stations===1?"station":"stations"} · {row.days} {row.days===1?"day":"days"}</td>
            <td>{row.error.toLocaleString("en-US",{maximumSignificantDigits:3})} {known[row.parameter]?.[1] ?? ""}</td>
            <td>{row.compared ? row.wins.toLocaleString("en-US")+" of "+row.compared.toLocaleString("en-US") : "N/A"}{row.ties ? " ("+row.ties+" tied)" : ""}</td>
          </tr>
        {/each}
      </tbody>
    </table>
    {#if days.some(row => row.heldFlow)}
      <p>The current run holds the last measured flow steady at the river gauges listed here. That can produce ties with the no-change forecast. Earlier runs may have used different settings.</p>
    {/if}
    <p class="muted">Each comparison covers one station on one day. We count wins only on matching readings. We use the model’s UTC dates. Some older runs lack a verified publication time, so “next day” does not guarantee 24 hours of advance notice. Daily and map errors use root mean square error, which gives larger misses more weight.</p>
  {:else if !rows.length && forecasts.rows.length && forecasts.points.some(p=>p.source==="ispra" && p.parameter==="discharge")}
    <p><strong>N/A · No measured river flow.</strong> This archive estimates past flow from rainfall. Comparing forecasts with those estimates would not tell us how close they were to a gauge.</p>
  {:else if !rows.length}
    <p><strong>N/A · No daily forecast pairs.</strong> The {forecasts.window_days}-day archive ending {day(forecasts.generated)} UTC has no matching forecasts and station readings for this region. A missing comparison is neither a win nor a loss.</p>
    {#if levels.length}<p>The tidal gauges above feed a separate seven-day check. The daily archive does not include those water levels.</p>{/if}
  {:else}
    <p>There are no completed next-day comparisons for the default live forecast. Other available periods and historical replays appear below.</p>
  {/if}
</section>
{/if}

<style>
  .questions{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1rem}
  .questions div{background:white;border:1px solid var(--page-line);border-top:3px solid #287052;padding:1.1rem;border-radius:8px}
  h2{font-size:1.24rem;line-height:1.25;margin:0 0 .45rem}
  .questions h2{font-size:.94rem;font-weight:600}
  .questions strong{display:block;color:#1b573e;font-size:1.22rem;line-height:1.25;margin:.65rem 0 .4rem}
  p{max-width:92ch;line-height:1.52;margin:.45rem 0;font-size:.95rem}
  .muted{color:var(--page-ink-muted);font-size:.85rem}
  .recent{padding:1.35rem 0 .75rem;border-top:1px solid var(--page-line);margin-top:1rem}
  details{margin:.9rem 0}
  summary{font-weight:600;cursor:pointer;color:var(--page-link)}
  table{background:white;border-collapse:collapse;width:100%;font-size:.9rem;line-height:1.45;margin:.75rem 0;font-variant-numeric:tabular-nums}
  th,td{border-bottom:1px solid var(--page-line);padding:.52rem .85rem;text-align:right}
  th{background:#e0ece8;color:#1a4036;font-weight:600}
  caption,td:first-child,th:first-child{text-align:left}
  caption{font-weight:600;margin:.5rem 0}
  .gauge{display:block;color:var(--page-ink-muted);font-size:.92em;margin-top:.22rem}
  .gauges{margin:.22rem 0 0;font-size:.94em;max-width:26rem;overflow-wrap:anywhere}
  .sources{display:flex;gap:.7rem;flex-wrap:wrap}
  a{color:var(--page-link)}
  @media(max-width:860px){.questions{grid-template-columns:1fr;gap:.6rem}}
  @media(max-width:580px){th,td{padding:.41rem .28rem;overflow-wrap:anywhere}table{table-layout:fixed;font-size:.78rem}th:first-child{width:30%}}
</style>
