"""A check's results as a file the validation report reads (#132): the tables
a check prints (its results.md, or a README's results section), each with
its heading, as JSON, so tools/validation_doc.py shows the numbers rather
than linking to prose.

The checks whose scripts print Markdown tables (channel_hinge/holdout.py,
blooms/check_*.py, cdfw_sturgeon/analyze.py, bay_layers' README) keep doing
so; this reads what they printed. Run it again after a check is rerun:
tools/validation_doc.py --check fails while a results.json is older than the
Markdown it was made from.

usage:
  python tools/validation/results_file.py MARKDOWN --json OUT [--only REGEX] [--note TEXT]

`--only`: keep the tables whose heading matches (Python regex, case ignored).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _cells(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in re.split(r"(?<!\\)\|", s)]


def tables(md: str) -> list[dict]:
    """Every Markdown table, with the heading or bold title nearest above it."""
    out, title, lines = [], "", md.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        h = re.match(r"#+\s+(.*)", line)
        b = re.fullmatch(r"\*\*(.+?)\*\*[.:]?", line)  # a line that is only a bold title
        if h:
            title = h.group(1).strip()
        elif b and not line.startswith("|"):
            title = b.group(1).strip().rstrip(".:")
        if line.startswith("|") and i + 1 < len(lines) and re.fullmatch(r"\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?", lines[i + 1].strip()):
            head = _cells(line)
            rows = []
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(_cells(lines[i]))
                i += 1
            out.append({"title": title, "head": head, "rows": rows})
            continue
        i += 1
    return out


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:16]


def make(md_path: Path, only: str | None = None, note: str | None = None) -> dict:
    ts = tables(md_path.read_text(encoding="utf-8"))
    if only:
        ts = [t for t in ts if re.search(only, t["title"], re.I)]
    rel = md_path.resolve().relative_to(ROOT).as_posix()
    out = {"from": rel, "from_sha256": digest(md_path), "made_by": "tools/validation/results_file.py", "tables": ts}
    if only:
        out["only"] = only
    if note:
        out["note"] = note
    return out


def stale(json_path: Path) -> str | None:
    """Why a results.json made from Markdown is out of date, or None."""
    res = json.loads(json_path.read_text(encoding="utf-8"))
    src = ROOT / res["from"]
    if not src.exists():
        return f"{res['from']} is gone"
    if digest(src) != res["from_sha256"]:
        return f"{res['from']} changed since it was made: run python tools/validation/results_file.py {res['from']} --json " \
               f"{json_path.relative_to(ROOT).as_posix()}" + (f" --only '{res['only']}'" if res.get("only") else "")
    return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("markdown", type=Path)
    ap.add_argument("--json", type=Path, required=True)
    ap.add_argument("--only")
    ap.add_argument("--note")
    a = ap.parse_args(argv)
    res = make(a.markdown, a.only, a.note)
    if not res["tables"]:
        print(f"no tables in {a.markdown}" + (f" matching {a.only!r}" if a.only else ""), file=sys.stderr)
        return 1
    a.json.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {a.json}: {len(res['tables'])} tables")
    return 0


if __name__ == "__main__":
    sys.exit(main())
