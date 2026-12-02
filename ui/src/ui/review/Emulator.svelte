<script lang="ts" module>
  export type Score = { n: number; rmse?: number; bias?: number; nse?: number; r?: number };
  export type X2Score = { n: number; placed_by_one_only: number; rmse_km?: number; bias_km?: number; largest_km?: number };
  export interface EmulatorSkill {
    groups: string[];
    held_out: { group: string; runs: string[]; trained_on: string[]; stations: Record<string, Score> }[];
    stations: { typical: Record<string, Score>; extremes: Record<string, Score> };
    x2: { typical: X2Score; extremes: X2Score };
    envelope: Record<string, { min: number; max: number; p05: number; p95: number }>;
    training: { name: string; group: string; first_day: string; days: number }[];
    stations_named?: Record<string, string>;
    generated: number;
  }

</script>

<script lang="ts">
  // The what-ifs' emulator against the full model (#193, validation/emulator.json from
  // `fdmr_runner.emulator evaluate --publish`): each year left out of the fit in turn and
  // scored on it, typical days apart from the extremes, with the envelope it was trained in.
  import { t } from "../site";

  let { skill }: { skill: EmulatorSkill } = $props();
  const sites = $derived(Object.keys(skill.stations.typical).concat(Object.keys(skill.stations.extremes)).filter((s, i, a) => a.indexOf(s) === i));
  const f = (x: number | undefined, d = 0) => (x === undefined || x === null ? "—" : x.toFixed(d));
  const INPUTS: Record<string, string> = { q_net: "emulator_in_q_net", q_net_30: "emulator_in_q_net_30", q_exports: "emulator_in_q_exports", ec_sea: "emulator_in_ec_sea", tide_range: "emulator_in_tide_range" };
  const days = $derived(skill.training.reduce((n, r) => n + r.days, 0));
</script>

<p>{t("emulator_trained", { runs: skill.training.length, days, groups: skill.groups.join(", ") })}</p>
<table class="x2">
  <thead><tr><th></th><th>{t("emulator_days")}</th><th>{t("emulator_x2_rmse")}</th><th>{t("emulator_x2_bias")}</th><th>{t("emulator_x2_largest")}</th></tr></thead>
  <tbody>
    {#each [["typical", skill.x2.typical], ["extremes", skill.x2.extremes]] as [k, x]}
      {@const s = x as X2Score}
      <tr><td>{t(`emulator_${k}`)}</td><td>{s.n}</td><td>{f(s.rmse_km, 1)}</td><td>{f(s.bias_km, 1)}</td><td>{f(s.largest_km, 1)}</td></tr>
    {/each}
  </tbody>
</table>
<table>
  <thead>
    <tr><th>{t("emulator_station")}</th><th colspan="3">{t("emulator_typical")}</th><th colspan="3">{t("emulator_extremes")}</th></tr>
    <tr><th></th><th>{t("emulator_days")}</th><th>{t("emulator_rmse")}</th><th>NSE</th><th>{t("emulator_days")}</th><th>{t("emulator_rmse")}</th><th>NSE</th></tr>
  </thead>
  <tbody>
    {#each sites as s}
      {@const a = skill.stations.typical[s]}
      {@const b = skill.stations.extremes[s]}
      <tr>
        <td>{skill.stations_named?.[s] ?? s}</td>
        <td>{a?.n ?? 0}</td><td>{f(a?.rmse)}</td><td>{f(a?.nse, 2)}</td>
        <td>{b?.n ?? 0}</td><td>{f(b?.rmse)}</td><td>{f(b?.nse, 2)}</td>
      </tr>
    {/each}
  </tbody>
</table>
<h3>{t("emulator_envelope")}</h3>
<table>
  <thead><tr><th></th><th>{t("emulator_min")}</th><th>5%</th><th>95%</th><th>{t("emulator_max")}</th></tr></thead>
  <tbody>
    {#each Object.entries(INPUTS).filter(([k]) => skill.envelope[k]) as [k, label]}
      {@const e = skill.envelope[k]}
      <tr><td>{t(label)}</td><td>{f(e.min)}</td><td>{f(e.p05)}</td><td>{f(e.p95)}</td><td>{f(e.max)}</td></tr>
    {/each}
  </tbody>
</table>

<style>
  table { border-collapse: collapse; font-size: 0.85rem; margin: 0.5rem 0 1rem; }
  th, td { padding: 0.15rem 0.8rem 0.15rem 0; text-align: right; }
  th:first-child, td:first-child { text-align: left; }
  thead th { border-bottom: 1px solid var(--page-line); font-weight: 600; }
  h3 { font-size: 1rem; margin: 1rem 0 0.2rem; }
</style>
