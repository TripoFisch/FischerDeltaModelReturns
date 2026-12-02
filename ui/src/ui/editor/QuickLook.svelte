<script lang="ts">
  // The emulator's rough answer to a what-if (#193, POST runner/whatif/quick/<region>):
  // X2 and each station's largest change from the newest Delta run, never the model's own answer.
  import { t } from "../site";
  import { summary, withheld, type Quick } from "./quick";

  let { answer, onclose }: { answer: Quick; onclose: () => void } = $props();
  const s = $derived(summary(answer));
</script>

<div class="quick" aria-live="polite">
  <p>
    <b>{t("editor_quick_title")}</b>
    {t("editor_quick_run", { run: answer.run ?? "", seconds: answer.seconds ?? "?" })}
    <button class="link" onclick={onclose}>{t("editor_job_dismiss")}</button>
  </p>
  {#if !answer.inside_envelope}
    <p class="warn" role="alert">{t("editor_quick_outside", { inputs: (answer.outside_envelope ?? []).map((o) => o.input).join(", ") })}</p>
  {/if}
  {#if answer.skill && !answer.skill.scored}
    <p class="warn" role="alert">{t("editor_quick_unscored")}</p>
  {/if}
  {#if s.x2}
    <p>{t("editor_quick_x2", { day: s.x2.day, model: s.x2.model, whatif: s.x2.whatif, change: s.x2.change })}
      {#if answer.skill?.x2_rmse_km != null}{t("editor_quick_x2_error", { km: answer.skill.x2_rmse_km.toFixed(1) })}{/if}</p>
  {:else if answer.x2_low_skill?.length}
    <p>{t("editor_quick_x2_low", { sites: answer.x2_low_skill.join(", ") })}</p>
  {/if}
  {#if s.stations.length}
    <table>
      <thead><tr><th>{t("editor_quick_station")}</th><th>{t("editor_quick_day")}</th><th>{t("editor_quick_model")}</th><th>{t("editor_quick_whatif")}</th></tr></thead>
      <tbody>
        {#each s.stations as r}<tr><td>{r.site}</td><td>{r.day}</td><td>{r.model}</td><td>{r.whatif}</td></tr>{/each}
      </tbody>
    </table>
  {/if}
  {#if answer.skill?.scored && answer.low_skill?.length}
    <p>{t("editor_quick_low_skill", { stations: withheld(answer), nse: answer.skill.min_nse })}</p>
  {/if}
  {#if answer.edits?.some((e) => !e.made)}
    <ul class="outcomes">
      {#each answer.edits.filter((e) => !e.made) as e}<li class="not"><b>{t("editor_job_not_made")}</b> {e.edit}: {e.why}</li>{/each}
    </ul>
  {/if}
  <p class="note">{t("editor_quick_note")}</p>
</div>

<style>
  .quick { font-size: 0.82rem; margin: 0.3rem 0; }
  .quick p { margin: 0.15rem 0; }
  .warn { color: #fa742a; }
  table { border-collapse: collapse; font-size: 0.78rem; margin: 0.2rem 0; }
  th, td { padding: 0.05rem 0.5rem 0.05rem 0; text-align: right; }
  th:first-child, td:first-child { text-align: left; }
  .outcomes { margin: 0.25rem 0; padding-left: 1.1rem; }
  .outcomes li.not b { color: #fa742a; }
  .note { opacity: 0.75; }
</style>
