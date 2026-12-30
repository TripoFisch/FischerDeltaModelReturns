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
# Verdicts are reviewed scientific metadata, never inferred from favorable words
# in prose (which may be negated or describe a retained control, not a candidate).
PHYSICS_VERDICTS = {
    "supported": ("Checked mechanism", "b-good"),
    "limited": ("Limits / Mixed", "b-warn"),
    "diagnostic": ("Diagnostic", "b-info"),
    "withheld": ("Withheld", "b-warn"),
    "rejected": ("Rejected", "b-bad"),
}
PREDICTION_VERDICTS = {
    "not-evaluated": ("Not evaluated", "b-muted"),
    "no-gain": ("No demonstrated gain", "b-muted"),
    "mixed": ("Local / Mixed", "b-warn"),
    "regression": ("Regression / Fail", "b-bad"),
}
DECISION_VERDICTS = {
    "retain": ("Retain repair", "b-good", "retain"),
    "research": ("Research only", "b-info", "retain"),
    "reject": ("Do not promote", "b-bad", "no-promote"),
    "followup": ("Follow-up", "b-warn", "followup"),
}
VERDICTS = {"physics": PHYSICS_VERDICTS, "prediction": PREDICTION_VERDICTS,
            "decision": DECISION_VERDICTS}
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

CSS = (ROOT / "tools/notebook_assets/notebook.css").read_text(encoding="utf-8")

JS = (ROOT / "tools/notebook_assets/notebook.js").read_text(encoding="utf-8")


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
    for subject, choices in VERDICTS.items():
        key = f"{subject}_verdict"
        if not isinstance(entry.get(key), str) or entry[key] not in choices:
            raise ValueError(f"{path}: {key} must be one of {', '.join(choices)}")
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


def verdict_badge(entry: dict, subject: str) -> tuple:
    return VERDICTS[subject][entry[f"{subject}_verdict"]]


def render_box(entry: dict, key: str, label: str) -> str:
    value = entry[key]
    prose = "".join(f"<p>{esc(x)}</p>" for x in value) if isinstance(value, list) else f"<p>{esc(value)}</p>"
    extra = " nb-repro" if key == "reproduction" else ""
    return f'<section class="nb-box{extra}" id="{key}"><h2>{esc(label)}</h2>{prose}</section>'


def status_badge(status: str) -> str:
    cls = {"completed": "b-good", "running": "b-warn", "blocked": "b-bad"}.get(status, "b-muted")
    return f'<span class="b {cls}">{esc(status)}</span>'


def track_for_phase(phase: str) -> tuple[str, str, str]:
    for slug, title, desc, phases in TRACKS:
        if phase in phases:
            return slug, title, desc
    slug = re.sub(r"[^a-z0-9]+", "-", phase.lower()).strip("-") or "other"
    return slug, phase, ""


PUBLIC_ROOT = "https://tripofisch.com/sturgeon/lab-notebook/"


