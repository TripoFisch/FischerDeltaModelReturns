<script lang="ts">
  // The visitors' what-if menu (#159; specification 3.7): the region's menu
  // items, each with this period's run (fdmr_runner.whatif_menu, served by
  // the runner at runner/whatif/menu/<region>). A finished run opens as a
  // what-if (?whatif=<id>); one waiting or running says so and is checked
  // again; one not run yet can be asked for where the region lets visitors
  // ask, and otherwise waits for the runner's spare time. A what-if takes
  // minutes, and the menu says so.
  import { onDestroy } from "svelte";
  import text from "../../../text/en.json";

  interface Item {
    id: string;
    title: string;
    change: string;
    state: "none" | "queued" | "running" | "done" | "failed";
    whatif?: string;
    place?: number;
  }
  interface Menu {
    period: string;
    visitors_may_ask: boolean;
    note?: string;
    items: Item[];
  }

  let { region }: { region: string } = $props();
  let menu = $state<Menu | null>(null);
  let failed = $state(false);
  let asking = $state<string | null>(null);
  let timer: ReturnType<typeof setTimeout> | null = null;
  const url = (p: string) => new URL(p, location.href).href;

  async function load() {
    const r = await fetch(url(`runner/whatif/menu/${encodeURIComponent(region)}`), { cache: "no-store" }).catch(() => null);
    if (!r || !r.ok) {
      failed = true;
      return;
    }
    failed = false;
    menu = (await r.json()) as Menu;
    if (timer) clearTimeout(timer);
    // While a run waits or runs, look again every 30 s.
    if (menu.items.some((i) => i.state === "queued" || i.state === "running")) timer = setTimeout(load, 30_000);
  }

  async function ask(item: Item) {
    asking = item.id;
    const r = await fetch(url(`runner/whatif/menu/${encodeURIComponent(region)}/${encodeURIComponent(item.id)}`), { method: "POST" }).catch(() => null);
    asking = null;
    if (!r || (r.status !== 200 && r.status !== 202)) failed = true;
    await load();
  }

  const open = (id: string) => `?region=${encodeURIComponent(region)}&whatif=${encodeURIComponent(id)}`;

  void load();
  onDestroy(() => {
    if (timer) clearTimeout(timer);
  });
</script>

{#if failed && !menu}
  <p class="unit">{text.whatifs_unavailable}</p>
{:else if menu}
  <p class="unit">{menu.note || text.whatifs_note}</p>
  <ul class="whatif-menu">
    {#each menu.items as item (item.id)}
      <li>
        <span class="title">{item.title}</span>
        {#if item.state === "done" && item.whatif}
          <a href={open(item.whatif)}>{text.whatifs_open}</a>
        {:else if item.state === "running"}
          <span class="state" role="status">{text.whatifs_running}</span>
        {:else if item.state === "queued"}
          <span class="state" role="status">{item.place ? text.whatifs_queued_place.replace("{place}", String(item.place)) : text.whatifs_queued}</span>
        {:else if menu.visitors_may_ask}
          <button type="button" disabled={asking !== null} onclick={() => ask(item)}>{text.whatifs_ask}</button>
          {#if item.state === "failed"}<span class="state">{text.whatifs_failed}</span>{/if}
        {:else}
          <span class="state">{item.state === "failed" ? text.whatifs_failed : text.whatifs_spare}</span>
        {/if}
      </li>
    {/each}
  </ul>
  {#if failed}<p class="unit">{text.whatifs_unavailable}</p>{/if}
{/if}

<style>
  .whatif-menu { list-style: none; margin: 4px 0 0; padding: 0; font-size: 0.8rem; }
  .whatif-menu li { display: flex; flex-wrap: wrap; gap: 0.4rem; align-items: baseline; margin: 3px 0; }
  .whatif-menu .title { flex: 1 1 12rem; }
  .whatif-menu .state { opacity: 0.75; }
</style>
