(() => {
  const search = document.getElementById('nb-search');
  const outcome = document.getElementById('nb-outcome');
  const allBtn = document.getElementById('nb-all-btn');
  const tcards = [...document.querySelectorAll('.nb-tcard[data-track]')];
  const groups = [...document.querySelectorAll('details.nb-group[data-track]')];
  const items = [...document.querySelectorAll('.nb-item[data-id]')];
  const countEl = document.getElementById('nb-count');
  const emptyEl = document.getElementById('nb-empty');
  const reader = document.getElementById('nb-reader');
  if (!search || !groups.length) return;

  let activeTrack = 'all';
  const cache = new Map();
  let selectionVersion = 0;

  function esc(s) {
    return String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  }

  function applyFilters() {
    const q = search.value.trim().toLowerCase();
    const out = outcome ? outcome.value : 'all';
    let shown = 0;

    for (const grp of groups) {
      const matchTrack = activeTrack === 'all' || grp.dataset.track === activeTrack;
      let grpShown = 0;
      for (const item of grp.querySelectorAll('.nb-item')) {
        const hay = item.dataset.search || '';
        const dec = item.dataset.outcome || '';
        const ok = matchTrack && (!q || hay.includes(q)) && (out === 'all' || dec === out);
        item.hidden = !ok;
        if (ok) grpShown++;
      }
      grp.hidden = grpShown === 0;
      if ((activeTrack !== 'all' || q || out !== 'all') && grpShown > 0) grp.open = true;
      const badge = grp.querySelector('.nb-grp-ct');
      if (badge) badge.textContent = String(grpShown);
      shown += grpShown;
    }

    tcards.forEach((c) => c.classList.toggle('is-active', c.dataset.track === activeTrack));
    if (allBtn) allBtn.classList.toggle('is-active', activeTrack === 'all');
    if (countEl) countEl.textContent = shown + ' shown';
    if (emptyEl) emptyEl.style.display = shown === 0 ? 'block' : 'none';
  }

  function setTrack(track) {
    activeTrack = activeTrack === track && track !== 'all' ? 'all' : track;
    if (activeTrack === 'all') {
      // Keep only the first two tracks open when viewing All so it stays compact and never a giant wall
      groups.forEach((g, idx) => { g.open = idx === 0; });
    }
    applyFilters();
  }

  tcards.forEach((c) => {
    c.addEventListener('click', (ev) => {
      ev.preventDefault();
      setTrack(c.dataset.track || 'all');
      const firstVisible = items.find((it) => !it.hidden && !it.closest('details').hidden);
      if (firstVisible) selectItem(firstVisible);
    });
  });

  if (allBtn) {
    allBtn.addEventListener('click', () => {
      activeTrack = 'all';
      search.value = '';
      if (outcome) outcome.value = 'all';
      groups.forEach((g) => { g.open = true; });
      applyFilters();
    });
  }

  search.addEventListener('input', applyFilters);
  if (outcome) outcome.addEventListener('change', applyFilters);

  function renderRecord(item, rec) {
    if (!reader) return;
    reader.setAttribute('aria-busy', 'false');
    const phyLbl = item.dataset.phyLbl || '';
    const phyCls = item.dataset.phyCls || 'b-muted';
    const prdLbl = item.dataset.prdLbl || '';
    const prdCls = item.dataset.prdCls || 'b-muted';
    const decLbl = item.dataset.decLbl || '';
    const decCls = item.dataset.decCls || 'b-muted';
    const trackTitle = item.dataset.trackTitle || rec.phase;
    const evCount = (rec.evidence || []).length;
    const paras = (arr) => (arr || []).map((p) => `<p>${esc(p)}</p>`).join('');
    const commit = rec.source_commit ? ` · <code>${esc(rec.source_commit.slice(0, 10))}</code>` : '';

    reader.innerHTML =
      `<div class="nb-reader-head">` +
        `<div>` +
          `<p class="nb-reader-crumb"><span>${esc(trackTitle)}</span> · <span>${esc(rec.date)}</span> · <span class="b b-good">${esc(rec.status)}</span> · <span>${evCount} evidence files</span>${commit}</p>` +
          `<h2><a href="${esc(rec.id)}.html">${esc(rec.title)}</a></h2>` +
          `<p class="nb-reader-summary">${esc(rec.summary)}</p>` +
        `</div>` +
        `<a class="nb-btn" href="${esc(rec.id)}.html">Full page &amp; evidence →</a>` +
      `</div>` +
      `<div class="nb-verdicts">` +
        `<div class="nb-verdict v-phy"><div class="nb-verdict-head"><h3>Physical verdict</h3><span class="b ${esc(phyCls)}">${esc(phyLbl)}</span></div><p>${esc(rec.physics)}</p></div>` +
        `<div class="nb-verdict v-prd"><div class="nb-verdict-head"><h3>Predictive verdict</h3><span class="b ${esc(prdCls)}">${esc(prdLbl)}</span></div><p>${esc(rec.prediction)}</p></div>` +
        `<div class="nb-verdict v-dec"><div class="nb-verdict-head"><h3>Decision</h3><span class="b ${esc(decCls)}">${esc(decLbl)}</span></div><p>${esc(rec.decision)}</p></div>` +
      `</div>` +
      `<div class="nb-reader-grid">` +
        `<div class="nb-prose-col">` +
          `<div class="nb-rbox"><h3>Question</h3><p>${esc(rec.question)}</p></div>` +
          `<div class="nb-rbox"><h3>What we did &amp; measured</h3>${paras(rec.method)}${paras(rec.measured)}</div>` +
          `<div class="nb-rbox"><h3>Limits &amp; open questions</h3>${paras(rec.limitations)}</div>` +
        `</div>` +
        `<div class="nb-prose-col">` +
          `<div class="nb-rbox"><h3>What happened</h3>${paras(rec.results)}</div>` +
        `</div>` +
      `</div>` +
      `<div class="nb-reader-foot">` +
        `<span>ID: <code>${esc(rec.id)}</code> · Phase: ${esc(rec.phase)}</span>` +
        `<a href="${esc(rec.id)}.html"><strong>Open full page with figures, reproduction &amp; ${evCount} evidence files →</strong></a>` +
      `</div>`;
    reader.scrollTop = 0;
  }

  function renderLoadState(item, failed = false) {
    if (!reader) return;
    const title = item.querySelector('.nb-item-title')?.textContent || item.dataset.id;
    const href = `${encodeURIComponent(item.dataset.id)}.html`;
    reader.setAttribute('aria-busy', String(!failed));
    reader.innerHTML =
      `<div class="nb-reader-head"><div><h2>${esc(title)}</h2>` +
      `<p role="${failed ? 'alert' : 'status'}">${failed
        ? 'This experiment could not be loaded here. Open its full page to read the record and evidence.'
        : 'Loading experiment…'}</p></div>` +
      `<a class="nb-btn" href="${esc(href)}">Full page &amp; evidence →</a></div>`;
    reader.scrollTop = 0;
  }

  async function selectItem(item) {
    const version = ++selectionVersion;
    const id = item.dataset.id;
    items.forEach((it) => it.classList.toggle('is-selected', it === item));
    if (cache.has(id)) {
      renderRecord(item, cache.get(id));
      return;
    }
    renderLoadState(item);
    try {
      const r = await fetch(`records/${encodeURIComponent(id)}.json`);
      if (!r.ok) throw new Error(`Record request failed: ${r.status}`);
      const rec = await r.json();
      cache.set(id, rec);
      // Older requests may finish after a new selection, including a cached
      // selection. Keep their result for later, without replacing this reader.
      if (version === selectionVersion) renderRecord(item, rec);
    } catch (_) {
      if (version === selectionVersion) renderLoadState(item, true);
    }
  }

  items.forEach((item) => {
    item.addEventListener('click', (ev) => {
      // Let middle-click / Ctrl-click / Cmd-click open the dedicated page in a new tab naturally
      if (ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.button === 1) return;
      ev.preventDefault();
      selectItem(item);
    });
  });

  // Honor #track-<slug> hash links from experiment pages
  if (location.hash && location.hash.startsWith('#track-')) {
    const slug = location.hash.slice('#track-'.length);
    if (groups.some((g) => g.dataset.track === slug)) {
      activeTrack = slug;
    }
  }
  applyFilters();
})();