def discovery(title: str, page: str, summary: str) -> str:
    """Publish the same identity in HTML, sharing metadata and the static site map."""
    url = PUBLIC_ROOT + page
    name = f"{title} · Sturgeon lab notebook"
    description = " ".join(summary.split())
    if len(description) > 205:
        description = description[:202].rsplit(" ", 1)[0].rstrip(".,:") + "…"
    org = {"@type": "Organization", "@id": "https://tripofisch.com/#organization", "name": "TripoFisch"}
    image = "https://tripofisch.com/assets/tripofisch.png"
    entry = page not in ("", "coverage.html")
    links = [("TripoFisch", "https://tripofisch.com/"), ("Sturgeon", "https://tripofisch.com/sturgeon/"),
             ("Lab notebook", PUBLIC_ROOT)]
    if page:
        links.append((title, url))
    subject = {
        "@type": "Article" if entry else ("WebPage" if page else "CollectionPage"),
        "url": url, "name": title, "description": description, "publisher": org,
        "isPartOf": {"@id": "https://tripofisch.com/#website"}, "inLanguage": "en",
    }
    if entry:
        subject.update(headline=title, mainEntityOfPage=url, author=org,
                       encoding={"@type": "MediaObject", "encodingFormat": "application/json",
                                 "contentUrl": PUBLIC_ROOT + "records/" + page.removesuffix(".html") + ".json"})
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": label, "item": href}
        for i, (label, href) in enumerate(links, 1)]}
    structured = json.dumps({"@context": "https://schema.org", "@graph": [subject, crumbs]},
                            ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    alternate = page.replace(".html", ".md") if page else "index.md"
    # These pages are served independently of the main site's HTML wrapper.
    # Keep the same-origin tracker off mirrors, local previews and URL fragments.
    tags = [
        f'<title>{esc(name)}</title>', f'<meta name="description" content="{esc(description)}">',
        f'<link rel="canonical" href="{url}">',
        '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">',
        '<meta property="og:site_name" content="TripoFisch">',
        f'<meta property="og:type" content="{"article" if entry else "website"}">',
        f'<meta property="og:url" content="{url}">', '<meta name="twitter:card" content="summary">',
        f'<link rel="alternate" type="text/markdown" href="{PUBLIC_ROOT}{alternate}">',
        '<link rel="alternate" type="text/markdown" href="https://tripofisch.com/sturgeon/llms.txt" title="Sturgeon site index">',
        '<meta name="referrer" content="origin">',
        '<script defer src="/u/script.js" data-website-id="e683271e-79c6-4a90-a35f-d687b6d03cec" '
        'data-host-url="/u" data-do-not-track="true" data-performance="true" data-domains="tripofisch.com" '
        'data-exclude-search="true" data-exclude-hash="true"></script>',
        '<script defer src="/assets/engaged-time.js"></script>',
        f'<script type="application/ld+json">{structured}</script>',
    ]
    for key, value in (("title", name), ("description", description), ("image", image), ("image:alt", "TripoFisch logo")):
        tags.extend([f'<meta property="og:{key}" content="{esc(value)}">',
                     f'<meta name="twitter:{key}" content="{esc(value)}">'])
    return "\n".join(tags)


def publish_index(files: dict[str, bytes], entries: list[dict], groups: list[dict]) -> None:
    """Text views and a sitemap within the notebook's separately deployed path."""
    urls = [PUBLIC_ROOT, PUBLIC_ROOT + "coverage.html"]
    guide = ["# Sturgeon lab notebook", "", "Follow each study from question to evidence and decision.",
             "Research results can describe a rejected trial. Check the decision before using a result.", "",
             f"[Coverage]({urls[1]}) · [Evidence manifest]({PUBLIC_ROOT}manifest.json)",
             f"[Regional forecast scores](https://tripofisch.com/sturgeon/) · [Source]({REPO})", "", "## Experiments", ""]
    for e in sorted(entries, key=lambda x: (x["date"], x["id"]), reverse=True):
        slug = e["id"]
        url = PUBLIC_ROOT + slug + ".html"
        urls.append(url)
        guide.append(f"- [{e['title']}]({url}) · {e['date']} · {e['status']}")
        lines = [f"# {e['title']}", "", f"[Sturgeon lab notebook]({url}) · {e['phase']} · {e['date']} · {e['status']}",
                 "", e["summary"], ""]
        for key in ("question", "method", "measured", "results", "physics", "prediction", "decision", "limitations", "reproduction"):
            paragraphs = e[key] if isinstance(e[key], list) else [e[key]]
            lines.extend([f"## {key.capitalize()}", "", "\n\n".join(paragraphs), ""])
        lines.extend(["## Record history", "", *[f"- {h['date']} · {h['note']}" for h in e["history"]], "",
                      f"[Evidence and original files]({url}#evidence) · [Record]({PUBLIC_ROOT}records/{slug}.json)", ""])
        files[f"{slug}.md"] = "\n".join(lines).encode()
    files["index.md"] = ("\n".join(guide) + "\n").encode()
    files["coverage.md"] = ("# Notebook coverage\n\n" + "\n\n".join(
        f"## {g['area']}\n\n{g['status']}" for g in groups) + "\n").encode()
    files["sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                            + "".join(f"  <url><loc>{url}</loc></url>\n" for url in urls) + "</urlset>\n").encode()


def shell(title: str, body: str, nav_stats: str = "", active: str = "index", scripts: str = "", *,
          page: str = "", summary: str = "Read the experiments behind Sturgeon’s river, estuary and ocean forecasts, with measurements, limitations, decisions and reproducible evidence.") -> str:
    idx_cls = ' class="active"' if active == "index" else ""
    cov_cls = ' class="active"' if active == "coverage" else ""
    stats_html = f'<span class="nb-nav-stats">{nav_stats}</span>' if nav_stats else ""
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
{discovery(title, page, summary)}<link rel="stylesheet" href="palette.css"><link rel="stylesheet" href="notebook.css"></head>
<body><nav class="nb-nav" aria-label="Site">
<div class="nb-nav-left"><a class="nb-brand" href="index.html"><span class="nb-brand-dot" aria-hidden="true"></span>Sturgeon · Lab Notebook</a><a href="/sturgeon/">← Sturgeon</a><a href="index.html"{idx_cls}>Workbench</a><a href="coverage.html"{cov_cls}>Coverage</a><a href="/sturgeon/bay-delta/">Explore model</a><a href="/sturgeon/bay-delta/validation/">Forecast scorecard</a></div>
<div class="nb-nav-right">{stats_html}</div></nav>
<main>{body}</main><footer><span>Sturgeon · Research experiments &amp; decisions. A completed study may still be experimental.</span><span><a href="coverage.html">Coverage &amp; backfill</a> · <a href="index.md">Study index in Markdown</a> · <a href="manifest.json">Evidence manifest (SHA-256)</a></span>
<span>Cookie-free usage analytics · <a href="https://tripofisch.com/privacy/" rel="privacy-policy">Privacy</a></span></footer>{scripts}</body></html>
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
            # Some early studies cited working code. Preserve its tested bytes
            # when that module changes without rewriting the original record.
            archived = f"docs/lab-notebook/snapshots/{entry['id']}/{item['path']}"
            name = archived if (root / archived).is_file() else item["path"]
            source = evidence_file(root, name)
            data = source.read_bytes()
            sha = digest(data)
            # Offer source and vector markup as plain text. Never embed active SVG.
            checksum_list = source.name == "SHA256SUMS"
            suffix = ".txt" if checksum_list or source.suffix in {".md", ".py", ".toml", ".sh", ".rs", ".mjs", ".ts", ".svg", ".log", ".sha256"} else ""
            public = f"evidence/{sha[:16]}/{source.name}{suffix}"
            if len(data) > 8_000_000:
                raise ValueError(f"Use a compact public receipt, not a large archive: {source}")
            if not checksum_list and source.suffix not in {".md", ".json", ".toml", ".py", ".sh", ".rs", ".mjs", ".ts", ".svg", ".log", ".sha256", ".png", ".csv", ".txt", ".gz", ".npz"}:
                raise ValueError(f"Unsupported public evidence type: {source}")
            files[public] = data
            record["evidence"].append({"source": name, "url": public, "sha256": sha})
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
            "phy": verdict_badge(entry, "physics"),
            "prd": verdict_badge(entry, "prediction"),
            "dec": verdict_badge(entry, "decision"),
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
    status_bits = f'<strong>{len(entries)}</strong> research records · <strong>{completed_n}</strong> completed'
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

            figs_html = f'<div class="nb-figures">{"".join(m["figures"])}</div>' if m["figures"] else ""
            prose_grid = (
                f'<div class="nb-prose-grid">'
                f'<div class="nb-prose-col">{"".join(render_box(entry, k, l) for k, l in BODY_LEFT)}</div>'
                f'<div class="nb-prose-col">{"".join(render_box(entry, k, l) for k, l in BODY_RIGHT)}</div>'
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
            files[f'{entry["id"]}.html'] = shell(entry["title"], f'<div class="nb-entry-shell">{aside}{article}</div>', nav_stats=status_bits, active="entry",
                page=f'{entry["id"]}.html', summary=entry["summary"]).encode()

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
        f'<input class="nb-search" id="nb-search" type="search" placeholder="Search {len(entries)} research records (Martinez, GEFS, Sutter…)" aria-label="Search research records">'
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
        f'<div class="nb-empty" id="nb-empty">No research records match your filter.</div>'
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
    files["coverage.html"] = shell("Coverage and backfill", cov_body, nav_stats=status_bits, active="coverage",
        page="coverage.html", summary="See which Sturgeon studies have complete evidence, reconstructed records or gaps in the experiment history.").encode()
    files["coverage.json"] = coverage
    publish_index(files, entries, groups)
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
