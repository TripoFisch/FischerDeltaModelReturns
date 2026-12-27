<script lang="ts">
  import archive from "./forecast-days.json";

  import shared from "./shared-days.json";

  let {region, slug}: {region: string; slug: string} = $props();
  type Comparison = {ours: number; theirs: number; wins: number; ties: number; stations: number};
  type Day = {stations: number; minDates: number; maxDates: number; error: number; pairs: number;
    DSM2?: Comparison; NOAA?: Comparison; hold?: Comparison};
  type Series = {label: string; area?: string; complete: boolean; days: (Day|null)[]; unit: string};
  const regions: Record<string, Series[]> = archive.regions;
  const additional: Record<string, Series[]> = shared.regions;
  const measures = $derived([...(regions[region] ?? []), ...(additional[region] ?? [])]);
  const format = (error: number) => error.toLocaleString("en-US", {maximumFractionDigits: 2});
  const date = new Date(archive.cutoff * 1000).toLocaleDateString("en-GB",
    {day:"numeric", month:"short", year:"numeric", timeZone:"UTC"});
</script>

{#if measures.length}
  <section>
    <h2>How accurate were forecasts through day 14?</h2>
    <p>Measurements through {date} UTC. Day one starts when a forecast became public.
      For complete runs we follow the same starts and stations all the way to day 14.
      These forecasts used the model available on their issue date.</p>
    {#each measures as series}
      {@const rival = series.area === "bay" ? "NOAA" : "DSM2"}
      {@const paired = series.days.some(day => day?.[rival])}
      {@const first = series.days[0]}
      {@const last = series.days[13]}
      <details>
        <summary>{series.label} · {#if first}Day 1 error {format(first.error)} {series.unit}{/if}
          · Day 14 {last ? format(last.error) + " " + series.unit : "N/A"}</summary>
        {#if !series.complete}
          <p>No complete two-week record here. We show only the available days.
            A boundary or nearby coastal gauge cannot establish accuracy inland.</p>
        {/if}
        {#if rival === "NOAA"}
          <p>NOAA supplies the Bay forecast. We compare our adjustments with the original
            NOAA input on all matching issues, including shorter runs, on parts of days 1 and 2.</p>
        {/if}
        <p>Smaller errors are better. We take the middle station error. Each comparison
          uses the same measured times for both forecasts. N/A means there is no matching test.</p>
        <div class="scroll">
          <table>
            <thead>
              <tr><th>Day</th><th>Gauges</th><th>Issue dates per gauge</th><th>Pairs</th>
                <th>Error ({series.unit})</th><th>{paired ? (rival === "NOAA" ? "Closer than NOAA input" : "Closer than DSM2") : "Other model"}</th><th>Closer than last reading</th></tr>
            </thead>
            <tbody>
              {#each series.days as day, i}
                <tr>
                  <th scope="row">{i+1}</th>
                  {#if day}
                    <td>{day.stations}</td><td>{day.minDates}{day.minDates !== day.maxDates ? "–"+day.maxDates : ""}</td>
                    <td>{day.pairs.toLocaleString("en-US")}</td><td>{format(day.error)}</td>
                    {#each [day[rival], day.hold] as comparison}
                      <td>{comparison ? comparison.wins+" of "+comparison.stations : "N/A"}{comparison?.ties ? " ("+comparison.ties+" tied)" : ""}</td>
                    {/each}
                  {:else}
                    <td colspan="6">No matching measurements</td>
                  {/if}
                </tr>
              {/each}
            </tbody>
          </table>
        </div>
      </details>
    {/each}
    <a href={"/sturgeon/#days-"+slug}>See error ranges and comparison scores by day</a>
  </section>
{/if}

<style>
  section{margin-top:1rem;line-height:1.48}
  h2{font-size:1.09rem;color:#20483f;margin-bottom:.4rem}
  p{font-size:.93rem;max-width:95ch}
  details{border-bottom:1px solid var(--page-line);font-size:.92rem}
  summary,a{color:var(--page-link);cursor:pointer}
  summary{font-weight:600;padding:.63rem 0}
  .scroll{overflow-x:auto}
  table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:.86rem}
  td,th{text-align:right;border-bottom:1px solid var(--page-line);padding:.5rem}
  thead{background:#e0ece8}
  a{display:inline-block;margin:.8rem 0}
</style>
