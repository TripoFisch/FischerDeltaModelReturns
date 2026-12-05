"""Build the public, browser-readable experiment notebook (standard library only).

Edit docs/lab-notebook/entries/*.json, then run this file. --check rejects stale
pages or missing evidence in CI. No model execution or network access is needed.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRIES = Path("docs/lab-notebook/entries")
OUT = Path("ui/public/lab-notebook")
REPO = "https://github.com/TripoFisch/FischerDeltaModelReturns"
TEXT = ("id", "title", "date", "phase", "status", "summary", "question",
        "physics", "prediction", "decision")
LISTS = ("method", "measured", "results", "limitations", "reproduction")
# Explicit negative verdicts take precedence over legacy prose classification.
# Existing records without this optional field retain their original labels.
PHYSICS_VERDICTS = {"withheld": ("Withheld", "b-warn"), "rejected": ("Rejected", "b-bad")}
SECTIONS = (("question", "Question"), ("method", "What we did"),
            ("measured", "What we measured"), ("results", "What happened"),
            ("physics", "Physical assessment"), ("prediction", "Predictive assessment"),
            ("decision", "Decision"), ("limitations", "Limits and open questions"),
            ("reproduction", "How to reproduce"))
BODY_LEFT = (("question", "Question"), ("method", "What we did"), ("measured", "What we measured"))
BODY_RIGHT = (("results", "What happened"), ("limitations", "Limits & open questions"), ("reproduction", "How to reproduce"))

# Organize raw entry phases into 6 clean science tracks ordered from whole-system synthesis
# downstream from rivers to ocean. Unknown future phases automatically form their own track.
TRACKS: tuple[tuple[str, str, str, tuple[str, ...]], ...] = (
    ("overview", "Start here: Synthesis", "Where the whole model works and fails",
     ("Whole-system quality assessment",)),
    ("rivers", "Rivers & storage", "Sacramento routing, storage & audits",
     ("River budgets and transport", "Rivers: connected storage and managed transfers")),
    ("weather", "Weather & runoff", "Soil storage, drainage, radar & GEFS",
     ("Weather and runoff",)),
    ("delta", "Delta salinity", "Conservation, init, Martinez & Emmaton",
     ("Delta salinity", "Delta: transport implementation and observation operators")),
    ("bay", "Bay & coast", "Bay currents, crossings & offshore checks",
     ("Bay and offshore evidence assessment", "Bay and coastal interfaces")),
    ("verification", "Verification & coupling", "Contests, HEFS, phase joins & restarts",
     ("Forecast verification", "Coupling and restart")),
)
SPOTLIGHT_ID = "20261204-model-quality-by-type"

CSS = """
*{box-sizing:border-box}
:root{
 --nb-bg:#eef2f5;--nb-surface:#ffffff;--nb-subtle:#f3f6f8;--nb-border:#c8d4dc;--nb-border-soft:#dfe7ec;
 --nb-ink:#111b21;--nb-muted:#4c5d67;--nb-accent:#1c5f46;--nb-accent-soft:#e1f0e8;
 --nb-teal:#0b6175;--nb-teal-soft:#e1f0f4;--nb-warn:#944e00;--nb-warn-soft:#fdf0dc;
 --nb-bad:#9e2a12;--nb-bad-soft:#fbe7e2;--nb-radius:6px
}
html{font-size:13.5px}
body{margin:0;font:13.5px/1.42 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--nb-bg);color:var(--nb-ink)}
a{color:var(--nb-teal);text-decoration:none}
a:hover{text-decoration:underline;text-underline-offset:2px}
code{font:11.5px/1.35 ui-monospace,SFMono-Regular,Consolas,monospace;background:var(--nb-subtle);padding:1px 4px;border-radius:3px;overflow-wrap:anywhere}

