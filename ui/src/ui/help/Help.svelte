<script lang="ts">
  // Help on settings: a key to every choice in the map's Display menu and its
  // time strip, grouped as the menu groups them. For each: what it is, what
  // the map shows (with the map's own colours, from the modules that draw
  // them), when it helps, and the science words in plain ones. The words are
  // the app's (text/en.json) and, where a setting differs by region, the
  // region's own (regions/<id>/text/en.json). A setting the region's map does
  // not have, by its published files, is left out. Display only.
  import { onMount, tick, type Snippet } from "svelte";
  import text from "../../../../text/en.json";
  import { data, json, own, page, region, regionLink, settleRegion, t } from "../site";
  import { regionWord } from "../regionText";
  import { FLOOD_SHORE, FLOOD_WATER, legend, MISSING, POLLUTANT_STOPS } from "../layers";
  import { CATCHMENT, PLAIN, RING, TIMESCALES, UNMODELLED } from "../map";
  import { LAND } from "../flood";
  import { LANDMARK_COLOUR, STATION_COLOUR, STRUCTURE_COLOUR, X2_COLOUR, type Overlays } from "../overlays";
  import { MODEL_BED_COLOUR, seabedLegend, type SeabedInfo } from "../seabed";
  import { CHART_INK, chartParts, type Charts } from "../charts";
  import { certaintyTrack, SPEEDS } from "../timeline";
  import type { Layer } from "../../compute-interface/messages";

  const words = text as Record<string, string>;
  const known = (k: string) => k in words;

  /** What the region's map has, by id; null while unread or unreadable (every setting is shown). */
  let has = $state<Record<string, boolean> | null>(null);
  let loaded = $state(false);
  let unread = $state(false);
  let regions = $state<[string, string][]>([]);
  let regionName = $state("");
  /** The model versions the region publishes (#172): each name and what it is, for the entry's options. */
  let versionChoices = $state<[string, string][]>([]);

  interface IndexLite {
    overlays?: string;
    charts?: string;
    flood?: string;
    reaches: { layered?: { names?: string[] }; views?: { days?: string[] }; exchange?: string; timescales?: string }[];
    versions?: { default: string; list: { id: string; name: string; about: string }[] };
  }

  onMount(async () => {
    const blocks = await json<{ regions: Record<string, { name: string }> }>(own("blocks.json"));
    settleRegion(Object.keys(blocks?.regions ?? {}));
    regions = Object.entries(blocks?.regions ?? {}).map(([id, r]) => [id, r.name]);
    regionName = blocks?.regions[region]?.name ?? region;
    // What the map itself reads: the cycle's index and the files it names, and the seabed's description.
    const ix = await json<IndexLite>(data("current/index.json"));
    if (ix) {
      const [ov, ch, sb] = await Promise.all([
        ix.overlays ? json<Overlays>(data(`current/${ix.overlays}`)) : null,
        ix.charts ? json<Charts>(data(`current/${ix.charts}`)) : null,
        json<SeabedInfo>(own(`basemap/${region}.seabed.json`)),
      ]);
      const parts = ch ? chartParts(ch) : [];
      versionChoices = (ix.versions?.list ?? []).map((v) => [v.id === ix.versions!.default ? t("model_version_default", { name: v.name }) : v.name, v.about] as [string, string]);
      has = {
        depth_in_bay: ix.reaches.some((r) => r.layered?.names?.length),
        currents: ix.reaches.some((r) => r.views?.days?.length),
        x2: !!ov?.isohalines.some((h) => h.id === "x2"),
        stations: !!ov,
        landmarks: !!ov?.landmarks?.length,
        structures: !!ov?.structures?.length,
        flood: !!ix.flood,
        catchment: ix.reaches.some((r) => r.exchange),
        timescales: ix.reaches.some((r) => r.exchange || r.timescales),
        seabed_relief: !!sb,
        seabed_shade: !!sb,
        seabed_isobaths: !!sb,
        seabed_model_bed: !!sb?.model_bed?.features.length,
        chart_lanes: parts.includes("lanes"),
        chart_wrecks: parts.includes("wrecks"),
        chart_sanctuary: parts.includes("sanctuary"),
        model_version: (ix.versions?.list.length ?? 0) > 1,
      };
    } else {
      unread = true;
    }
    loaded = true;
    // The entry the map linked to, now that it is drawn.
    await tick();
    if (location.hash) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
  });

  const shown = (id: string) => has === null || has[id] !== false;
  const SHOW = ["x2", "stations", "landmarks", "structures", "flood", "catchment", "timescales"];
  const SEABED = ["seabed_relief", "seabed_shade", "seabed_isobaths", "seabed_model_bed"];
  const CHARTS = ["chart_lanes", "chart_wrecks", "chart_sanctuary"];
  /** Each setting's name as the menu gives it. */
  const LABEL: Record<string, string> = {
    depth_in_bay: "depth_in_bay", currents: "currents_in_bay", x2: "overlay_x2", stations: "overlay_stations", landmarks: "overlay_landmarks",
    structures: "overlay_structures", flood: "overlay_flood", catchment: "catchment", timescales: "timescales_map", seabed_relief: "seabed_relief", seabed_shade: "seabed_shade",
    seabed_isobaths: "seabed_isobaths", seabed_model_bed: "seabed_model_bed", chart_lanes: "chart_lanes", chart_wrecks: "chart_wrecks", chart_sanctuary: "chart_sanctuary",
  };
  const label = (id: string) => t(LABEL[id] ?? id).replace(/:$/, "");
  const missing = $derived(has ? Object.keys(has).filter((k) => !has![k]).map(label) : []);

  const LAYERS: Layer[] = ["plain", "contaminant", "speed", "temperature", "salinity", "mixing", "sediment", "level", "depth"];
  // The pollutant's scale, as the map draws it: log10 of mg/L.
  const pollutantGradient = `linear-gradient(to right, ${POLLUTANT_STOPS.map(([, c], i) => `${c} ${((i / (POLLUTANT_STOPS.length - 1)) * 100).toFixed(0)}%`).join(", ")})`;
  const pollutantTicks = POLLUTANT_STOPS.map(([v], i) => [i / (POLLUTANT_STOPS.length - 1), (10 ** v).toLocaleString("en-US", { maximumSignificantDigits: 1, maximumFractionDigits: 6 })] as [number, string]);
  // An example of the slider's shading: solid to now, then a forecast whose certainty falls.
  const exampleTrack = certaintyTrack(0, 100, 40, 1, Array.from({ length: 101 }, (_, i) => (i <= 60 ? 1 : 1 - (0.8 * (i - 60)) / 40)));
  const catchmentGradient = `linear-gradient(to right, ${CATCHMENT[0]}, ${CATCHMENT[1]})`;
  const timescalesGradient = `linear-gradient(to right, ${TIMESCALES[0]}, ${TIMESCALES[1]})`;
