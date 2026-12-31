<script lang="ts">
  import { descriptions, gaugeGap, gaugeRole, type Lead, type TidalReport } from "./tidal";
  let { report }: { report: TidalReport | null } = $props();
  let selected = $state<Lead | null>(null);
  const choices: [Lead, string][] = [
    ["short", "Under 6 hours"], ["medium", "6 to 24 hours"], ["long", "24 to 48 hours"], ["next_day", "Next day"],
  ];
  const hasRecovery = $derived(report?.stations.some(s => s.scores.recovered));
  const lead = $derived(selected ?? (hasRecovery && !report?.stations.some(s => s.scores.short) ? "recovered" : "short"));
  const flow = $derived(report?.stations[0].measure === "flow");
  const unit = $derived(flow ? "m³/s" : "cm");
  const formatter = new Intl.DateTimeFormat("en-GB", {day:"numeric",month:"short",hour:"2-digit",minute:"2-digit",timeZone:"UTC"});
  const date = (t: number) => formatter.format(t*1000);
  const day = (t: number) => new Date(t * 1000).toISOString().slice(0, 10);
  const span = (a: number, b: number) => a === b ? date(a) : date(a) + " – " + date(b);
  const days = $derived((report?.stations ?? []).flatMap(s =>
    (s.scores[lead]?.daily ?? []).map(d => ({ station: s, ...d }))
  ).sort((a,b) => b.day - a.day));
  const amount = (x: number) => x.toLocaleString("en-US",{maximumFractionDigits:flow ? 0 : 2});
</script>

