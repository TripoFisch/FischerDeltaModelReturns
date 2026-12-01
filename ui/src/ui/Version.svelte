<script lang="ts">
  // The release that made what a page shows (#171), from the cycle's
  // index.json: "Sturgeon 1.1.0", linked to that release on GitHub, with the
  // build's short fingerprint (model_version's code) beside it, so a forecast,
  // a what-if or a score can be traced to its exact build. Where the cycle
  // publishes several model versions (#172), the one shown is named too.
  // Display only.
  import text from "../../../text/en.json";

  interface Props {
    release?: string | null;
    version?: { code: string; region: string; calibration: string } | null;
    model?: { name: string; about: string } | null;
  }
  let { release = null, version = null, model = null }: Props = $props();

  const fill = (s: string) =>
    s.replace("{release}", release ?? "").replace("{code}", version?.code ?? "?").replace("{region}", version?.region ?? "?").replace("{calibration}", version?.calibration ?? "?");
  const tag = $derived(release ? `https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v${encodeURIComponent(release)}` : null);
</script>

{#if release || version}
  <span class="version">
    {#if release && tag}<a href={tag} target="_blank" rel="noopener" title={fill(text.version_title)}>{fill(text.version_release)}</a>{/if}
    {#if version}<span class="build" title={fill(text.version_build_title)}>{text.version_build.replace("{code}", version.code.slice(0, 7))}</span>{/if}
    {#if model}<span class="model" title={text.version_model_title.replace("{name}", model.name).replace("{about}", model.about)}>{text.version_model.replace("{name}", model.name)}</span>{/if}
  </span>
{/if}

<style>
  .version { display: inline-flex; gap: 0.5em; align-items: baseline; flex-wrap: wrap; }
  a { color: var(--version-link, inherit); }
  .model { font-weight: 600; }
  .build { font-family: ui-monospace, monospace; font-size: 0.92em; opacity: 0.75; }
</style>
