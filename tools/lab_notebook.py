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
SECTIONS = (("question", "Question"), ("method", "What we did"),
            ("measured", "What we measured"), ("results", "What happened"),
            ("physics", "Physical assessment"), ("prediction", "Predictive assessment"),
            ("decision", "Decision"), ("limitations", "Limits and open questions"),
            ("reproduction", "How to reproduce"))
CSS = """
*{box-sizing:border-box}body{margin:0;font:17px/1.65 system-ui,sans-serif;background:var(--page-ground);color:var(--page-ink)}
main,nav,footer{max-width:1080px;margin:auto;padding:24px}nav{display:flex;gap:24px;flex-wrap:wrap;border-bottom:1px solid var(--page-line)}
a{color:var(--page-link);text-underline-offset:3px}h1{font-size:clamp(2rem,5vw,3.2rem);line-height:1.14;letter-spacing:-.035em;max-width:900px}
h2{font-size:1.35rem;line-height:1.3;margin-top:2rem}h3{font-size:1.05rem}p,li{max-width:82ch}li{margin:.55rem 0}
.eyebrow,.meta{color:var(--page-ink-muted);font-size:.88rem}.eyebrow{text-transform:uppercase;letter-spacing:.12em}
.lead{font-size:1.18rem;max-width:75ch}.notice{border-left:4px solid var(--oscilloscope-deep);padding:12px 22px;background:var(--page-head)}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr));gap:20px;margin-top:24px}
article.card{padding:20px;border:1px solid var(--page-line);border-radius:8px;background:white}article.card h2{margin-top:8px}
.status{display:inline-block;border:1px solid var(--page-line);border-radius:20px;padding:2px 12px;font-size:.8rem}
code{font-size:.85em;overflow-wrap:anywhere}section{scroll-margin-top:16px}.toc{display:flex;flex-wrap:wrap;gap:8px 22px;font-size:.9rem;margin:24px 0}
table{border-collapse:collapse;width:100%;font-size:.9rem}td,th{text-align:left;border-bottom:1px solid var(--page-line);padding:12px;overflow-wrap:anywhere}
th{background:var(--page-head)}.table{overflow-x:auto}figure{margin:28px 0}img{max-width:100%;height:auto}figcaption{font-size:.9rem;color:var(--page-ink-muted)}
footer{border-top:1px solid var(--page-line);font-size:.85rem;color:var(--page-ink-muted)}
@media print{nav,.toc{display:none}body{font-size:11pt}.card{break-inside:avoid}a{color:inherit}}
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


def shell(title: str, body: str) -> str:
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · Sturgeon lab notebook</title><link rel="stylesheet" href="palette.css"><link rel="stylesheet" href="notebook.css"></head>
<body><nav aria-label="Site"><a href="/sturgeon/">Sturgeon</a><a href="index.html">Lab notebook</a><a href="/sturgeon/bay-delta/">Explore the model</a><a href="/sturgeon/bay-delta/validation/">Forecast scorecard</a></nav>
<main>{body}</main><footer>Sturgeon · A record of questions, experiments and decisions. Physical improvement and demonstrated predictive improvement are separate claims. <a href="manifest.json">Notebook evidence manifest</a>.</footer></body></html>
'''


def build(root: Path = ROOT) -> dict[str, bytes]:
    files = {"notebook.css": CSS.encode(), "palette.css": (root / "ui/public/palette.css").read_bytes()}
    entries = []
    manifest = []
    for path in sorted((root / ENTRIES).glob("*.json")):
        raw = path.read_bytes()
        entry = json.loads(raw)
        validate(entry, path, root)
        entries.append(entry)
        record_name = f"records/{entry['id']}.json"
        files[record_name] = raw
        record = {"id": entry["id"], "record_sha256": digest(raw), "evidence": []}
        evidence = []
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
            if source.suffix not in {".md", ".json", ".toml", ".py", ".sh", ".rs", ".png", ".csv", ".txt", ".gz"}:
                raise ValueError(f"Unsupported public evidence type: {source}")
            files[public] = data
            record["evidence"].append({"source": item["path"], "url": public, "sha256": sha})
            evidence.append(f'<tr><td><a href="{esc(public)}">{esc(item["label"])}</a></td><td><code>{esc(item["path"])}</code></td></tr>')
            if source.suffix == ".png":
                figures.append(f'<figure><img src="{esc(public)}" alt="{esc(item["label"])}" loading="lazy"><figcaption>{esc(item["label"])}</figcaption></figure>')
        manifest.append(record)
        body = f'<p class="eyebrow">{esc(entry["phase"])}</p><h1>{esc(entry["title"])}</h1><p class="meta">{esc(entry["date"])} · <span class="status">{esc(entry["status"])}</span> · {esc(entry["id"])}</p><p class="lead">{esc(entry["summary"])}</p>'
        body += '<div class="notice"><strong>Decision</strong><p>' + esc(entry["decision"]) + '</p></div>'
        body += '<div class="toc" aria-label="On this page">' + ''.join(f'<a href="#{key}">{title}</a>' for key, title in SECTIONS) + '</div>'
        body += ''.join(figures)
        for key, title in SECTIONS:
            value = entry[key]
            prose = ''.join(f'<p>{esc(x)}</p>' for x in value) if isinstance(value, list) else f'<p>{esc(value)}</p>'
            body += f'<section id="{key}"><h2>{title}</h2>{prose}</section>'
        body += '<h2>Evidence and reproducibility</h2><p>These supporting files are served here; no GitHub account or checkout is needed to read them.</p><div class="table"><table><thead><tr><th>Evidence</th><th>Repository record</th></tr></thead><tbody>' + ''.join(evidence) + '</tbody></table></div>'
        body += f'<p><a href="{record_name}">Download this experiment record</a>. The dated record history below distinguishes later write-ups and corrections from the original experiments.</p>'
        if entry.get("source_commit"):
            body += f'<p>Tested source: <a href="{REPO}/commit/{entry["source_commit"]}"><code>{entry["source_commit"]}</code></a>. See the execution receipt for any separately frozen inputs or native runtime.</p>'
        body += '<h2>Record history</h2>' + ''.join(f'<p><strong>{esc(x["date"])}</strong> — {esc(x["note"])}</p>' for x in entry["history"])
        body += f'<p class="meta">Record SHA-256: <code>{digest(raw)}</code></p>'
        files[f'{entry["id"]}.html'] = shell(entry["title"], body).encode()
    if not entries:
        raise ValueError("The notebook needs at least one experiment record")
    entries.sort(key=lambda e: (e["date"], e["id"]), reverse=True)
    phases = sorted({e["phase"] for e in entries})
    body = '<p class="eyebrow">The science behind Sturgeon</p><h1>Lab notebook</h1><p class="lead">What we tried. What we measured. What changed our minds.</p><p>Every entry records a question, method, measurements and decision. Successes, regressions and inconclusive results stay in the record. A physically sound repair can be worth keeping even when forecast accuracy does not improve.</p>'
    body += '<div class="notice"><strong>Read the two verdicts separately.</strong><p>Physical assessment asks whether the model represents and conserves the system more faithfully. Predictive assessment asks whether it performs better against observations on a fair comparison. A completed experiment does not mean a change was deployed.</p></div>'
    body += f'<p>{len(entries)} experiment records. Existing results are being backfilled; retrospective write-ups are labelled. This is not yet an exhaustive catalogue of every historical run. <a href="coverage.html">Coverage and remaining backfill</a>.</p>'
    body += '<div class="toc">' + ''.join(f'<a href="#phase-{i}">{esc(p)}</a>' for i, p in enumerate(phases)) + '</div>'
    for i, phase in enumerate(phases):
        body += f'<section id="phase-{i}"><h2>{esc(phase)}</h2><div class="cards">'
        for e in entries:
            if e["phase"] != phase:
                continue
            body += f'<article class="card"><p class="meta">{esc(e["date"])} · <span class="status">{esc(e["status"])}</span></p><h2><a href="{e["id"]}.html">{esc(e["title"])}</a></h2><p>{esc(e["summary"])}</p><p><strong>Decision:</strong> {esc(e["decision"])}</p></article>'
        body += '</div></section>'
    files["index.html"] = shell("Experiments and decisions", body).encode()
    coverage = (root / "docs/lab-notebook/coverage.json").read_bytes()
    groups = json.loads(coverage)
    body = '<h1>Notebook coverage</h1><p>The entries are a readable scientific record, not a count of individual software tests. Several controls and sensitivity runs belong to one experiment. Every ongoing workstream must record its decisions; older work is being backfilled from retained evidence.</p>'
    for group in groups:
        body += f'<h2>{esc(group["area"])}</h2><p>{esc(group["status"])}</p>'
    files["coverage.html"] = shell("Coverage and backfill", body).encode()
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