<section class="tidal" aria-label="Published tidal forecasts">
  <h2>How close were tidal forecasts in the first 48 hours?</h2>
  <p>This view checks readings up to 48 hours after publication.
    The <a href="/sturgeon/#section-bakeoff-release">full scorecard</a> follows forecasts for up to 14 days where readings and forecasts overlap.</p>
  {#if !report}
    <p>The tidal forecast report is unavailable. The replay and river scores are separate checks.</p>
  {:else}
    <p class="muted">Last {report.window_days} days · Updated {date(report.generated)} UTC · {descriptions[report.region].provider}</p>
    <p>{descriptions[report.region].text}</p>
    {#if descriptions[report.region].sectionDatum}
      <p>Each section forecast needs a publication receipt and a later reading at the forecast time.</p>
    {/if}
    {#each report.stations as station}
      {@const gap = gaugeGap(station, report.generated)}
      {#if gap}<p class="notice">{gap}</p>{/if}
    {/each}

    <div class="choices" role="group" aria-label="How far ahead">
      {#each choices as [key, title]}
        <button aria-pressed={lead === key} onclick={()=>selected=key}>{title}</button>
      {/each}
      {#if hasRecovery}
        <button aria-pressed={lead === "recovered"} onclick={()=>selected="recovered"}>Recovered forecast</button>
      {/if}
    </div>
    {#if lead === "recovered"}
      <p class="notice">An earlier forecast saved values every 14 minutes under a 15-minute label. We reconstructed the times from its solver records and estimated the values between samples. This check covers the first six hours and stays separate from the corrected forecasts.</p>
    {:else if lead === "next_day"}
      <p>Only completed UTC days count. The forecast had to be public on the previous calendar day.</p>
    {/if}
    {#if days.length}
      <details>
        <summary>Daily errors by gauge · Days with readings {new Set(days.map(d => d.day)).size}</summary>
        <p>Each row groups readings by the day they were measured in UTC. Smaller errors are better. A positive bias means the forecast was too high. Partial days touch the edge of the scoring window. Missing hours never count as matches.</p>
        <div class="scroll">
          <table aria-label="Daily forecast errors">
            <thead><tr><th>Measured day</th><th>Gauge and role</th><th>Forecasts issued (UTC)</th><th>Readings (UTC)</th><th>Pairs</th><th>Error ({unit})</th><th>Bias ({unit})</th></tr></thead>
            <tbody>
              {#each days as d}
                <tr>
                  <td>{day(d.day)}{d.partial ? " · partial" : ""}</td>
                  <td>{d.station.name}<br/><span>{gaugeRole(d.station)}{d.station.measure === "change" ? " · hourly change" : ""}</span></td>
                  <td>{span(d.first_issue, d.last_issue)}</td><td>{span(d.first_target, d.last_target)}</td>
                  <td>{d.n}</td><td>{amount(d.rmse)}</td><td>{amount(d.bias)}</td>
                </tr>
              {/each}
            </tbody>
          </table>
        </div>
      </details>
    {:else if lead !== "recovered" && report.stations.some(s => s.scores[lead])}
      <p class="muted">This saved report has totals only. Daily errors need the original forecasts and matching readings.</p>
    {/if}
    {#if report.stations.some(s => s.scores[lead])}
      <div class="scroll">
        <table>
          <thead><tr><th>Gauge</th><th>Published by<br/>UTC</th><th>Reading time<br/>UTC</th><th>Forecast<br/>{unit}</th><th>Measured<br/>{unit}</th><th>Pairs</th><th>Error<br/>{unit}</th></tr></thead>
          <tbody>
            {#each report.stations as station}
              {@const score = station.scores[lead]}
              <tr>
                <th scope="row">{station.name}<span>{gaugeRole(station)}</span></th>
                {#if score}
                  <td>{date(score.latest.published)}</td><td>{date(score.latest.target)}</td>
                  <td>{amount(score.latest.forecast)}</td><td>{amount(score.latest.reading)}</td>
                  <td>{score.n.toLocaleString("en-US")}</td><td><strong>{amount(score.rmse)}</strong></td>
                {:else}
                  <td class="missing" colspan="6">N/A · No matching readings for this gauge and lead</td>
                {/if}
              </tr>
            {/each}
          </tbody>
        </table>
      </div>
      <p class="muted">Forecast and measured values show the latest pair at each gauge. Error uses all pairs in this time range. A few readings cannot establish long-term accuracy.</p>
      <details class="versions">
        <summary>Forecast errors by model version</summary>
        <p class="muted">These are the versions that actually issued the forecasts. Each row covers its own dates. Conditions change, so lower error alone cannot prove a newer version is better.</p>
        <div class="scroll">
          <table>
            <thead><tr><th>Gauge</th><th>Version</th><th>First reading</th><th>Last reading</th><th>Pairs</th><th>Error ({unit})</th></tr></thead>
            <tbody>
              {#each report.stations as station}
                {#each station.scores[lead]?.versions ?? [] as v}
                  <tr>
                    <th scope="row">{station.name}<span>{gaugeRole(station)}</span></th>
                    <td>{v.version.release ?? "Unknown"}<span>{[v.version.code,v.version.region,v.version.calibration].map(id=>id?.slice(0,7)).join(" / ")}</span></td>
                    <td>{date(v.first)}</td><td>{date(v.last)}</td><td>{v.n.toLocaleString("en-US")}</td><td>{amount(v.rmse)}</td>
                  </tr>
                {/each}
              {/each}
            </tbody>
          </table>
        </div>
        <p class="muted">The three identifiers under a version track its code, regional settings and calibration. All times are UTC.</p>
      </details>
    {:else}
      <p class="notice">N/A · {lead === "next_day" ? "No complete next-day comparison yet." : "No matching readings yet for this forecast range."} Results appear as readings arrive.</p>
      <details>
        <summary>Gauges awaiting matches · {report.stations.length}</summary>
        <ul>{#each report.stations as station}<li>{station.name} · {gaugeRole(station)}</li>{/each}</ul>
      </details>
    {/if}
    <details>
      <summary>How do we count a forecast?</summary>
      <p>We save the forecast when it goes public. Each reading must come later. If several forecasts qualify for the same time, we take the latest one in that range. The next-day view can include some of the same readings.</p>
      <p>We square each difference, take the average and then take the square root. This gives larger misses extra weight. A perfect match would score zero.</p>
    </details>
  {/if}
</section>

<style>
  section{padding:1.35rem 0 .75rem;border-top:1px solid var(--page-line);margin-top:1rem}
  h2{font-size:1.24rem;margin:0 0 .45rem}
  p{max-width:94ch;line-height:1.52;margin:.45rem 0;font-size:.95rem}
  .muted,span{color:var(--page-ink-muted);font-size:.85rem}
  .notice{background:#fff7e7;border-left:3px solid #a26313;padding:.6rem .8rem}
  .choices{display:flex;flex-wrap:wrap;gap:.42rem;margin:1rem 0 .6rem}
  button{font:inherit;font-size:.9rem;padding:.38rem .85rem;border:1px solid var(--page-line);color:inherit;background:white;border-radius:1.4rem;cursor:pointer}
  button[aria-pressed=true]{background:#164e3c;color:white;border-color:#164e3c}
  .scroll{overflow-x:auto}
  table{width:100%;background:white;border-collapse:collapse;line-height:1.38;font-variant-numeric:tabular-nums;font-size:.92rem}
  td,th{padding:.56rem .75rem;text-align:right;border-bottom:1px solid var(--page-line);white-space:nowrap}
  th{font-weight:600}
  th:first-child,.missing{text-align:left}
  thead{color:#1a4036;background:#e0ece8;font-size:.85rem}
  span{display:block;font-weight:400}
  summary{font-weight:600;cursor:pointer;color:var(--page-link)}
  details{margin:.75rem 0}
</style>
