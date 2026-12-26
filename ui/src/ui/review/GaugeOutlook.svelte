<script lang="ts">
  import { data, json } from "../site";
  import { activeLeads, type GaugeForecast, type RunChecks } from "./scorecard";

  let {forecast}: {forecast?: GaugeForecast} = $props();
  let open = $state(false);
  let fresh = $state<GaugeForecast>();
  let now = $state(Date.now());
  const selected = $derived(fresh ?? forecast);
  const hours = $derived(activeLeads(selected,now));
  const sites = [["9447130","Seattle"], ["9446484","Tacoma"], ["9445958","Bremerton"]];
  const pacific = new Intl.DateTimeFormat("en-US", {timeZone:"America/Los_Angeles",
    month:"short",day:"numeric",hour:"numeric",minute:"2-digit",timeZoneName:"short"});
  $effect(() => {
    if (!open) return;
    let stopped = false;
    async function refresh() {
      now = Date.now();
      const run = await json<RunChecks>(data("current/index.json"));
      if (!stopped && run?.region === "puget-sound") {
        fresh = run.reaches?.find(r=>r.id==="tidal")?.gauge_forecast;
      }
    }
    void refresh();
    const timer = setInterval(refresh,60000);
    return () => { stopped=true; clearInterval(timer); };
  });
</script>

<details bind:open>
  <summary>Next three hours at Seattle, Tacoma and Bremerton</summary>
  {#if selected && hours.length}
    <p>Issued {pacific.format(Date.parse(selected.issued))} · metres above NAVD88</p>
    <table>
      <thead><tr><th>Station</th>{#each hours as h}<th>{pacific.format(h.valid)}</th>{/each}</tr></thead>
      <tbody>{#each sites as [site,name]}
        <tr><th scope="row">{name}</th>{#each hours as h}
          {@const value = selected.stations.find(s=>s.site===site)?.level_m?.[h.i]}
          <td>{Number.isFinite(value) ? value!.toFixed(2)+" m" : "—"}</td>
        {/each}</tr>
      {/each}</tbody>
    </table>
  {:else}
    <p>No current point forecast. This panel checks every minute while open.</p>
  {/if}
  <p>These estimates use tide tables and recent readings. Bremerton uses an approximate 1.36 m adjustment from local mean sea level. The map uses the circulation model.</p>
</details>

<style>
  details{padding:1rem;background:white;border:1px solid var(--page-line);border-radius:8px;margin-bottom:1rem}
  summary{cursor:pointer;color:var(--page-link);font-weight:600}
  table{width:100%;max-width:52rem;text-align:right;border-collapse:collapse;font-size:clamp(.73rem,2vw,.94rem)}
  th,td{padding:.5em .25em;border-bottom:1px solid var(--page-line)}
  th:first-child{text-align:left}p{font-size:.9rem}
</style>