/* Slim edge-to-edge top bar */
.nb-nav{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;
 padding:6px 16px;background:#15232c;color:#e6eef2;border-bottom:2px solid var(--oscilloscope-deep,#3B783D)}
.nb-nav-left,.nb-nav-right{display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.nb-brand{font-weight:700;font-size:13.5px;color:#fff;letter-spacing:-.01em;display:inline-flex;align-items:center;gap:7px}
.nb-brand-dot{width:8px;height:8px;border-radius:50%;background:#72B273;display:inline-block}
.nb-nav a{color:#c7dce6;font-size:12px;font-weight:500}
.nb-nav a:hover,.nb-nav a.active{color:#fff}
.nb-nav-stats{font-size:11.5px;color:#9eb7c4;display:inline-flex;gap:8px;align-items:center}
.nb-nav-stats strong{color:#fff;font-weight:600}

main{width:100%;max-width:none;margin:0;padding:8px 16px 12px}
footer{padding:7px 16px;border-top:1px solid var(--nb-border);font-size:11.5px;color:var(--nb-muted);
 display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;background:var(--nb-surface)}

/* Badges */
.b{display:inline-flex;align-items:center;padding:0 6px;border-radius:999px;font-size:10.5px;font-weight:600;white-space:nowrap;border:1px solid transparent;line-height:1.55}
.b-good{background:var(--nb-accent-soft);color:var(--nb-accent);border-color:#b3d6c4}
.b-info{background:var(--nb-teal-soft);color:var(--nb-teal);border-color:#b3d5de}
.b-warn{background:var(--nb-warn-soft);color:var(--nb-warn);border-color:#ebd0a7}
.b-bad{background:var(--nb-bad-soft);color:var(--nb-bad);border-color:#e6bdb4}
.b-muted{background:var(--nb-subtle);color:var(--nb-muted);border-color:var(--nb-border)}

/* Track selector strip (6 horizontal cards across full width) */
.nb-tracks-bar{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:7px;margin-bottom:8px}
.nb-tcard{display:flex;flex-direction:column;gap:2px;padding:7px 10px;background:var(--nb-surface);
 border:1px solid var(--nb-border);border-top:3px solid var(--nb-border);border-radius:var(--nb-radius);
 text-align:left;cursor:pointer;color:var(--nb-ink);font:inherit;text-decoration:none}
.nb-tcard:hover{border-color:var(--nb-teal);border-top-color:var(--nb-teal);background:#f9fcfd;text-decoration:none}
.nb-tcard.is-active{border-color:#15232c;border-top-color:var(--nb-accent);background:#eaf4ef}
.nb-tcard-top{display:flex;align-items:center;justify-content:space-between;gap:6px}
.nb-tcard-name{font-size:12.5px;font-weight:700;line-height:1.2;color:var(--nb-ink)}
.nb-tcard-ct{font-size:11px;font-weight:700;padding:0 6px;border-radius:999px;background:var(--nb-subtle);color:var(--nb-teal);border:1px solid var(--nb-border)}
.nb-tcard.is-active .nb-tcard-ct{background:var(--nb-accent);color:#fff;border-color:var(--nb-accent)}
.nb-tcard-desc{font-size:11px;color:var(--nb-muted);line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}

/* Full-width 2-pane workbench (fits viewport height on desktop — zero 99-year scrolling) */
.nb-workbench{display:grid;grid-template-columns:minmax(420px,43%) minmax(0,57%);gap:10px;align-items:stretch}
@media(min-width:1100px){
 .nb-workbench{height:calc(100vh - 150px);min-height:520px}
 .nb-list-pane,.nb-reader-pane{height:100%;overflow-y:auto}
}

/* Left pane: search + compact categorized index */
.nb-list-pane{background:var(--nb-surface);border:1px solid var(--nb-border);border-radius:var(--nb-radius);
 display:flex;flex-direction:column;min-width:0}
.nb-list-controls{position:sticky;top:0;z-index:10;background:#f5f8fa;border-bottom:1px solid var(--nb-border);
 padding:6px 8px;display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.nb-search{flex:1 1 160px;min-width:130px;padding:4px 8px;font:12.5px/1.3 inherit;
 border:1px solid var(--nb-border);border-radius:4px;background:#fff;color:var(--nb-ink)}
.nb-search:focus{outline:2px solid var(--nb-teal);border-color:var(--nb-teal)}
.nb-select{padding:4px 6px;font:11.5px/1.3 inherit;border:1px solid var(--nb-border);border-radius:4px;background:#fff;color:var(--nb-ink)}
.nb-all-btn{padding:4px 8px;font:11.5px/1.3 inherit;font-weight:600;border:1px solid var(--nb-border);border-radius:4px;
 background:#fff;color:var(--nb-ink);cursor:pointer}
.nb-all-btn.is-active{background:#15232c;border-color:#15232c;color:#fff}
.nb-count{font-size:11.5px;color:var(--nb-muted);white-space:nowrap;margin-left:auto}

.nb-groups{padding:4px 6px 8px;display:flex;flex-direction:column;gap:5px}
details.nb-group{border:1px solid var(--nb-border-soft);border-radius:5px;overflow:hidden;background:#fff}
details.nb-group>summary{list-style:none;cursor:pointer;padding:5px 9px;background:#edf2f5;
 font-size:12px;font-weight:700;color:var(--nb-ink);display:flex;align-items:center;justify-content:space-between;gap:8px;
 border-bottom:1px solid transparent}
details.nb-group[open]>summary{border-bottom-color:var(--nb-border-soft)}
details.nb-group>summary::-webkit-details-marker{display:none}
.nb-grp-arrow{font-size:10px;color:var(--nb-muted);margin-right:4px}
details.nb-group:not([open]) .nb-grp-arrow::before{content:"▸"}
details.nb-group[open] .nb-grp-arrow::before{content:"▾"}

.nb-item{display:flex;flex-direction:column;gap:3px;padding:6px 9px;border-bottom:1px solid var(--nb-border-soft);
 border-left:3px solid transparent;cursor:pointer;background:#fff}
.nb-item:last-child{border-bottom:0}
.nb-item:hover{background:#f5fafb}
.nb-item.is-selected{background:#eaf4f7;border-left-color:var(--nb-teal)}
.nb-item-top{display:flex;align-items:baseline;justify-content:space-between;gap:8px}
.nb-item-title{font-weight:700;font-size:12.5px;line-height:1.25;color:var(--nb-ink)}
.nb-item.is-selected .nb-item-title{color:var(--nb-teal)}
.nb-item-date{font-size:11px;color:var(--nb-muted);white-space:nowrap}
.nb-item-badges{display:flex;align-items:center;gap:4px;flex-wrap:wrap}
.nb-empty{display:none;padding:18px;text-align:center;color:var(--nb-muted);font-size:12.5px}

/* Right pane: live inline experiment reader */
.nb-reader-pane{background:var(--nb-surface);border:1px solid var(--nb-border);border-radius:var(--nb-radius);
 padding:12px 15px;min-width:0;display:flex;flex-direction:column;gap:9px}
.nb-reader-head{border-bottom:1px solid var(--nb-border-soft);padding-bottom:8px;
 display:flex;align-items:flex-start;justify-content:space-between;gap:12px}
.nb-reader-head>div{flex:1;min-width:0}
.nb-reader-crumb{font-size:11px;color:var(--nb-muted);margin:0 0 2px;display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.nb-reader-head h1,.nb-reader-head h2{margin:0 0 4px;font-size:17.5px;line-height:1.2;letter-spacing:-.015em;color:var(--nb-ink)}
.nb-reader-summary{margin:0;font-size:13px;color:#283943;line-height:1.4}
.nb-btn{display:inline-flex;align-items:center;gap:4px;white-space:nowrap;padding:5px 10px;border-radius:5px;
 background:var(--nb-accent);color:#fff;font-size:12px;font-weight:600;border:1px solid var(--nb-accent)}
.nb-btn:hover{background:#154a36;color:#fff;text-decoration:none}

.nb-verdicts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.nb-verdict{background:#fbfdfe;border:1px solid var(--nb-border-soft);border-top:3px solid var(--nb-teal);
 border-radius:5px;padding:7px 9px}
.nb-verdict.v-phy{border-top-color:var(--nb-accent)}
.nb-verdict.v-prd{border-top-color:var(--nb-teal)}
.nb-verdict.v-dec{border-top-color:#15232c;background:#f4faf7}
.nb-verdict-head{display:flex;align-items:center;justify-content:space-between;gap:6px;margin-bottom:3px}
.nb-verdict h3,.nb-verdict h2{margin:0;font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:var(--nb-muted)}
.nb-verdict p{margin:0;font-size:12.5px;line-height:1.38;color:var(--nb-ink)}

.nb-reader-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;align-items:start}
.nb-rbox{background:#fafcfd;border:1px solid var(--nb-border-soft);border-radius:5px;padding:8px 10px}
.nb-rbox h3{margin:0 0 4px;font-size:12px;font-weight:700;color:var(--nb-ink);border-bottom:1px solid var(--nb-border-soft);padding-bottom:3px}
.nb-rbox p{margin:0 0 5px;font-size:12.5px;line-height:1.42;color:#22303a}
.nb-rbox p:last-child{margin-bottom:0}
.nb-reader-foot{margin-top:auto;padding-top:7px;border-top:1px solid var(--nb-border-soft);
 display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;font-size:12px;color:var(--nb-muted)}

/* Dedicated experiment page (<id>.html) — full-width workbench */
.nb-entry-shell{display:grid;grid-template-columns:250px minmax(0,1fr);gap:12px;align-items:start}
.nb-aside{position:sticky;top:8px;background:var(--nb-surface);border:1px solid var(--nb-border);border-radius:var(--nb-radius);
 padding:8px;font-size:12px;max-height:calc(100vh - 20px);overflow-y:auto}
.nb-aside-back{display:block;font-weight:700;padding:4px 6px;border-radius:4px;background:var(--nb-subtle);color:var(--nb-ink);margin-bottom:6px}
.nb-aside h3{margin:8px 0 3px;font-size:10.5px;text-transform:uppercase;letter-spacing:.07em;color:var(--nb-muted);padding-left:6px}
.nb-aside ul{list-style:none;margin:0;padding:0}
.nb-aside li a{display:block;padding:3px 6px;border-radius:4px;color:#273842;line-height:1.28}
.nb-aside li a:hover{background:var(--nb-subtle);text-decoration:none}
.nb-aside li a.is-here{background:var(--nb-teal-soft);color:var(--nb-teal);font-weight:700}

.nb-article{min-width:0;display:flex;flex-direction:column;gap:8px}
.nb-entry-head{background:var(--nb-surface);border:1px solid var(--nb-border);border-radius:var(--nb-radius);padding:10px 14px}
.nb-entry-head h1{margin:0 0 4px;font-size:19.5px;line-height:1.2;letter-spacing:-.02em}
.nb-entry-lead{margin:0;font-size:13px;color:#293943;line-height:1.42}

.nb-prose-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;align-items:start}
.nb-prose-col{display:flex;flex-direction:column;gap:8px;min-width:0}
.nb-box{background:var(--nb-surface);border:1px solid var(--nb-border);border-radius:var(--nb-radius);padding:9px 12px;scroll-margin-top:8px}
.nb-box h2{margin:0 0 5px;font-size:13px;font-weight:700;color:var(--nb-ink);border-bottom:1px solid var(--nb-border-soft);padding-bottom:3px}
.nb-box p{margin:0 0 6px;font-size:13px;line-height:1.45;color:#22303a}
.nb-box p:last-child{margin-bottom:0}
.nb-repro p{font-size:12px;color:#2c3b46}

.nb-figures{display:grid;grid-template-columns:repeat(auto-fit,minmax(360px,1fr));gap:8px}
.nb-figures figure{margin:0;background:var(--nb-surface);border:1px solid var(--nb-border);border-radius:var(--nb-radius);padding:7px}
.nb-figures img{display:block;max-width:100%;max-height:400px;width:auto;margin:auto}
.nb-figures figcaption{font-size:11.5px;color:var(--nb-muted);margin-top:4px}

.nb-meta-grid{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:8px;align-items:start}
table.nb-ev-table{width:100%;border-collapse:collapse;font-size:12px}
table.nb-ev-table th,table.nb-ev-table td{text-align:left;padding:4px 7px;border-bottom:1px solid var(--nb-border-soft);vertical-align:top}
table.nb-ev-table th{font-size:10.5px;text-transform:uppercase;letter-spacing:.05em;color:var(--nb-muted);background:#f7fafb}
table.nb-ev-table tr:last-child td{border-bottom:0}
.nb-hist-list{list-style:none;margin:0;padding:0;font-size:12px}
.nb-hist-list li{padding:3px 0;border-bottom:1px solid var(--nb-border-soft)}
.nb-hist-list li:last-child{border-bottom:0}
.nb-pager{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;
 background:var(--nb-surface);border:1px solid var(--nb-border);border-radius:var(--nb-radius);padding:7px 12px;font-size:12px;font-weight:600}

/* Coverage page */
.nb-cov-head{background:var(--nb-surface);border:1px solid var(--nb-border);border-radius:var(--nb-radius);padding:9px 13px;
 display:flex;align-items:baseline;justify-content:space-between;gap:12px;flex-wrap:wrap}
.nb-cov-head h1{margin:0;font-size:18px}
.nb-cov-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:8px;margin-top:8px}
.nb-cov-card{background:var(--nb-surface);border:1px solid var(--nb-border);border-radius:var(--nb-radius);padding:9px 11px}
.nb-cov-card h2{margin:0 0 3px;font-size:13.5px}
.nb-cov-card p{margin:0;font-size:12.5px;color:#33434d;line-height:1.4}

@media(max-width:1280px){
 .nb-tracks-bar{grid-template-columns:repeat(3,minmax(0,1fr))}
 .nb-verdicts{grid-template-columns:1fr}
 .nb-reader-grid{grid-template-columns:1fr}
}
@media(max-width:1099px){
 .nb-workbench{grid-template-columns:1fr}
 .nb-prose-grid,.nb-meta-grid{grid-template-columns:1fr}
}
@media(max-width:860px){
 .nb-tracks-bar{grid-template-columns:repeat(2,minmax(0,1fr))}
 .nb-entry-shell{grid-template-columns:1fr}
 .nb-aside{position:static;max-height:none}
}
@media print{
 .nb-nav,.nb-tracks-bar,.nb-list-controls,.nb-aside,.nb-pager{display:none!important}
 body{background:#fff;font-size:10.5pt}
 .nb-workbench{display:block;height:auto}
 .nb-box,.nb-verdict{break-inside:avoid}
 a{color:inherit}
}
"""

JS = """(() => {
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

  async function selectItem(item) {
    const id = item.dataset.id;
    items.forEach((it) => it.classList.toggle('is-selected', it === item));
    if (cache.has(id)) {
      renderRecord(item, cache.get(id));
      return;
    }
    try {
      const r = await fetch(`records/${encodeURIComponent(id)}.json`);
      if (!r.ok) return;
      const rec = await r.json();
      cache.set(id, rec);
      renderRecord(item, rec);
    } catch (_) {}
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
"""


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def evidence_file(root: Path, value: str) -> Path:
    path = (root / value).resolve()
    if not path.is_relative_to(root.resolve()) or not value.startswith(("docs/", "tools/", "python/", "regions/", "crates/")):
        raise ValueError(f"Evidence must be a repository science file: {value}")
    if not path.is_file():
        raise ValueError(f"Missing evidence: {value}")
    return path


def validate(entry: dict, path: Path, root: Path) -> None:
    for key in TEXT:
        if not isinstance(entry.get(key), str) or not entry[key].strip():
            raise ValueError(f"{path}: missing text {key}")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", entry["id"]) or path.stem != entry["id"]:
        raise ValueError(f"{path}: id must match filename and be a URL slug")
    date.fromisoformat(entry["date"])
    if entry["status"] not in {"completed", "running", "blocked"}:
        raise ValueError(f"{path}: unknown status")
    if "physics_verdict" in entry and (
        not isinstance(entry["physics_verdict"], str) or entry["physics_verdict"] not in PHYSICS_VERDICTS
    ):
        raise ValueError(f"{path}: physics_verdict must be withheld or rejected")
    for key in LISTS:
        if not isinstance(entry.get(key), list) or not entry[key] or not all(isinstance(x, str) and x.strip() for x in entry[key]):
            raise ValueError(f"{path}: {key} must contain nonempty paragraphs")
    if not entry.get("evidence") or not entry.get("history"):
        raise ValueError(f"{path}: evidence and dated history are required")
    for item in entry["evidence"]:
        if not item.get("label"):
            raise ValueError(f"{path}: evidence needs a label")
        evidence_file(root, item["path"])
    for item in entry["history"]:
        date.fromisoformat(item["date"])
        if not item.get("note"):
            raise ValueError(f"{path}: history needs a note")
    if "source_commit" in entry and not re.fullmatch(r"[0-9a-f]{40}", entry["source_commit"]):
        raise ValueError(f"{path}: source_commit must be the full tested commit")


def classify_physics(txt: str) -> tuple[str, str]:
    t = txt.lower()
    if any(k in t for k in ("suspect", "inadequate", "does not close", "unresolved", "no eligible")):
        return ("Gap / Mixed", "b-warn")
    if any(k in t for k in ("repaired", "repairs", "fix", "improved", "conserves", "conservative",
                            "consistent", "causal", "preserv", "plausible", "real dwr", "sound")):
        return ("Sound / Kept", "b-good")
    return ("Diagnostic", "b-info")


def classify_prediction(txt: str) -> tuple[str, str]:
    t = txt.lower()
    if any(k in t for k in ("failed this quality gate", "worse in every", "worsened", "increases february rmse")):
        return ("Regression / Fail", "b-bad")
    if any(k in t for k in ("no gain", "no material", "no new observed", "no forecast improvement",
                            "no field forecast", "no independent", "not established", "no measured accuracy",
                            "no broad predictive", "broad superiority is not", "not scored", "not an independently")):
        if any(k in t for k in ("useful", "small absolute", "modest", "local", "improved from", "materially improve")):
            return ("Local / Mixed", "b-warn")
        return ("No gain / N/A", "b-muted")
    if any(k in t for k in ("local improvements", "useful short-lead", "materially improve", "improved", "modest gain")):
        return ("Local / Mixed", "b-warn")
    return ("Diagnostic", "b-info")


def physics_badge(entry: dict) -> tuple[str, str]:
    if "physics_verdict" in entry:
        return PHYSICS_VERDICTS[entry["physics_verdict"]]
    return classify_physics(entry["physics"])


def classify_decision(txt: str) -> tuple[str, str, str]:
    t = txt.lower()
    if "do not promote" in t or "not promote" in t:
        return ("Do not promote", "b-bad", "no-promote")
    if any(k in t for k in ("prioritize", "next declare", "verify", "continue investigating", "experimental")):
        if any(k in t for k in ("retain", "keep")):
            return ("Retain (research)", "b-info", "retain")
        return ("Follow-up", "b-warn", "followup")
    if any(k in t for k in ("retain", "keep")):
        return ("Retain / Keep", "b-good", "retain")
    return ("Follow-up", "b-warn", "followup")


def status_badge(status: str) -> str:
    cls = {"completed": "b-good", "running": "b-warn", "blocked": "b-bad"}.get(status, "b-muted")
    return f'<span class="b {cls}">{esc(status)}</span>'


def track_for_phase(phase: str) -> tuple[str, str, str]:
    for slug, title, desc, phases in TRACKS:
        if phase in phases:
            return slug, title, desc
    slug = re.sub(r"[^a-z0-9]+", "-", phase.lower()).strip("-") or "other"
    return slug, phase, ""


def shell(title: str, body: str, nav_stats: str = "", active: str = "index", scripts: str = "") -> str:
    idx_cls = ' class="active"' if active == "index" else ""
    cov_cls = ' class="active"' if active == "coverage" else ""
    stats_html = f'<span class="nb-nav-stats">{nav_stats}</span>' if nav_stats else ""
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · Sturgeon lab notebook</title><link rel="stylesheet" href="palette.css"><link rel="stylesheet" href="notebook.css"></head>
<body><nav class="nb-nav" aria-label="Site">
<div class="nb-nav-left"><a class="nb-brand" href="index.html"><span class="nb-brand-dot" aria-hidden="true"></span>Sturgeon · Lab Notebook</a><a href="/sturgeon/">← Sturgeon</a><a href="index.html"{idx_cls}>Workbench</a><a href="coverage.html"{cov_cls}>Coverage</a><a href="/sturgeon/bay-delta/">Explore model</a><a href="/sturgeon/bay-delta/validation/">Forecast scorecard</a></div>
<div class="nb-nav-right">{stats_html}</div></nav>
<main>{body}</main><footer><span>Sturgeon · Research experiments &amp; decisions. Physics verdict ≠ forecast verdict; completed ≠ deployed.</span><span><a href="coverage.html">Coverage &amp; backfill</a> · <a href="manifest.json">Evidence manifest (SHA-256)</a></span></footer>{scripts}</body></html>
'''


def build(root: Path = ROOT) -> dict[str, bytes]:
    files = {
        "notebook.css": CSS.encode(),
        "notebook.js": JS.encode(),
        "palette.css": (root / "ui/public/palette.css").read_bytes(),
    }
    entries: list[dict] = []
    manifest: list[dict] = []
    entry_meta: dict[str, dict] = {}

    for path in sorted((root / ENTRIES).glob("*.json")):
        raw = path.read_bytes()
        entry = json.loads(raw)
        validate(entry, path, root)
        entries.append(entry)
        record_name = f"records/{entry['id']}.json"
        files[record_name] = raw
        record = {"id": entry["id"], "record_sha256": digest(raw), "evidence": []}
        evidence_rows = []
        figures = []
        for item in entry["evidence"]:
            source = evidence_file(root, item["path"])
            data = source.read_bytes()
            sha = digest(data)
            # Supporting prose and code are readable as plain text in any browser.
            suffix = ".txt" if source.suffix in {".md", ".py", ".toml", ".sh", ".rs"} else ""
            public = f"evidence/{sha[:16]}/{source.name}{suffix}"
            if len(data) > 8_000_000:
                raise ValueError(f"Use a compact public receipt, not a large archive: {source}")
            if source.suffix not in {".md", ".json", ".toml", ".py", ".sh", ".rs", ".png", ".csv", ".txt", ".gz", ".npz"}:
                raise ValueError(f"Unsupported public evidence type: {source}")
            files[public] = data
            record["evidence"].append({"source": item["path"], "url": public, "sha256": sha})
            ext_tag = source.suffix.lstrip(".").upper() or "FILE"
            evidence_rows.append(
                f'<tr><td><span class="b b-muted">{esc(ext_tag)}</span> <a href="{esc(public)}">{esc(item["label"])}</a></td>'
                f'<td><code>{esc(item["path"])}</code></td></tr>'
            )
            if source.suffix == ".png":
                figures.append(
                    f'<figure><img src="{esc(public)}" alt="{esc(item["label"])}" loading="lazy">'
                    f'<figcaption>{esc(item["label"])}</figcaption></figure>'
                )
        manifest.append(record)
        entry_meta[entry["id"]] = {
            "raw_sha": digest(raw),
            "record_name": record_name,
            "evidence_rows": evidence_rows,
            "figures": figures,
            "evidence_count": len(entry["evidence"]),
            "track": track_for_phase(entry["phase"]),
            "phy": physics_badge(entry),
            "prd": classify_prediction(entry["prediction"]),
            "dec": classify_decision(entry["decision"]),
        }

    if not entries:
        raise ValueError("The notebook needs at least one experiment record")

    entries.sort(key=lambda e: (e["date"], e["id"]), reverse=True)

    # Group entries into ordered tracks
    ordered_tracks: list[tuple[str, str, str, list[dict]]] = []
    seen_slugs: set[str] = set()
    for slug, title, desc, _ in TRACKS:
        items = [e for e in entries if entry_meta[e["id"]]["track"][0] == slug]
        if items:
            ordered_tracks.append((slug, title, desc, items))
            seen_slugs.add(slug)
    for e in entries:
        slug, title, desc = entry_meta[e["id"]]["track"]
        if slug not in seen_slugs:
            items = [x for x in entries if entry_meta[x["id"]]["track"][0] == slug]
            ordered_tracks.append((slug, title, desc, items))
            seen_slugs.add(slug)

    completed_n = sum(1 for e in entries if e["status"] == "completed")
    running_n = sum(1 for e in entries if e["status"] == "running")
    blocked_n = sum(1 for e in entries if e["status"] == "blocked")
    status_bits = f'<strong>{len(entries)}</strong> experiments · <strong>{completed_n}</strong> completed'
    if running_n:
        status_bits += f' · <strong>{running_n}</strong> running'
    if blocked_n:
        status_bits += f' · <strong>{blocked_n}</strong> blocked'
    status_bits += f' · <strong>{len(ordered_tracks)}</strong> tracks'

    # Render individual experiment pages with sibling track navigation
    for slug, track_title, _, track_items in ordered_tracks:
        for idx, entry in enumerate(track_items):
            m = entry_meta[entry["id"]]
            phy_lbl, phy_cls = m["phy"]
            prd_lbl, prd_cls = m["prd"]
            dec_lbl, dec_cls, _ = m["dec"]

            here_class = ' class="is-here"'
            sib_links = "".join(
                f'<li><a href="{e["id"]}.html"{here_class if e["id"] == entry["id"] else ""}>{esc(e["title"])}</a></li>'
                for e in track_items
            )
            page_links = "".join(
                f'<li><a href="#{key}">{lbl}</a></li>'
                for key, lbl in (*BODY_LEFT, *BODY_RIGHT, ("evidence", f"Evidence ({m['evidence_count']})"), ("history", "Record history"))
            )
            aside = (
                f'<aside class="nb-aside" aria-label="Experiment navigation">'
                f'<a class="nb-aside-back" href="index.html#track-{slug}">← Lab workbench ({len(entries)})</a>'
                f'<h3>On this page</h3><ul>{page_links}</ul>'
                f'<h3>{esc(track_title)} ({len(track_items)})</h3><ul>{sib_links}</ul>'
                f'</aside>'
            )

            commit_html = (
                f' · <a href="{REPO}/commit/{entry["source_commit"]}"><code>{entry["source_commit"][:10]}</code> ↗</a>'
                if entry.get("source_commit") else ""
            )
            head = (
                f'<header class="nb-entry-head">'
                f'<p class="nb-reader-crumb"><a href="index.html">Lab notebook</a> / <a href="index.html#track-{slug}">{esc(track_title)}</a>'
                f' · {esc(entry["date"])} · {status_badge(entry["status"])} · <code>{esc(entry["id"])}</code>{commit_html}</p>'
                f'<h1>{esc(entry["title"])}</h1>'
                f'<p class="nb-entry-lead">{esc(entry["summary"])}</p>'
                f'</header>'
            )

            verdicts = (
                f'<section class="nb-verdicts" aria-label="Verdicts and decision">'
                f'<div class="nb-verdict v-phy" id="physics"><div class="nb-verdict-head"><h2>Physical verdict</h2><span class="b {phy_cls}">{esc(phy_lbl)}</span></div><p>{esc(entry["physics"])}</p></div>'
                f'<div class="nb-verdict v-prd" id="prediction"><div class="nb-verdict-head"><h2>Predictive verdict</h2><span class="b {prd_cls}">{esc(prd_lbl)}</span></div><p>{esc(entry["prediction"])}</p></div>'
                f'<div class="nb-verdict v-dec" id="decision"><div class="nb-verdict-head"><h2>Decision</h2><span class="b {dec_cls}">{esc(dec_lbl)}</span></div><p>{esc(entry["decision"])}</p></div>'
                f'</section>'
            )

            def render_box(key: str, lbl: str) -> str:
                val = entry[key]
                prose = "".join(f"<p>{esc(x)}</p>" for x in val) if isinstance(val, list) else f"<p>{esc(val)}</p>"
                extra = " nb-repro" if key == "reproduction" else ""
                return f'<section class="nb-box{extra}" id="{key}"><h2>{esc(lbl)}</h2>{prose}</section>'

            figs_html = f'<div class="nb-figures">{"".join(m["figures"])}</div>' if m["figures"] else ""
            prose_grid = (
                f'<div class="nb-prose-grid">'
                f'<div class="nb-prose-col">{"".join(render_box(k, l) for k, l in BODY_LEFT)}</div>'
                f'<div class="nb-prose-col">{"".join(render_box(k, l) for k, l in BODY_RIGHT)}</div>'
                f'</div>'
            )

            hist_items = "".join(
                f'<li><strong>{esc(x["date"])}</strong> — {esc(x["note"])}</li>'
                for x in entry["history"]
            )
            source_line = (
                f'<p>Tested commit: <a href="{REPO}/commit/{entry["source_commit"]}"><code>{entry["source_commit"]}</code> ↗</a></p>'
                if entry.get("source_commit") else ""
            )
            meta_grid = (
                f'<div class="nb-meta-grid">'
                f'<section class="nb-box" id="evidence"><h2>Evidence files ({m["evidence_count"]})</h2>'
                f'<table class="nb-ev-table"><thead><tr><th>File</th><th>Repository path</th></tr></thead>'
                f'<tbody>{"".join(m["evidence_rows"])}</tbody></table></section>'
                f'<section class="nb-box" id="history"><h2>Record history &amp; provenance</h2>'
                f'<ul class="nb-hist-list">{hist_items}</ul>{source_line}'
                f'<p style="margin-top:6px"><a href="{m["record_name"]}">Download JSON record</a> · SHA-256 <code>{m["raw_sha"][:16]}…</code></p>'
                f'</section></div>'
            )

            prev_link = f'<a href="{track_items[idx - 1]["id"]}.html">← {esc(track_items[idx - 1]["title"])}</a>' if idx > 0 else '<span></span>'
            next_link = f'<a href="{track_items[idx + 1]["id"]}.html">{esc(track_items[idx + 1]["title"])} →</a>' if idx + 1 < len(track_items) else '<span></span>'
            pager = f'<nav class="nb-pager" aria-label="Track navigation">{prev_link}<a href="index.html#track-{slug}">All in {esc(track_title)}</a>{next_link}</nav>'

            article = f'<div class="nb-article">{head}{verdicts}{figs_html}{prose_grid}{meta_grid}{pager}</div>'
            files[f'{entry["id"]}.html'] = shell(entry["title"], f'<div class="nb-entry-shell">{aside}{article}</div>', nav_stats=status_bits, active="entry").encode()

    # Build full-width 6-track selector strip + 2-pane Master-Detail Workbench
    spotlight = next((e for e in entries if e["id"] == SPOTLIGHT_ID), entries[0])
    sm = entry_meta[spotlight["id"]]

    track_cards = []
    for slug, title, desc, items in ordered_tracks:
        track_cards.append(
            f'<a class="nb-tcard" href="#track-{slug}" data-track="{slug}">'
            f'<div class="nb-tcard-top"><span class="nb-tcard-name">{esc(title)}</span>'
            f'<span class="nb-tcard-ct">{len(items)}</span></div>'
            f'<span class="nb-tcard-desc">{esc(desc)}</span></a>'
        )
    tracks_bar = f'<section class="nb-tracks-bar" aria-label="Science tracks">{"".join(track_cards)}</section>'

    controls = (
        f'<div class="nb-list-controls" role="search">'
        f'<input class="nb-search" id="nb-search" type="search" placeholder="Search {len(entries)} experiments (Martinez, GEFS, Sutter…)" aria-label="Search experiments">'
        f'<select class="nb-select" id="nb-outcome" aria-label="Filter by decision">'
        f'<option value="all">All decisions</option>'
        f'<option value="retain">Retained / kept</option>'
        f'<option value="no-promote">Do not promote</option>'
        f'<option value="followup">Follow-up / audit</option>'
        f'</select>'
        f'<button type="button" class="nb-all-btn is-active" id="nb-all-btn">All {len(entries)}</button>'
        f'<span class="nb-count" id="nb-count">{len(entries)} shown</span>'
        f'</div>'
    )

    groups_html = []
    for g_idx, (slug, title, _, items) in enumerate(ordered_tracks):
        rows = []
        for e in items:
            m = entry_meta[e["id"]]
            phy_lbl, phy_cls = m["phy"]
            prd_lbl, prd_cls = m["prd"]
            dec_lbl, dec_cls, dec_key = m["dec"]
            sel_cls = " is-selected" if e["id"] == spotlight["id"] else ""
            search_blob = esc(" ".join([e["id"], e["title"], e["phase"], e["summary"], e["physics"], e["prediction"], e["decision"]]).lower())
            rows.append(
                f'<div class="nb-item{sel_cls}" data-id="{esc(e["id"])}" data-search="{search_blob}" data-outcome="{dec_key}" '
                f'data-track-title="{esc(title)}" data-phy-lbl="{esc(phy_lbl)}" data-phy-cls="{phy_cls}" '
                f'data-prd-lbl="{esc(prd_lbl)}" data-prd-cls="{prd_cls}" data-dec-lbl="{esc(dec_lbl)}" data-dec-cls="{dec_cls}">'
                f'<div class="nb-item-top"><a class="nb-item-title" href="{e["id"]}.html">{esc(e["title"])}</a>'
                f'<span class="nb-item-date">{esc(e["date"])}</span></div>'
                f'<div class="nb-item-badges">'
                f'<span class="b {phy_cls}" title="Physics: {esc(e["physics"])}">Phy: {esc(phy_lbl)}</span>'
                f'<span class="b {prd_cls}" title="Forecast: {esc(e["prediction"])}">Fcst: {esc(prd_lbl)}</span>'
                f'<span class="b {dec_cls}">{esc(dec_lbl)}</span>'
                f'<span class="nb-item-date">· {m["evidence_count"]} files</span>'
                f'</div></div>'
            )
        # Keep Start Here + Rivers open initially; others collapsible with 1 click so left pane stays tidy
        open_attr = " open" if g_idx <= 1 else ""
        groups_html.append(
            f'<details class="nb-group" id="track-{slug}" data-track="{slug}"{open_attr}>'
            f'<summary><span><span class="nb-grp-arrow" aria-hidden="true"></span>{esc(title)}</span>'
            f'<span class="b b-muted nb-grp-ct">{len(items)}</span></summary>'
            f'{"".join(rows)}</details>'
        )

    left_pane = (
        f'<section class="nb-list-pane" aria-label="Experiment index">'
        f'{controls}'
        f'<div class="nb-groups">{"".join(groups_html)}</div>'
        f'<div class="nb-empty" id="nb-empty">No experiments match your filter.</div>'
        f'</section>'
    )

    # Pre-render the Start Here synthesis in the right reader pane (instant first paint + no-JS useful!)
    s_phy_lbl, s_phy_cls = sm["phy"]
    s_prd_lbl, s_prd_cls = sm["prd"]
    s_dec_lbl, s_dec_cls, _ = sm["dec"]
    s_track_title = sm["track"][1]
    s_commit = f' · <code>{spotlight["source_commit"][:10]}</code>' if spotlight.get("source_commit") else ""
    paras = lambda arr: "".join(f"<p>{esc(x)}</p>" for x in arr)
    right_pane = (
        f'<article class="nb-reader-pane" id="nb-reader" aria-label="Experiment reader">'
        f'<div class="nb-reader-head">'
        f'<div><p class="nb-reader-crumb"><span>{esc(s_track_title)}</span> · <span>{esc(spotlight["date"])}</span> · {status_badge(spotlight["status"])} · <span>{sm["evidence_count"]} evidence files</span>{s_commit}</p>'
        f'<h1><a href="{spotlight["id"]}.html">{esc(spotlight["title"])}</a></h1>'
        f'<p class="nb-reader-summary">{esc(spotlight["summary"])}</p></div>'
        f'<a class="nb-btn" href="{spotlight["id"]}.html">Full page &amp; evidence →</a>'
        f'</div>'
        f'<div class="nb-verdicts">'
        f'<div class="nb-verdict v-phy"><div class="nb-verdict-head"><h3>Physical verdict</h3><span class="b {s_phy_cls}">{esc(s_phy_lbl)}</span></div><p>{esc(spotlight["physics"])}</p></div>'
        f'<div class="nb-verdict v-prd"><div class="nb-verdict-head"><h3>Predictive verdict</h3><span class="b {s_prd_cls}">{esc(s_prd_lbl)}</span></div><p>{esc(spotlight["prediction"])}</p></div>'
        f'<div class="nb-verdict v-dec"><div class="nb-verdict-head"><h3>Decision</h3><span class="b {s_dec_cls}">{esc(s_dec_lbl)}</span></div><p>{esc(spotlight["decision"])}</p></div>'
        f'</div>'
        f'<div class="nb-reader-grid">'
        f'<div class="nb-prose-col">'
        f'<div class="nb-rbox"><h3>Question</h3><p>{esc(spotlight["question"])}</p></div>'
        f'<div class="nb-rbox"><h3>What we did &amp; measured</h3>{paras(spotlight["method"])}{paras(spotlight["measured"])}</div>'
        f'<div class="nb-rbox"><h3>Limits &amp; open questions</h3>{paras(spotlight["limitations"])}</div>'
        f'</div>'
        f'<div class="nb-prose-col">'
        f'<div class="nb-rbox"><h3>What happened</h3>{paras(spotlight["results"])}</div>'
        f'</div>'
        f'</div>'
        f'<div class="nb-reader-foot">'
        f'<span>Click any experiment on the left to read it here · ID: <code>{esc(spotlight["id"])}</code></span>'
        f'<a href="{spotlight["id"]}.html"><strong>Open full page with figures, reproduction &amp; {sm["evidence_count"]} evidence files →</strong></a>'
        f'</div></article>'
    )

    index_body = tracks_bar + f'<div class="nb-workbench">{left_pane}{right_pane}</div>'
    files["index.html"] = shell(
        "Experiments and decisions",
        index_body,
        nav_stats=status_bits,
        active="index",
        scripts='<script src="notebook.js" defer></script>',
    ).encode()

    coverage = (root / "docs/lab-notebook/coverage.json").read_bytes()
    groups = json.loads(coverage)
    cov_cards = "".join(
        f'<article class="nb-cov-card"><h2>{esc(group["area"])}</h2><p>{esc(group["status"])}</p></article>'
        for group in groups
    )
    cov_body = (
        '<header class="nb-cov-head"><div><h1>Notebook coverage &amp; backfill</h1>'
        '<span style="font-size:12.5px;color:var(--nb-muted)">Entries are a readable scientific record, not a count of individual software tests.</span></div>'
        '<a href="index.html" style="font-size:12.5px;font-weight:600">← Back to workbench</a></header>'
        f'<div class="nb-cov-grid">{cov_cards}</div>'
    )
    files["coverage.html"] = shell("Coverage and backfill", cov_body, nav_stats=status_bits, active="coverage").encode()
    files["coverage.json"] = coverage
    files["manifest.json"] = (json.dumps({"schema": 1, "entries": manifest, "coverage_sha256": digest(coverage),
                                          "files": {name: digest(data) for name, data in sorted(files.items())}}, indent=2) + "\n").encode()
    return files


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    expected = build()
    out = ROOT / OUT
    existing = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
    stale = existing - expected.keys()
    changed = [name for name, data in expected.items() if not (out / name).is_file() or (out / name).read_bytes() != data]
    if args.check:
        if stale or changed:
            raise SystemExit("Lab notebook out of date; run python tools/lab_notebook.py\n" + "\n".join(sorted(stale | set(changed))))
    else:
        # Only generator-owned files under this fixed public directory are removed.
        for name in stale:
            (out / name).unlink()
        for name, data in expected.items():
            path = out / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    print(f"Lab notebook: {len(expected)} files {'checked' if args.check else 'written'}")


if __name__ == "__main__":
    main()