</script>

<!-- A colour scale as the menu's legend draws it. -->
{#snippet scale(gradient: string, ticks: [number, string][], unit: string)}
  <div class="scale">
    <div class="bar" style={`background: ${gradient}`}></div>
    <div class="ticks">{#each ticks as [x, l]}<span style={`left: ${(x * 100).toFixed(1)}%`}>{l}</span>{/each}</div>
    <span class="unit">{unit}</span>
  </div>
{/snippet}

<!-- Swatches on a strip of map: dark, as the map is at first, or light. -->
{#snippet chip(items: [string, string, string?][], light: boolean = false, note: string = "")}
  <div class="chip" class:light>
    {#each items as [colour, name, shape]}<span><i class={shape ?? "dot"} style={shape === "ring" || shape === "hollow" ? `border-color: ${colour}` : shape === "dash" || shape === "dashdot" ? `color: ${colour}` : `background: ${colour}`}></i>{name}</span>{/each}
    {#if note}<em>{note}</em>{/if}
  </div>
{/snippet}

<!-- One setting: what it is, what the map shows, when it helps, its science, and what is particular to this region. -->
{#snippet entry(id: string, name: string, visual: Snippet | null = null, options: [string, string][] = [], here: string | null = null)}
  {@const regionNote = here ?? regionWord(region, `help_${id}_here`)}
  {@const how = regionWord(region, `help_${id}_how`)}
  <article id={id}>
    <h3>{name}</h3>
    <dl>
      <dt>{t("help_what")}</dt>
      <dd>{t(`help_${id}_what`)}</dd>
      {#if options.length}
        <dt>{t("help_options")}</dt>
        <dd><ul class="options">{#each options as [o, d]}<li><b>{o}</b>{d ? `: ${d}` : ""}</li>{/each}</ul></dd>
      {/if}
      <dt>{t("help_map")}</dt>
      <dd>{t(`help_${id}_map`)}{#if visual}{@render visual()}{/if}</dd>
      <dt>{t("help_when")}</dt>
      <dd>{t(`help_${id}_when`)}</dd>
      {#if known(`help_${id}_sci`)}
        <dt class="sci">{t("help_sci")}</dt>
        <dd class="sci">{t(`help_${id}_sci`)}</dd>
      {/if}
      {#if regionNote}
        <dt>{t("help_here")}</dt>
        <dd>{regionNote}</dd>
      {/if}
      {#if how}
        <dt>{t("help_how")}</dt>
        <dd>{how}</dd>
      {/if}
    </dl>
  </article>
{/snippet}

{#snippet colourByVisual()}
  {@render chip([[MISSING, t("help_sw_missing")], [UNMODELLED, t("help_sw_unmodelled")]])}
{/snippet}
{#snippet plainVisual()}
  {@render chip([[PLAIN.dark, t("help_dark_map")], [FLOOD_WATER, t("help_sw_flood_red")]])}
  {@render chip([[PLAIN.light, t("help_light_map")]], true)}
{/snippet}
{#snippet contaminantVisual()}
  {@render scale(pollutantGradient, pollutantTicks, "mg/L")}
  {@render chip([[RING, t("help_sw_ring"), "ring"]])}
{/snippet}
{#snippet x2Visual()}
  {@render chip([[X2_COLOUR, t("overlay_x2"), "dash"]])}
{/snippet}
{#snippet stationsVisual()}
  {@render chip([[STATION_COLOUR, t("overlay_stations"), "ring"]])}
{/snippet}
{#snippet landmarksVisual()}
  {@render chip([[LANDMARK_COLOUR, t("overlay_landmarks"), "small"]])}
{/snippet}
{#snippet structuresVisual()}
  {@render chip([...Object.entries(STRUCTURE_COLOUR).map(([k, c]) => [c, t(`structure_${k}`)] as [string, string]), [STRUCTURE_COLOUR.gate, t("help_sw_gate_closed"), "hollow"]])}
{/snippet}
{#snippet floodVisual()}
  {@render chip(FLOOD_SHORE.map((c, k) => [c, t(`flood_cat_${k}`)] as [string, string]))}
  {@render chip([[FLOOD_WATER, t("help_sw_flood_red")], [LAND, t("flood_land_short"), "sq"]])}
{/snippet}
{#snippet catchmentVisual()}
  {@render scale(catchmentGradient, [[0, t("help_sw_less")], [1, t("help_sw_more")]], "")}
{/snippet}
{#snippet timescalesVisual()}
  {@render scale(timescalesGradient, [[0, t("help_sw_less")], [1, t("help_sw_more")]], "")}
{/snippet}
{#snippet reliefVisual()}
  {@render chip(seabedLegend("dark").map(([d, c]) => [c, String(d), "sq"] as [string, string, string]), false, `${t("seabed_legend")}, ${t("help_dark_map")}`)}
  {@render chip(seabedLegend("light").map(([d, c]) => [c, String(d), "sq"] as [string, string, string]), true, `${t("seabed_legend")}, ${t("help_light_map")}`)}
{/snippet}
{#snippet bedVisual()}
  {@render chip([[MODEL_BED_COLOUR.deeper, t("seabed_deeper"), "sq"], [MODEL_BED_COLOUR.shallower, t("seabed_shallower"), "sq"]])}
{/snippet}
{#snippet lanesVisual()}
  {@render chip([[CHART_INK.dark.magenta, t("help_sw_lanes"), "dash"], [CHART_INK.dark.quiet, t("help_sw_channel"), "dash"]])}
{/snippet}
{#snippet wrecksVisual()}
  {@render chip([[CHART_INK.dark.danger, t("help_sw_dangerous")], [CHART_INK.dark.quiet, t("help_sw_wreck")], [CHART_INK.dark.quiet, t("help_sw_obstruction"), "hollow"]])}
{/snippet}
{#snippet sanctuaryVisual()}
  {@render chip([[CHART_INK.dark.teal, t("chart_sanctuary"), "dashdot"]])}
{/snippet}
{#snippet styleVisual()}
  {@render chip([[PLAIN.dark, t("layer_plain")]], false, t("help_dark_map"))}
  {@render chip([[PLAIN.light, t("layer_plain")]], true, t("help_light_map"))}
{/snippet}
{#snippet sliderVisual()}
  <div class="chip"><span class="track" style={exampleTrack}><i class="nowmark" style="left: 40%" title={t("mode_now")}></i></span><em>{t("model_history")} · {t("forecast")} · {t("rough_guide")}</em></div>
{/snippet}
{#snippet certaintyVisual()}
  <div class="chip"><span class="track" style={exampleTrack}></span><em>{t("help_sw_past")} | {t("help_sw_ahead")}</em></div>
{/snippet}

<div class="shell">
  <nav class="top">
    <a href="/sturgeon/">{t("sturgeon_nav")}</a>
    <a href="/sturgeon/lab-notebook/">{t("notebook_nav")}</a>
    <a class="home" href={page("")}>{t("editor_to_map")}</a>
    <span class="here">{t("help_title")}</span>
    <a href={page("validation/")}>{t("review_nav")}</a>
    <a href={page("editor/")}>{t("editor_nav")}</a>
    <a href="https://tripofisch.com/privacy/" rel="privacy-policy" title={t("privacy_about")}>{t("privacy_nav")}</a>
    <span class="regions">
      {#each regions as [id, name]}
        <a href={regionLink(id)} class:on={id === region} title={name}>{name.split(",")[0]}</a>
      {/each}
    </span>
  </nav>

  <header class="lede">
    <h1>{t("help_title")}</h1>
    <p>{t("help_intro")}</p>
    {#if !loaded}
      <p class="note">{t("help_loading")}</p>
    {:else if unread}
      <p class="note">{t("help_unread")}</p>
    {:else}
      <p class="note">{t("help_region", { region: regionName })}</p>
      {#if missing.length}<p class="note">{t("help_not_here", { list: missing.map((m) => `“${m}”`).join(" · ") })}</p>{/if}
    {/if}
  </header>

  {#if loaded}
    <nav class="contents" aria-label={t("help_contents")}>
      <a href="#g-pollutant">{t("group_pollutant")}</a>
      <a href="#g-water">{t("group_water")}</a>
      {#if SHOW.some(shown)}<a href="#g-show">{t("overlays")}</a>{/if}
      {#if SEABED.some(shown)}<a href="#g-seabed">{t("seabed")}</a>{/if}
      {#if CHARTS.some(shown)}<a href="#g-charts">{t("charts")}</a>{/if}
      {#if has?.model_version}<a href="#g-model">{t("group_model")}</a>{/if}
      <a href="#g-style">{t("map_style")}</a>
      <a href="#g-time">{t("help_group_time")}</a>
    </nav>

    <section id="g-pollutant">
      <h2>{t("group_pollutant")}</h2>
      <p class="sub">{t("help_group_pollutant_sub")}</p>
      {@render entry("pollutant", t("help_pollutant_label"), null, [[t("clear"), t("tip_clear")], [t("substance_show"), t("tip_substance_show")]])}
      {@render entry("phases", t("phases_run"))}
    </section>

    <section id="g-water">
      <h2>{t("group_water")}</h2>
      <p class="sub">{t("help_group_water_sub")}</p>
      {@render entry("colour_by", t("colour_by"), colourByVisual, LAYERS.map((l) => [t(`layer_${l}`), t(`tip_layer_${l}`)] as [string, string]))}
      {#each LAYERS as l}
        {@const lg = legend(l)}
        {#snippet layerVisual()}
          {#if lg}{@render scale(lg.gradient, lg.ticks, lg.unit)}{/if}
        {/snippet}
        {@render entry(l, t(`layer_${l}`), l === "plain" ? plainVisual : l === "contaminant" ? contaminantVisual : layerVisual, [], regionWord(region, `legend_${l}`))}
      {/each}
      {#if shown("depth_in_bay")}
        {@render entry("depth_in_bay", t("depth_in_bay"), null, ["mean", "surface", "middle", "bed"].map((d) => [t(`depth_${d}`), t(`tip_depth_${d}`)] as [string, string]))}
      {/if}
      {#if shown("currents")}
        {@render entry("currents", t("currents_in_bay"), null, ["mean", "surface", "bed"].map((d) => [t(`currents_${d}`), t(`tip_currents_${d}`)] as [string, string]))}
      {/if}
      {@render entry("flow", t("flow_as"), null, [[t("flow_moment"), t("tip_flow_moment")], [t("flow_net"), t("tip_flow_net")]])}
    </section>

    {#if SHOW.some(shown)}
      <section id="g-show">
        <h2>{t("overlays")}</h2>
        <p class="sub">{t("help_group_show_sub")}</p>
        {#if shown("x2")}{@render entry("x2", label("x2"), x2Visual)}{/if}
        {#if shown("stations")}{@render entry("stations", label("stations"), stationsVisual)}{/if}
        {#if shown("landmarks")}{@render entry("landmarks", label("landmarks"), landmarksVisual)}{/if}
        {#if shown("structures")}{@render entry("structures", label("structures"), structuresVisual)}{/if}
        {#if shown("flood")}{@render entry("flood", label("flood"), floodVisual)}{/if}
        {#if shown("catchment")}{@render entry("catchment", label("catchment"), catchmentVisual)}{/if}
        {#if shown("timescales")}{@render entry("timescales", label("timescales"), timescalesVisual)}{/if}
      </section>
    {/if}

    {#if SEABED.some(shown)}
      <section id="g-seabed">
        <h2>{t("seabed")}</h2>
        <p class="sub">{t("help_group_seabed_sub")}</p>
        {#if shown("seabed_relief")}{@render entry("seabed_relief", label("seabed_relief"), reliefVisual)}{/if}
        {#if shown("seabed_shade")}{@render entry("seabed_shade", label("seabed_shade"))}{/if}
        {#if shown("seabed_isobaths")}{@render entry("seabed_isobaths", label("seabed_isobaths"))}{/if}
        {#if shown("seabed_model_bed")}{@render entry("seabed_model_bed", label("seabed_model_bed"), bedVisual)}{/if}
      </section>
    {/if}

    {#if CHARTS.some(shown)}
      <section id="g-charts">
        <h2>{t("charts")}</h2>
        <p class="sub">{t("help_group_charts_sub")}</p>
        {#if shown("chart_lanes")}{@render entry("chart_lanes", label("chart_lanes"), lanesVisual)}{/if}
        {#if shown("chart_wrecks")}{@render entry("chart_wrecks", label("chart_wrecks"), wrecksVisual)}{/if}
        {#if shown("chart_sanctuary")}{@render entry("chart_sanctuary", label("chart_sanctuary"), sanctuaryVisual)}{/if}
      </section>
    {/if}

    {#if has?.model_version}
      <section id="g-model">
        <h2>{t("group_model")}</h2>
        <p class="sub">{t("help_group_model_sub")}</p>
        {@render entry("model_version", t("model_version"), null, versionChoices)}
      </section>
    {/if}

    <section id="g-style">
      <h2>{t("map_style")}</h2>
      <p class="sub">{t("help_group_style_sub")}</p>
      {@render entry("map_style", t("map_style"), styleVisual, [[t("map_dark"), t("tip_map_dark")], [t("map_light"), t("tip_map_light")]])}
    </section>

    <section id="g-time">
      <h2>{t("help_group_time")}</h2>
      <p class="sub">{t("help_group_time_sub")}</p>
      {@render entry("now", t("mode_now"))}
      {@render entry("play", `${t("play")} / ${t("pause")}`)}
      {@render entry("speed_strip", t("speed"), null, SPEEDS.map((h) => [`${h} ${t("hours_per_second")}`, ""] as [string, string]))}
      {@render entry("slider", t("help_slider_label"), sliderVisual)}
      {@render entry("certainty", t("help_certainty_label"), certaintyVisual)}
      {@render entry("add_pollutant", t("add_pollutant"))}
      {@render entry("back_trace", t("back_trace"))}
      {@render entry("menu", t("menu_button"))}
    </section>
  {/if}
</div>

<style>
  :global(body) { margin: 0; font-family: system-ui, sans-serif; color: var(--page-ink); background: var(--page-ground); }
  .shell { max-width: 920px; margin: 0 auto; padding: 0 1.5rem 4rem; }
  .top { display: flex; flex-wrap: wrap; gap: 0.4rem 1.2rem; align-items: baseline; padding: 0.9rem 0; border-bottom: 1px solid var(--page-line); font-size: 0.9rem; }
  .top a { color: var(--page-link); text-decoration: none; }
  .top a:hover { text-decoration: underline; }
  .home { font-weight: 700; }
  .here { font-weight: 600; }
  .regions { margin-left: auto; display: flex; gap: 0.8rem; }
  .regions a.on { color: var(--page-ink); font-weight: 600; border-bottom: 2px solid var(--phosphor-gridline); }
  .lede { padding: 2.2rem 0 1rem; }
  .lede p { max-width: 72ch; margin: 0 0 0.6rem; line-height: 1.5; }
  h1 { font-size: clamp(1.8rem, 3.4vw, 2.6rem); line-height: 1.1; margin: 0 0 0.8rem; font-weight: 700; letter-spacing: -0.01em; }
  .note { color: var(--page-ink-muted); }
  .contents { display: flex; flex-wrap: wrap; gap: 0.3rem 1rem; font-size: 0.9rem; padding: 0.6rem 0; border-bottom: 1px solid var(--page-line); position: sticky; top: 0; background: var(--page-ground); z-index: 1; }
  .contents a { color: var(--page-link); }
  section { padding-top: 0.6rem; scroll-margin-top: 2.6rem; }
  h2 { font-size: 1.45rem; margin: 2.2rem 0 0.2rem; font-weight: 650; }
  .sub { margin: 0 0 0.8rem; font-size: 0.88rem; color: var(--page-ink-muted); max-width: 72ch; line-height: 1.45; }
  article { border-top: 1px solid var(--page-line); padding: 0.9rem 0 0.4rem; scroll-margin-top: 2.6rem; }
  article:target { background: var(--page-mark); box-shadow: -0.6rem 0 0 var(--page-mark), 0.6rem 0 0 var(--page-mark); }
  h3 { font-size: 1.05rem; margin: 0 0 0.5rem; font-weight: 650; }
  dl { display: grid; grid-template-columns: 10.5rem minmax(0, 1fr); gap: 0.35rem 1rem; margin: 0; font-size: 0.9rem; line-height: 1.5; }
  dt { color: var(--page-ink-muted); font-weight: 600; }
  dd { margin: 0; max-width: 68ch; }
  dd.sci { background: var(--page-code); border-radius: 4px; padding: 0.3rem 0.5rem; }
  .options { margin: 0; padding-left: 1.1rem; }
  .options li { margin: 0.1rem 0; }
  /* The map's colours, shown on a strip of map. */
  .chip { display: flex; flex-wrap: wrap; align-items: center; gap: 0.3rem 0.9rem; margin: 0.45rem 0 0.1rem; padding: 0.4rem 0.6rem; border-radius: 6px; background: var(--obsidian-chassis); color: var(--polar-cathode); font-size: 0.8rem; }
  .chip.light { background: var(--polar-cathode); color: var(--obsidian-chassis); border: 1px solid var(--page-line); }
  .chip em { font-style: normal; opacity: 0.75; }
  .chip span { display: inline-flex; align-items: center; gap: 0.35rem; }
  .chip i { display: inline-block; flex: none; }
  .chip i.dot { width: 10px; height: 10px; border-radius: 50%; }
  .chip i.small { width: 6px; height: 6px; border-radius: 50%; }
  .chip i.sq { width: 14px; height: 10px; border-radius: 2px; }
  .chip i.ring, .chip i.hollow { width: 8px; height: 8px; border-radius: 50%; border: 2px solid; background: var(--obsidian-chassis); }
  .chip i.dash { width: 26px; height: 0; border-top: 3px dashed; }
  .chip i.dashdot { width: 26px; height: 0; border-top: 2px dotted; }
  .chip .track { position: relative; width: 18rem; max-width: 100%; height: 6px; border-radius: 3px; }
  .chip i.nowmark { position: absolute; top: -4px; width: 2px; height: 14px; border-radius: 1px; background: var(--reticle-glow); transform: translateX(-1px); }
  .scale { display: grid; gap: 2px; margin: 0.45rem 0 0.1rem; max-width: 26rem; padding: 0.45rem 0.6rem 0.35rem; border-radius: 6px; background: var(--obsidian-chassis); color: var(--polar-cathode); }
  .scale .bar { height: 9px; border-radius: 4px; }
  .scale .ticks { position: relative; height: 1.1em; font-size: 0.72rem; margin: 0 0.9rem; font-variant-numeric: tabular-nums; }
  .scale .ticks span { position: absolute; transform: translateX(-50%); white-space: nowrap; }
  .scale .unit { font-size: 0.72rem; opacity: 0.8; }
  a:focus-visible { outline: 2px solid var(--oscilloscope-deep); outline-offset: 2px; }
  @media (max-width: 640px) {
    .shell { padding: 0 1rem 3rem; }
    .regions { margin-left: 0; }
    dl { grid-template-columns: 1fr; gap: 0.1rem; }
    dt { margin-top: 0.45rem; }
  }
</style>
