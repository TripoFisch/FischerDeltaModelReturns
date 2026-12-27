<script lang="ts">
  import type { RegionalReport } from "./scorecard";
  let {report}: {report: RegionalReport} = $props();
  const sections = [
    ["map","How close was the map?"],
    ["rival","How did the models compare?"],
    ["forecast","How close were forecasts issued in advance?"],
    ["context","Other checks and limited samples"],
  ] as const;
  const format = (value:number, digits:number) => value.toLocaleString("en-US",{minimumFractionDigits:digits,maximumFractionDigits:digits});
</script>

<div class="standard">
  <p class="label">Regional report · {report.date}</p>
  <p class="driver">{report.driver}</p>
  <div class="metrics">
    {#each report.grid as item}
      <div><h2>{item.label}</h2><strong>{item.value}</strong><span>{item.support}</span></div>
    {/each}
  </div>
  <div class="comparisons">
    <div><h2>Against other models</h2><p>{report.comparison}</p></div>
  </div>
  <p class="guide">The numbers show errors. Smaller is better. Each station counts once in a median. Tide error measures the rise and fall after removing the mean level. The 10 cm target is our reporting yardstick. N/A means there is no suitable test. Open a row for station names, sample sizes and the largest errors first.</p>
  {#each sections as [key, label]}
    {@const items = report.metrics.filter(item=>item.group===key)}
    {#if items.length}
      <h3>{label}</h3>
      {#each items as item}
        {@const historic = item.reference === "Earlier"}
        <details>
          <summary><b>{item.title}</b>{#if !historic} · {item.summary}{/if}</summary>
          {#if historic}
            <p>Errors against outlet measurements in the high-flow replay.</p>
          {:else}
            <p>{item.note}</p>
          {/if}
          <div class="scroll">
            <table>
              <thead><tr><th>Location</th><th>Pairs</th><th>{historic ? "Sturgeon" : item.model ?? "Error"} ({item.unit})</th>{#if item.reference && !historic}<th>{item.reference} ({item.unit})</th>{/if}</tr></thead>
              <tbody>{#each item.rows as row}
                <tr><th scope="row">{row.name}<span>{row.area}{row.site && row.site!==row.name ? " · "+row.site : ""}</span></th>
                  <td>{row.n.toLocaleString("en-US")}</td>
                  <td>{format(row.error,item.digits)}</td>
                  {#if item.reference && !historic}<td>{row.other===undefined ? "—" : format(row.other,item.digits)}</td>{/if}
                </tr>
              {/each}</tbody>
            </table>
          </div>
        </details>
      {/each}
    {/if}
  {/each}
  {#if report.limits.length}
    <h3>Coverage and limits</h3>
    <ul>{#each report.limits as line}<li>{line}</li>{/each}</ul>
  {/if}
</div>

<style>
  .standard{margin-bottom:1.35rem;font-variant-numeric:tabular-nums;line-height:1.48}
  p{margin:.3rem 0 .7rem;max-width:95ch}
  .label{font-size:.83rem;color:var(--page-ink-muted)}
  .driver{font-size:1.02rem;max-width:110ch}
  .metrics,.comparisons{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(185px,100%),1fr));gap:.8rem;margin:1rem 0}
  .metrics div{background:white;border:1px solid var(--page-line);border-top:3px solid #28674e;border-radius:7px;padding:.9rem}
  h2{font-size:.9rem;margin:0 0 .3rem;color:#20483f}
  strong{display:block;font-size:1.28rem;color:#103d37}
  span,.guide,li{font-size:.87rem;color:var(--page-ink-muted)}
  span{display:block;font-weight:400}
  .comparisons{grid-template-columns:repeat(auto-fit,minmax(min(330px,100%),1fr));font-size:.94rem;gap:1.3rem}
  h3{font-size:1.09rem;margin:1.2rem 0 .5rem}
  details{border-bottom:1px solid var(--page-line);font-size:.92rem}
  summary{color:var(--page-link);cursor:pointer;padding:.63rem 0}
  .scroll{overflow-x:auto}
  table{border-collapse:collapse;width:100%;background:white;text-align:right;font-size:.85rem}
  th,td{padding:.52rem;border-bottom:1px solid var(--page-line)}
  tr th:first-child{text-align:left}thead{background:#e0ece8}
  li{margin:.25rem 0}
</style>
