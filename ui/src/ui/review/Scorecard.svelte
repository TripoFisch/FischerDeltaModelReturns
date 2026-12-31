<script lang="ts">
  import ForecastDays from "./ForecastDays.svelte";
  import { forecastKind } from "../versions";
  import { cm, levelChecks, nextDay, type RegionScore, type RunChecks } from "./scorecard";
  import RegionReport from "./RegionReport.svelte";
  import GaugeOutlook from "./GaugeOutlook.svelte";
  import TidalScores from "./TidalScores.svelte";
  import { descriptions, tidalRegions, type TidalReport } from "./tidal";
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
  const known: Record<string,[string,string]> = {
    discharge: ["River flow","m³/s"], specific_conductance: ["Electrical conductivity","µS/cm"],
    "ssc (from turbidity_fnu)": ["Sediment estimated from cloudiness (FNU)","mg/L"],
    "ssc (from turbidity_ntu)": ["Sediment estimated from cloudiness (NTU)","mg/L"],
    salinity: ["Salt content","psu"], water_temperature: ["Water temperature","°C"],
  };
  const day = (epoch: number) => new Date(epoch*1000).toLocaleDateString("en-GB",{day:"numeric",month:"short",year:"numeric",timeZone:"UTC"});
  const seriesName = (p: string) => known[p]?.[0] ?? p.replaceAll("_"," ");
</script>

<section class="result" aria-label="Forecast comparisons">
  <h2>How close were the forecasts to measurements?</h2>
  {#if region === "sf-bay-delta"}
    <p><a href="/sturgeon/#model-comparisons"><strong>Compare Sturgeon with DSM2 in the Delta</strong></a>
      · Both forecasts face the same readings at the same times.
      <a href="/sturgeon/#days-delta">See all 14 days by Delta gauge</a>.</p>
    <p><a href="/sturgeon/#days-bay-delta"><strong>Check the whole watershed against measurements</strong></a>
      · See the rivers, Delta, Bay and ocean. DSM2 covers only the Delta comparison.</p>
  {:else if card}
    <p><a href={"/sturgeon/#days-"+card.slug}><strong>See this region’s errors by day and gauge</strong></a>
      · Follow published forecasts from day 1 through day 14 wherever readings are available.</p>
  {:else}
    <p><a href="/sturgeon/#forecast-regions">See measurements and forecast errors for all nine regions</a>.</p>
  {/if}
  <p class="muted">Each forecast belongs to the model in use when it was issued.
    The viewer version can be newer. Smaller errors are better. N/A means there is no matching test.</p>
</section>

{#if card}
  <details>
    <summary>Earlier checks from the Sturgeon {release} release</summary>
    <p class="muted">These dated tests cover earlier forecasts and replays. The links above go to the latest scored periods.</p>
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
    </div>
    {/if}
    <ForecastDays {region} slug={card.slug} />
  </details>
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

{#if !tidalRegions.has(region) || descriptions[region]?.sectionDatum || days.length}
<section class="recent">
  <h2>How did forecasts for the next day do?</h2>
  {#if !forecasts}
    <p>The daily score file could not be loaded. The regional comparison is available above.</p>
  {:else if days.length}
    <p class="muted">{forecasts.window_days} days ending {day(forecasts.generated)} UTC · Archived forecasts from the versions in use at the time.</p>
    <p>We compare each station’s forecast for the next calendar day with its readings. The simple alternative assumes the last reading stays the same. This is a separate test from beating another model.</p>
    {#if region === "sf-bay-delta"}<p>This table covers Sturgeon’s Delta gauges only. The daily archive below also includes the shared rivers, Bay and coast. For DSM2, see the <a href="/sturgeon/#model-comparisons">matched Delta forecasts</a>.</p>{/if}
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
    {#if levels.length}<p>The seven-day water level replay above is a separate check from the published forecasts.</p>{/if}
  {:else}
    <p>There are no completed next-day comparisons for the default live forecast. Other available periods and historical replays appear below.</p>
  {/if}
</section>
{/if}

<style>
  .questions{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}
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
  td:first-child,th:first-child{text-align:left}
  .gauge{display:block;color:var(--page-ink-muted);font-size:.92em;margin-top:.22rem}
  .gauges{margin:.22rem 0 0;font-size:.94em;max-width:26rem;overflow-wrap:anywhere}
  a{color:var(--page-link)}
  @media(max-width:860px){.questions{grid-template-columns:1fr;gap:.6rem}}
  @media(max-width:580px){th,td{padding:.41rem .28rem;overflow-wrap:anywhere}table{table-layout:fixed;font-size:.78rem}th:first-child{width:30%}}
</style>
