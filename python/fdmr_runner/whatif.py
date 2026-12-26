"""What-ifs run on request (#130): the owner's what-if specification, from
the model editor (docs/format.md, "Model edits"), run as its own file set
beside the live forecast.

    python -m fdmr_runner.whatif serve [--host 127.0.0.1] [--port 8092]
    python -m fdmr_runner.whatif work [--once]
    python -m fdmr_runner.whatif new-key
    python -m fdmr_runner.whatif list
    python -m fdmr_runner.whatif quiet

**The endpoint** (`serve`, behind the viewer's Caddy at `/runner/*`,
runner/web/Caddyfile). It takes only the owner's key; the public puts no
load on the runner.

- `POST /whatif`, the specification as JSON, `Authorization: Bearer <key>`:
  202 `{"id", "status": "queued", "status_url"}`; 401 with no key, 403 with
  another; 400 with what is wrong with the specification; 413 if larger than
  1 MB; 429 while `MAX_QUEUED` jobs wait.
- `GET /whatif/<id>`: the job's status (anyone may read it: an id is not
  guessable, and the result is published anyway).
- `GET /whatif/menu/<region>`: the visitors' menu and each item's run this
  period (fdmr_runner.whatif_menu, #159).
- `POST /whatif/quick/<region>`, `{"edits": [...]}` (the editor's
  `dam-release` edits) and/or `{"changes": [{flow, add_m3s, from, to}]}`,
  with the owner's key: the emulator's rough answer at once
  (fdmr_runner.emulator, #193), 200 with each station's EC and X2 beside
  the newest Delta run's, and whether the what-if stays inside what the
  emulator was trained on; 404 for a region without an emulator, 409 when
  it cannot answer (not trained, no run, nothing it takes). Nothing is
  queued and nothing is run.
- `POST /whatif/menu/<region>/<item>`: ask for a menu item. Its run is
  shared: 200 with this period's run of it if there is one; else 202 and it
  is queued, for the owner's key always, for anyone only where the region's
  menu has `visitors_may_ask` (403 otherwise: off by the owner's #131
  decision, so visitors see the spare-time runs). 404 for no such item.

The key is never kept, in the repository or on the runner: only its SHA-256
is, in `~/.config/fdmr/whatif-key.sha256` (`new-key` makes a key, prints it
once and writes its hash). A key of 32 random bytes needs no slower hash.

**The queue** (`work`, run every few minutes by a systemd timer,
runner/schedule/fdmr-whatif-work.timer). One job at a time: the owner's
first, then visitors', then spare-time runs, each the oldest first; with
none waiting, a menu item in spare time when the host has been quiet
(fdmr_runner.whatif_menu). Under the experiments' lock (fdmr_runner.lock.EXPERIMENT_LOCK), at
low CPU and disk priority and inside its unit's memory limit, so a cycle
always comes first and never waits for a what-if: a job never takes the
cycle's lock, and starts only while no cycle is running.

**A job.** The region's data are copied, the specification's edits made in
the copy, and the cycle's own steps run on it, reading the live store:

- `value`: the value set where its descriptor says (`file`, `at`), as the
  editor's "Propose as a change" sets it;
- `law`: where the runner reads that choice: a river reach's maths
  (`reaches[id].maths`, as a trial runs them), the Delta's flows (dsm2.toml
  `flows`: `saint-venant-preissmann` is our own solver);
- `port`: recorded, not made (a port's input is the region's data);
- `part` (#178): part of a block given values of its own: channels of a
  network (Manning's n, a dispersion factor) or a stretch of a river (a
  dispersion factor), written to the copy's parts.toml
  (fdmr_plugins.carve);
- `carve` (#178): part of a block carved out as a block of its own, with
  its own values and a port at each cut, the parent's matching ports
  added; the copy's descriptors are checked as the contract checker checks
  the repository's (tools/check_contract.py), and a carve they fail is not
  made. Both sides of a cut are solved together (`shares`), so a carve
  runs on whichever solver runs its parent: our own on an open-data
  network or a river, and in the Delta DWR's channel table for HYDRO (or
  our solver) and QUAL. A carve naming a law of its own is refused: no
  solver takes one for part of its water yet;
- `dam-release` (fdmr_runner.scenario): a release set to a flow from one
  time to another, carried down the river, on past any join into the river
  below (#159), and on into the Delta;
- `levee-breach`: an island in the region's islands.toml breached at a
  time (fdmr_plugins.dsm2.breach), on our own solver; optionally widening
  from `start_width_m` over `widen_min` minutes (#159);
- `river-breach`: a river's levee in the region's river_breaches.toml
  breached at a time: a sink on the river, the floodplain a pool, carried
  down as a smaller flow (fdmr_runner.scenario, #159). A rough guide.

Each edit is reported made or not, and why. The Delta is run again only
where the what-if reaches it; otherwise the live Delta run is linked in. An
open-data network (#152) is run again where a part or carve edit is in it,
and its live run linked in otherwise.
The Bay, the coast and the canals are always the live ones: a what-if does
not change NOAA's forecasts. The result is published to
`<publish>/<region>/whatif/<id>/current/`, served as
`data/<region>/whatif/<id>/current/index.json` (its `whatif` says what was
changed), listed in `data/<region>/whatif/index.json`; the newest
`KEEP` are kept. Nothing of a what-if goes into the prediction ledger.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import hmac
import json
import os
import re
import secrets
import shutil
import sys
import time
import tomllib
import traceback
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import DATA
from .river_handoffs import downstream_order

CODE = Path(os.environ.get("FDMR_ROOT", Path(__file__).resolve().parents[2]))  # the checkout: regions/ is here
KEY_FILE = Path(os.environ.get("FDMR_WHATIF_KEY", Path.home() / ".config" / "fdmr" / "whatif-key.sha256"))
JOBS = DATA / "whatif"  # one folder per job: spec.json, status.json, log.txt, work/
MAX_BODY = 1 << 20  # bytes
MAX_QUEUED = 5  # what-ifs waiting at most: the owner's own, one runs at a time (FDMR's choice)
KEEP = 10  # what-if file sets kept per region, the newest (FDMR's choice)
ID = re.compile(r"^[0-9]{8}T[0-9]{4}Z-[0-9a-f]{6}$")
CHANGES = ("value", "law", "port", "dam-release", "levee-breach", "river-breach", "part", "carve")
# A law the runner can change, where it reads it: (block kind, process) -> how.
LAWS = {("1d-tidal-network", "flow"): "dsm2.toml flows", ("river-routing", "channel"): "maths",
        ("river-routing", "dispersion"): "maths"}
FLOWS = {"dsm2-hydro": "hydro", "saint-venant-preissmann": "ours"}


def utc(t: float) -> str:
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


# --- The owner's key ----------------------------------------------------------------------------

def key_hash(key: str) -> str:
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def new_key(path: Path = KEY_FILE) -> str:
    """A new owner's key; only its hash is written (readable by its owner only)."""
    key = secrets.token_urlsafe(32)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(key_hash(key) + "\n")
    os.replace(tmp, path)
    return key


def authorised(header: str | None, path: Path = KEY_FILE) -> int:
    """200 for the owner's key as a bearer token, 401 for none, 403 for another (or no key set)."""
    if not header or not header.startswith("Bearer ") or not header[7:].strip():
        return 401
    try:
        want = path.read_text(encoding="utf-8").strip().lower()
    except OSError:
        return 403
    return 200 if want and hmac.compare_digest(key_hash(header[7:].strip()), want) else 403


# --- The specification --------------------------------------------------------------------------

def regions(code: Path = CODE) -> set[str]:
    return {p.parent.name for p in (code / "regions").glob("*/region.toml")}


def _time(x, problems: list[str], what: str) -> int | None:
    from .scenario import stamp

    try:
        return stamp(str(x))
    except (ValueError, TypeError):
        problems.append(f"{what}: {x!r} is not a time such as 2026-12-01T12:00Z")
        return None


def check(spec, known: set[str]) -> list[str]:
    """What is wrong with a specification, if anything (docs/format.md, "Model edits")."""
    p: list[str] = []
    if not isinstance(spec, dict):
        return ["the specification is not a JSON object"]
    if spec.get("format") != "fdmr-model-edit":
        p.append("format is not fdmr-model-edit")
    v = spec.get("version")
    if not (isinstance(v, list) and v and v[0] == 0):
        p.append("version is not 0.x")
    if spec.get("region") not in known:
        p.append(f"region {spec.get('region')!r} is not one of {sorted(known)}")
    if not isinstance(spec.get("title", ""), str) or len(spec.get("title", "")) > 200:
        p.append("title must be text of at most 200 characters")
    edits = spec.get("edits")
    if not isinstance(edits, list) or not edits:
        return p + ["edits must be a list of at least one edit"]
    if len(edits) > 200:
        p.append("at most 200 edits")
    for i, e in enumerate(edits):
        if not isinstance(e, dict) or e.get("change") not in CHANGES:
            p.append(f"edit {i}: change must be one of {', '.join(CHANGES)}")
            continue
        c = e["change"]
        if c == "dam-release":
            if not isinstance(e.get("reach"), str):
                p.append(f"edit {i}: a dam-release names its reach (the river reach whose release it is)")
            f = e.get("flow_m3s")
            if not isinstance(f, (int, float)) or isinstance(f, bool) or not 0 <= f <= 20_000:
                p.append(f"edit {i}: flow_m3s must be a flow from 0 to 20000 m3/s")
            a = _time(e.get("from"), p, f"edit {i} from")
            b = _time(e["to"], p, f"edit {i} to") if e.get("to") is not None else None
            if a is not None and b is not None and b <= a:
                p.append(f"edit {i}: to must be after from")
        elif c == "levee-breach":
            if not isinstance(e.get("island"), str):
                p.append(f"edit {i}: a levee-breach names its island (the region's islands.toml)")
            _time(e.get("at"), p, f"edit {i} at")
            for k in ("width_m", "invert_m", "start_width_m", "widen_min"):
                if k in e and (not isinstance(e[k], (int, float)) or isinstance(e[k], bool)):
                    p.append(f"edit {i}: {k} must be a number")
            if isinstance(e.get("widen_min"), (int, float)) and not 1 <= e["widen_min"] <= 2880:
                p.append(f"edit {i}: widen_min must be from 1 to 2880 minutes")
            if isinstance(e.get("start_width_m"), (int, float)) and e["start_width_m"] <= 0:
                p.append(f"edit {i}: start_width_m must be more than nought")
        elif c == "river-breach":
            if not isinstance(e.get("site"), str):
                p.append(f"edit {i}: a river-breach names its site (the region's river_breaches.toml)")
            _time(e.get("at"), p, f"edit {i} at")
            if "width_m" in e and (not isinstance(e["width_m"], (int, float)) or isinstance(e["width_m"], bool) or e["width_m"] <= 0):
                p.append(f"edit {i}: width_m must be a number above nought")
        elif not isinstance(e.get("block"), str):
            p.append(f"edit {i}: a {c} edit names its block")
        if c in ("part", "carve"):
            from fdmr_plugins import carve

            sel = carve.selection(e.get("parts"))
            if isinstance(sel, str):
                p.append(f"edit {i}: {sel}")
            values = {e.get("name"): e.get("to")} if c == "part" else e.get("values", {})
            if not isinstance(values, dict) or (c == "carve" and len(values) > len(carve.PART_VALUES)):
                p.append(f"edit {i}: values must be a table of a part's values")
                continue
            for k, v in values.items():
                if (w := carve.value_problem(k, v, None)) is not None:
                    p.append(f"edit {i}: {w}")
            if c == "carve":
                if not isinstance(e.get("id"), str) or not carve.ID.match(e["id"]):
                    p.append(f"edit {i}: a carve names its new block's id: small letters, digits, '_' or '-', from a letter")
                if not isinstance(e.get("title", ""), str) or len(e.get("title", "")) > 120:
                    p.append(f"edit {i}: title must be text of at most 120 characters")
                if e.get("laws") is not None and not isinstance(e["laws"], dict):
                    p.append(f"edit {i}: laws must be a table, process to law")
    return p


# --- The queue ------------------------------------------------------------------------------------

def _write(path: Path, obj: dict) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1), encoding="utf-8")
    os.replace(tmp, path)


def status(jid: str, jobs: Path = JOBS) -> dict | None:
    if not ID.match(jid or ""):
        return None
    p = jobs / jid / "status.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def _set(jid: str, jobs: Path, **change) -> dict:
    s = {**(status(jid, jobs) or {}), **change}
    if change.get("status") == "running":  # a new attempt: nothing kept from an earlier one's end
        for k in ("finished", "seconds", "error", "published", "cycle"):
            s.pop(k, None)
    _write(jobs / jid / "status.json", s)
    return s


def queued(jobs: Path = JOBS) -> list[str]:
    """The waiting jobs' ids in the order they run: the owner's, then visitors', then spare-time runs, each oldest first."""
    from .whatif_menu import PRIORITY

    if not jobs.exists():
        return []
    waiting = [(p.name, st) for p in jobs.iterdir() if ID.match(p.name) and (st := status(p.name, jobs) or {}).get("status") == "queued"]
    return [j for j, _ in sorted(waiting, key=lambda x: (PRIORITY.get(x[1].get("who", "owner"), 0), x[0]))]


def enqueue(spec: dict, jobs: Path = JOBS, now: float | None = None, who: str = "owner", menu: dict | None = None) -> dict:
    now = time.time() if now is None else now
    jid = f"{datetime.fromtimestamp(now, timezone.utc):%Y%m%dT%H%MZ}-{secrets.token_hex(3)}"
    (jobs / jid).mkdir(parents=True)
    _write(jobs / jid / "spec.json", spec)
    return _set(jid, jobs, id=jid, status="queued", region=spec["region"], title=spec.get("title", ""),
                received=utc(now), edits=len(spec["edits"]), who=who, **({"menu": menu} if menu else {}))


# --- The endpoint ---------------------------------------------------------------------------------

class Handler(BaseHTTPRequestHandler):
    jobs = JOBS
    data = DATA
    key_file = KEY_FILE
    known: set[str] = set()
    code = CODE
    server_version = "fdmr-whatif"

    def _send(self, code: int, obj: dict) -> None:
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):  # one line per request on stderr, for the journal; no keys in it
        sys.stderr.write(f"{self.command} {self.path.split('?')[0]} {args[1] if len(args) > 1 else ''}\n")

    def _owner_body(self) -> dict | None:
        """The request's JSON body, once the owner's key is checked; None
        once a refusal has been sent."""
        code = authorised(self.headers.get("Authorization"), self.key_file)
        if code != 200:
            self._send(code, {"error": "the owner's key is needed" if code == 401 else "that key is refused"})
            return None
        try:
            size = int(self.headers.get("Content-Length") or "-1")
        except ValueError:
            size = -1
        if size < 0:
            self._send(411, {"error": "Content-Length is needed"})
            return None
        if size > MAX_BODY:
            self._send(413, {"error": f"larger than {MAX_BODY} bytes"})
            return None
        try:
            body = json.loads(self.rfile.read(size).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            self._send(400, {"error": "not JSON"})
            return None
        if not isinstance(body, dict):
            self._send(400, {"error": "not a JSON object"})
            return None
        return body

    def do_POST(self):
        m = re.match(r"^/whatif/menu/([a-z0-9-]+)/([a-z0-9_-]+)/?$", self.path.split("?")[0])
        if m:
            return self._menu_post(m.group(1), m.group(2))
        q = re.match(r"^/whatif/quick/([a-z0-9-]+)/?$", self.path.split("?")[0])
        if q:
            return self._quick_post(q.group(1))
        if self.path.split("?")[0].rstrip("/") != "/whatif":
            return self._send(404, {"error": "no such endpoint"})
        spec = self._owner_body()
        if spec is None:
            return None
        problems = check(spec, self.known)
        if problems:
            return self._send(400, {"error": "the specification is not valid", "problems": problems[:50]})
        if len(queued(self.jobs)) >= MAX_QUEUED:
            return self._send(429, {"error": f"{MAX_QUEUED} what-ifs are already waiting"})
        s = enqueue(spec, self.jobs)
        return self._send(202, {"id": s["id"], "status": s["status"], "status_url": f"runner/whatif/{s['id']}"})

    def _quick_post(self, region: str):
        """The emulator's rough answer to a what-if, at once (#193)."""
        from . import emulator

        spec = self._owner_body()
        if spec is None:
            return None
        rdir = self.code / "regions" / region
        if region not in self.known or emulator.load(rdir) is None:
            return self._send(404, {"error": "no emulator for that region"})
        store = None
        if (self.data / "store" / "fdmr.sqlite").exists():
            from fdmr_store import Store

            store = Store(self.data / "store" / "fdmr.sqlite")
        try:
            res = emulator.quick(rdir, self.data / "emulator" / region, self.data / "delta" / region / "runs", spec, store)
        except (OSError, ValueError, KeyError, TypeError) as e:
            return self._send(500, {"error": f"the emulator failed: {type(e).__name__}: {e}"[:300]})
        finally:
            if store is not None:
                store.close()
        return self._send(409 if "error" in res else 200, res)

    def _menu_post(self, region: str, item: str):
        from . import whatif_menu

        menu = whatif_menu.load(self.code / "regions" / region) if region in self.known else None
        now = time.time()
        sp = whatif_menu.spec(region, menu, item, now) if menu else None
        if sp is None:
            return self._send(404, {"error": "no such menu item"})
        per = whatif_menu.period(now, int(menu.get("period_h", 6)))
        shared = whatif_menu.job_of(self.jobs, region, item, per, status)
        if shared:  # one run per item per period, shared by whoever asks
            return self._send(200, {"id": shared["id"], "status": shared["status"], "status_url": f"runner/whatif/{shared['id']}",
                                    "shared": True})
        owner = authorised(self.headers.get("Authorization"), self.key_file) == 200
        if not owner and not menu.get("visitors_may_ask"):
            return self._send(403, {"error": "visitors' what-ifs run in the runner's spare time only"})
        if len(queued(self.jobs)) >= MAX_QUEUED + len(menu.get("item", [])):
            return self._send(429, {"error": "too many what-ifs are waiting"})
        s = enqueue(sp, self.jobs, now, who="owner" if owner else "visitor", menu={"region": region, "item": item, "period": per})
        return self._send(202, {"id": s["id"], "status": s["status"], "status_url": f"runner/whatif/{s['id']}", "shared": False})

    def do_GET(self):
        mm = re.match(r"^/whatif/menu/([a-z0-9-]+)/?$", self.path.split("?")[0])
        if mm:
            from . import whatif_menu

            menu = whatif_menu.load(self.code / "regions" / mm.group(1)) if mm.group(1) in self.known else None
            if menu is None:
                return self._send(404, {"error": "no menu for that region"})
            return self._send(200, whatif_menu.state(self.jobs, mm.group(1), menu, time.time(), status, queued(self.jobs)))
        m = re.match(r"^/whatif/([^/?]+)/?$", self.path.split("?")[0])
        s = status(m.group(1), self.jobs) if m else None
        return self._send(200, s) if s else self._send(404, {"error": "no such what-if"})

    def _refuse(self):
        self._send(405, {"error": "POST /whatif or GET /whatif/<id>"})

    do_PUT = do_DELETE = do_PATCH = _refuse


def server(host: str, port: int, jobs: Path = JOBS, key_file: Path = KEY_FILE, known: set[str] | None = None,
           code: Path = CODE, data: Path = DATA) -> ThreadingHTTPServer:
    h = type("H", (Handler,), {"jobs": jobs, "key_file": key_file, "known": known if known is not None else regions(code), "code": code,
                               "data": data})
    jobs.mkdir(parents=True, exist_ok=True)
    return ThreadingHTTPServer((host, port), h)


# --- Making the edits -----------------------------------------------------------------------------

def _key(line: str) -> str | None:
    m = re.match(r'^\s*("[^"]+"|[A-Za-z0-9_.-]+)\s*=', line)
    return m.group(1).strip('"') if m else None


def _header(line: str):
    return re.match(r"^\s*(\[\[?)\s*([^\]]+?)\s*\]\]?\s*(#.*)?$", line)


def _value_end(lines: list[str], i: int) -> int:
    depth, in_str = 0, None
    for j in range(i, len(lines)):
        s = lines[j][lines[j].index("=") + 1:] if j == i else lines[j]
        k = 0
        while k < len(s):
            c = s[k]
            if in_str:
                if c == "\\" and in_str == '"':
                    k += 1
                elif c == in_str:
                    in_str = None
            elif c in "\"'":
                in_str = c
            elif c == "#":
                break
            elif c in "[{":
                depth += 1
            elif c in "]}":
                depth -= 1
            k += 1
        if depth <= 0:
            return j
    return len(lines) - 1


def _tables(lines: list[str]) -> list[dict]:
    out = [{"name": "", "from": 0, "to": len(lines) - 1}]
    for i, line in enumerate(lines):
        h = _header(line)
        if h and not _key(line):
            out[-1]["to"] = i - 1
            out.append({"name": h.group(2).replace('"', ""), "from": i + 1, "to": len(lines) - 1})
    return out


def _keys(lines: list[str], a: int, b: int) -> list[tuple[int, int, str]]:
    out, i = [], a
    while i <= b:
        k = _key(lines[i])
        if k is not None:
            end = _value_end(lines, i)
            out.append((i, end, k))
            i = end
        i += 1
    return out


def locate(text: str, at: str) -> tuple[int, int] | str:
    """Where `at` (dotted keys; `name[k=v,...]` picks the table of an array
    whose fields match) is set in TOML text: its first and last lines, or
    why it cannot be found. The editor's own rule (ui/src/ui/editor/patch.ts)."""
    lines = text.split("\n")
    parts = []
    for part in at.split("."):
        m = re.match(r"^([A-Za-z0-9_-]+)(?:\[(.*)\])?$", part)
        if not m:
            return f"cannot read the place {at}"
        sel = dict(kv.split("=", 1) for kv in m.group(2).split(",")) if m.group(2) else None
        parts.append((m.group(1), sel))
    ts = _tables(lines)
    for n in range(len(parts) - 1, -1, -1):
        prefix = ".".join(k for k, _ in parts[:n])
        pick = [t for t in ts if t["name"] == prefix]
        for _, sel in parts[:n]:
            if sel:
                def matches(t, sel=sel):
                    found = {k: lines[a:b + 1] for a, b, k in _keys(lines, t["from"], t["to"])}
                    return all(k in found and re.sub(r"\s*#.*$", "", "\n".join(found[k]).split("=", 1)[1]).strip().strip('"') == v
                               for k, v in sel.items())
                pick = [t for t in pick if matches(t)]
        if len(pick) != 1:
            continue
        rest = ".".join(k for k, _ in parts[n:])
        hit = next(((a, b) for a, b, k in _keys(lines, pick[0]["from"], pick[0]["to"]) if k == rest), None)
        if hit:
            return hit
        if any(t["name"] == f"{prefix + '.' if prefix else ''}{rest}" for t in ts):
            return f"{at} is a whole table"
    return f"could not find {at}"


def toml_value(v) -> str:
    if v is None:
        return '""'
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(float(f"{v:.12g}")) if isinstance(v, float) else str(v)
    if isinstance(v, str):
        return json.dumps(v)
    if isinstance(v, list):
        return "[" + ", ".join(toml_value(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k if re.match(r'^[A-Za-z0-9_-]+$', k) else json.dumps(k)} = {toml_value(x)}" for k, x in v.items()) + " }"
    raise ValueError(f"cannot write {v!r} in TOML")


def _local(region_dir: Path, region: str, file: str) -> Path | None:
    """A repository path (regions/<region>/...) or a region-relative one, inside the region's copy."""
    rel = file.removeprefix(f"regions/{region}/")
    p = (region_dir / rel).resolve()
    return p if p.is_relative_to(region_dir.resolve()) else None


def part_edits(region_dir: Path, edits: list[dict], geometry=None, code: Path | None = None) -> tuple[list[dict], set[str]]:
    """Make the part and carve edits (#178) in the region's copy: a part's
    values in its parts.toml, a carved block's descriptor and its parent's
    ports. Each carve is checked as tools/check_contract.py checks the
    repository's descriptors; one that fails is undone. `geometry(reach)`
    gives a reach's published geometry, for a network whose channels are not
    in the region's files (the Delta's). Returns each edit's outcome and the
    blocks whose water changed (a carved block's parent)."""
    from fdmr_plugins import carve

    out, touched = [], set()
    blocks = Path(region_dir) / "blocks"
    for e in edits:
        c, b = e["change"], e.get("block")
        if c not in ("part", "carve"):
            continue
        sel = carve.selection(e["parts"])
        label = (f"{b}: {sel.text()}, {e.get('name')} {e.get('to')}" if c == "part"
                 else f"{b}: {sel.text()} carved out as {e.get('id')}")
        f = blocks / f"{b}.toml"
        desc = tomllib.loads(f.read_text(encoding="utf-8")).get("block", {}) if f.exists() else None
        if desc is None:
            out.append({"edit": label, "made": False, "why": f"no block {b} in the region"})
            continue
        if desc.get("carved_from"):
            out.append({"edit": label, "made": False, "why": f"{b} is carved out of {desc['carved_from']}: address its parent"})
            continue
        geo = geometry(desc.get("reach", "")) if geometry and desc.get("reach") else None
        topo = carve.topology(region_dir, desc.get("reach", ""), geo)
        source = "what-if (#178)"
        if c == "part":
            w = carve.value_problem(e["name"], e["to"], desc.get("type"))
            w = w or "; ".join(carve.selection_problems(topo, sel, desc.get("type") == "river-reach")) or None
            if w:
                out.append({"edit": label, "made": False, "why": w})
                continue
            carve.add_part(region_dir, b, sel, {e["name"]: e["to"]}, source, f"a what-if's edit of part of {b}")
            touched.add(b)
            how = carve.PART_VALUES[e["name"]]
            out.append({"edit": label, "made": True,
                        "how": f"{sel.text()} of {b}: {e['name']} {'set to' if how['how'] == 'set' else 'times'} {e['to']:g}"})
            continue
        laws = e.get("laws") or {}
        differ = {k: v for k, v in laws.items() if desc.get("laws", {}).get(k) != v}
        if differ:
            out.append({"edit": label, "made": False,
                        "why": f"a carved block's own law ({', '.join(f'{k} {v}' for k, v in differ.items())}) needs a solver "
                               f"that takes one for part of its water, which none of ours does yet: {b}'s laws hold over all of it"})
            continue
        before = f.read_text(encoding="utf-8")
        try:
            made = carve.write_carve(region_dir, b, e["id"], sel, dict(e.get("values") or {}), source, geo,
                                     name=e.get("title", ""), note="Carved by a what-if (#178).")
        except ValueError as err:
            out.append({"edit": label, "made": False, "why": str(err)})
            continue
        problems = contract_problems(region_dir, {b, e["id"]}, code)
        if problems:
            (blocks / f"{e['id']}.toml").unlink(missing_ok=True)
            f.write_text(before, encoding="utf-8")
            out.append({"edit": label, "made": False, "why": "the contract checker refuses it: " + "; ".join(problems[:5])})
            continue
        touched.add(b)
        river = desc.get("type") == "river-reach"
        at = ", ".join(f"{float(x) / 1000:g} km" if river else x for x in made.cuts)
        vals = ", ".join(f"{k} {v:g}" for k, v in (e.get("values") or {}).items()) or "its parent's values"
        out.append({"edit": label, "made": True, "block": e["id"], "cuts": made.cuts,
                    "how": f"{e['id']}, a block of its own ({vals}), cut from {b} at {at}: both sides solved together (shares)"})
    return out, touched


def contract_problems(region_dir: Path, ids: set[str], code: Path | None = None) -> list[str]:
    """What tools/check_contract.py finds wrong with these blocks of a region's copy (what-if values' sources allowed)."""
    import importlib.util

    root = code or CODE
    spec = importlib.util.spec_from_file_location("fdmr_check_contract", root / "tools" / "check_contract.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    ch = mod.Checker(root, whatif=True)
    ch.region(Path(region_dir))
    return [p for p in ch.problems if any(f"/blocks/{i}.toml" in p or f"/{i} port" in p for i in ids)]


def make_edits(region_dir: Path, region: str, edits: list[dict], kinds: dict[str, str]) -> tuple[list[dict], dict]:
    """Make the value and law edits in the region's copy. Returns each edit's
    outcome ({"edit", "made", "how" or "why"}) and what the cycle's steps
    take apart from the files: {"maths": {reach: {part: name}}, "flows"}.
    `kinds`: each block's kind (blocks.json)."""
    out, extra = [], {"maths": {}, "flows": None}
    for e in edits:
        c, b = e["change"], e.get("block")
        label = {"value": f"{b}: {e.get('name')}", "law": f"{b}: law for {e.get('process')}",
                 "port": f"{b}: port {e.get('port')} {e.get('quantity')}"}.get(c)
        if c in ("dam-release", "levee-breach", "river-breach", "part", "carve"):
            continue  # fdmr_runner.scenario's, and part_edits'
        if c == "port":
            out.append({"edit": label, "made": False, "why": "a port's input is the region's data as published: not changed by a what-if yet"})
        elif c == "law":
            how = LAWS.get((kinds.get(b, ""), e.get("process")))
            if how == "dsm2.toml flows" and e.get("to") in FLOWS:
                extra["flows"] = FLOWS[e["to"]]
                out.append({"edit": label, "made": True, "how": f"the Delta's flows: {extra['flows']} (dsm2.toml flows)"})
            elif how == "maths":
                from fdmr_plugins import registry

                try:
                    registry.choices("river-routing", {e["process"]: e["to"]})
                except ValueError as err:
                    out.append({"edit": label, "made": False, "why": str(err)})
                    continue
                extra["maths"].setdefault(b, {})[e["process"]] = e["to"]
                out.append({"edit": label, "made": True, "how": f"{b}'s {e['process']} runs {e['to']}, as a trial runs it"})
            else:
                out.append({"edit": label, "made": False, "why": "the runner does not choose this law at run time yet"})
        else:  # value
            p = _local(region_dir, region, e["file"]) if e.get("file") else None
            if p is None or not p.exists() or p.suffix != ".toml" or not e.get("at"):
                out.append({"edit": label, "made": False, "why": "no TOML file and place given for it"})
                continue
            text = p.read_text(encoding="utf-8")
            at = locate(text, e["at"])
            if isinstance(at, str):
                out.append({"edit": label, "made": False, "why": at})
                continue
            lines = text.split("\n")
            first = lines[at[0]]
            indent = re.match(r"^\s*", first).group(0)
            key = first.split("=", 1)[0].strip()
            try:
                v = toml_value(e.get("to"))
            except ValueError as err:
                out.append({"edit": label, "made": False, "why": str(err)})
                continue
            lines[at[0]:at[1] + 1] = [f"{indent}{key} = {v}    # what-if (#130): was {json.dumps(e.get('published'))}"]
            new = "\n".join(lines)
            import tomllib

            try:
                tomllib.loads(new)
            except tomllib.TOMLDecodeError as err:
                out.append({"edit": label, "made": False, "why": f"the file would not read: {err}"})
                continue
            p.write_text(new, encoding="utf-8")
            out.append({"edit": label, "made": True, "how": f"{e['at']} in {p.name} set to {v}"})
    return out, extra


# --- Running a job --------------------------------------------------------------------------------

def scenario_of(region_dir: Path, edits: list[dict]) -> tuple[list, list[dict], list[dict]]:
    """A specification's dam releases (scenario.Release) and breaches (for
    fdmr_plugins.dsm2.breach.Breach), and each one's outcome."""
    from .region import load_region
    from .scenario import Release, islands, stamp

    region = load_region(region_dir)
    river = {r["id"] for r in region.reaches if r.get("kind") == "river-routing"}
    isl = islands(region_dir)
    releases, breaches, out = [], [], []

    def val(x):
        return x["value"] if isinstance(x, dict) and "value" in x else x

    for e in edits:
        if e["change"] == "dam-release":
            label = f"{e['reach']}: release set to {e['flow_m3s']:g} m3/s"
            if e["reach"] not in river or not any(g.role == "release" for g in region.gauges_for(e["reach"])):
                out.append({"edit": label, "made": False, "why": f"{e['reach']} is not a river reach with a release gauge"})
                continue
            chain = downstream_order(region, [e["reach"]])
            # A topological order is a route only when the water never divides.
            branches = any("share" in h and h["from"] in chain and h["to"] in chain for h in region.handoffs)
            downstream = chain[1:]
            releases.append(Release(e["reach"], float(e["flow_m3s"]), stamp(e["from"]), stamp(e["to"]) if e.get("to") else None))
            on = ""
            if branches:
                on = f", reaching the downstream branches {', '.join(downstream)}"
            elif downstream:
                on = f", and on past the join{'s' if len(downstream) > 1 else ''} into {', then '.join(downstream)}"
            out.append({"edit": label, "made": True, "how": f"from {e['from']} to {e.get('to') or 'the end'}, carried down the river{on}"})
        elif e["change"] == "levee-breach":
            label = f"{e['island']}: levee breached at {e['at']}"
            i = isl.get(e["island"])
            if i is None:
                out.append({"edit": label, "made": False, "why": f"no island {e['island']!r} in the region's islands.toml"})
                continue
            br = i["breach"]
            levels = [val(x) for x in i["levels_m"]] if "levels_m" in i else [val(i["floor_m"])]
            areas = [val(x) for x in i["areas_m2"]] if "areas_m2" in i else [val(i["area_m2"])]
            b = {"name": f"whatif_{e['island']}", "levels": levels, "areas": areas, "node": int(br["node"]),
                 "width_m": float(e.get("width_m", val(br["width_m"]))),
                 "invert_m": float(e.get("invert_m", val(br["invert_m"]))),
                 "coef": float(val(br["coef"])), "at": stamp(e["at"]), "open_min": int(val(br.get("open_min", 60))),
                 "centre": {"lon": i["centre"]["lon"], "lat": i["centre"]["lat"]}}
            # A breach that widens (#159): the edit's own starting width and minutes, else the island's, if it has them.
            w0 = e.get("start_width_m", val(br["start_width_m"]) if "start_width_m" in br else None)
            if w0 is not None:
                b.update(start_width_m=min(float(w0), b["width_m"]), widen_min=int(e.get("widen_min", val(br.get("widen_min", 180)))))
            breaches.append(b)
            widen = f", widening from {b['start_width_m']:g} m over {b['widen_min']} min" if "start_width_m" in b else ""
            out.append({"edit": label, "made": True, "how": f"{i['name']} breached to DSM2 node {br['node']}{widen}, on our own solver"})
    return releases, breaches, out


def river_breaches_of(region_dir: Path, edits: list[dict]) -> tuple[list, list[dict]]:
    """A specification's river levee breaches (scenario.RiverBreach, #159), each
    from the region's river_breaches.toml, and each one's outcome."""
    from .scenario import RiverBreach, river_breaches, stamp

    sites = river_breaches(region_dir)
    out, made = [], []

    def val(x):
        return x["value"] if isinstance(x, dict) and "value" in x else x

    for e in edits:
        if e["change"] != "river-breach":
            continue
        label = f"{e['site']}: river levee breached at {e['at']}"
        s = sites.get(e["site"])
        if s is None:
            out.append({"edit": label, "made": False, "why": f"no site {e['site']!r} in the region's river_breaches.toml"})
            continue
        fp = s["floodplain"]
        b = RiverBreach(f"river_{e['site']}", s["reach"], float(val(s["at_m"])), float(val(s["crest_m"])),
                        float(e.get("width_m", val(s["width_m"]))), float(val(s["coef"])),
                        tuple(float(val(x)) for x in fp["levels_m"]), tuple(float(val(x)) for x in fp["areas_m2"]),
                        stamp(e["at"]), s["level"]["gauge"], float(val(s["level"].get("offset_m", 0.0))),
                        int(val(s.get("open_min", 60))))
        made.append(b)
        out.append({"edit": label, "made": True,
                    "how": f"{s['name']}: {b.width_m:g} m wide at {b.at_m / 1000:.1f} km along {b.reach}, the floodplain a pool; "
                           "a rough guide: the routing model is not a flood model"})
    return made, out


def run_job(jid: str, jobs: Path = JOBS, data: Path = DATA, code: Path = CODE) -> dict:
    """Run one what-if; returns what to add to its status."""
    from fdmr_store import Store

    from . import delta, publish
    from .region import load_region

    spec = json.loads((jobs / jid / "spec.json").read_text(encoding="utf-8"))
    rid = spec["region"]
    work = jobs / jid / "work"
    shutil.rmtree(work, ignore_errors=True)
    region_dir = work / "region"
    shutil.copytree(code / "regions" / rid, region_dir)
    blocks = json.loads((code / "ui" / "public" / "blocks.json").read_text(encoding="utf-8"))
    kinds = {b["id"]: b.get("kind", "") for b in blocks.get("regions", {}).get(rid, {}).get("blocks", [])}
    outcomes, extra = make_edits(region_dir, rid, spec["edits"], kinds)
    live_geo = data / "publish" / rid / "current" / "geometry"

    def geometry(reach: str):  # a reach's published geometry, from the live cycle (the Delta's channels are DWR's)
        p = live_geo / f"{reach}.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None

    more, touched = part_edits(region_dir, spec["edits"], geometry, code)
    outcomes += more
    releases, breaches, more = scenario_of(region_dir, spec["edits"])
    outcomes += more
    cut, more = river_breaches_of(region_dir, spec["edits"])
    outcomes += more
    if not any(o["made"] for o in outcomes):
        raise ValueError("none of the edits could be made: " + "; ".join(f"{o['edit']} ({o['why']})" for o in outcomes))
    store_path = data / "store" / "fdmr.sqlite"
    store = Store(store_path)
    cal = data / "calibration" / f"{rid}.json"
    calibration = json.loads(cal.read_text(encoding="utf-8")) if cal.exists() else None

    added = publish.river_changes(region_dir, store, releases, calibration, river_breaches=cut) if releases or cut else []
    dsm2 = delta.load(region_dir)
    # The Delta's live inputs a changed gauge's flow feeds: the same series in the store.
    live_inputs = {(f["source"], f["site"], f["parameter"]) for f in (dsm2 or {}).get("live", [])}
    reaches_delta = [a for a in added if (a.source, a.site, a.parameter) in live_inputs]
    dsm2_edited = any(o["made"] and "dsm2.toml" in o.get("how", "") for o in outcomes)
    from fdmr_plugins import carve

    dsm2_edited = dsm2_edited or bool(dsm2 and carve.block_of_reach(region_dir, dsm2.get("reach", "delta")) in touched)
    flows = "ours" if breaches else extra["flows"]
    assumptions = []
    region0 = load_region(region_dir)
    fed = {a.site for a in reaches_delta}
    for r in sorted({c.reach for c in releases} | {b.reach for b in cut}):
        chain = downstream_order(region0, [r])
        sites = {g.site for y in chain for g in region0.gauges_for(y)}
        if dsm2 and not sites & fed:
            assumptions.append(f"{r}'s change does not reach the Delta's run: none of the gauges below it is one of the Delta's inputs")
    if dsm2 and (breaches or reaches_delta or dsm2_edited or flows):
        from . import scenario

        scenario.write(work / "scenario.json", {"added": reaches_delta, "breaches": breaches, "flows": flows})
        rc = delta.main([str(region_dir), str(store_path), str(work / "runs"), "--publish", str(work / "delta"),
                         "--what-if", str(work / "scenario.json")])
        if rc:
            raise RuntimeError(f"the Delta's run failed ({rc})")
        delta_reach = work / "delta" / "latest"
        assumptions.append("the Delta run again with the what-if" + (" on our own solver" if flows == "ours" else ""))
    else:
        delta_reach = data / "delta" / rid / "published" / "latest"
        if dsm2:
            assumptions.append("the Delta is the live run: the what-if does not reach it")
    # An open-data network (#152): run again on the copy where a part of it was edited or carved (#178), else the live run.
    from . import network_run

    net = network_run.network_reach(region0)
    network_reach = None
    if net is not None:
        if carve.block_of_reach(region_dir, net["id"]) in touched:
            network_reach = network_run.run(region_dir, store, work / "network", keep=1)
            assumptions.append(f"the {net['id']} network run again with the what-if, on our own solver")
        else:
            network_reach = data / "network" / rid / "published" / "latest"
            assumptions.append(f"the {net['id']} network is the live run: the what-if does not reach it")
    extras = [p for p in [delta_reach, network_reach] + [data / k / rid / "published" / "latest" for k in ("bay", "coast", "canals")]
              if p is not None and (p / "reach.json").exists()]
    assumptions.append("the Bay, the coast and the canals are the live forecast's: a what-if does not change NOAA's forecasts")
    about = {"id": jid, "title": spec.get("title", ""), "received": status(jid, jobs).get("received"),
             "base": spec.get("base", {}), "edits": outcomes, "assumptions": assumptions}
    carved = carved_blocks(region_dir, {o["block"] for o in outcomes if o.get("made") and o.get("block")})
    if carved:  # the blocks a what-if carved out and their cuts, for the viewer and the model editor (#178)
        about["blocks"] = carved
    out = data / "publish" / rid / "whatif" / jid
    out.mkdir(parents=True, exist_ok=True)
    region = load_region(region_dir)
    cdir = publish.publish(region_dir, store, out, 14, datums=publish.held_datums(region, store), ahead=14,
                           calibration=calibration, extra_reaches=extras,
                           whatif={"id": jid, "releases": releases, "river_breaches": cut, "maths": extra["maths"], "about": about})
    publish.prune(out, 1)
    listing(data / "publish" / rid / "whatif", jid, about)
    if os.environ.get("FDMR_WHATIF_KEEP_WORK") != "1":
        shutil.rmtree(work, ignore_errors=True)
    return {"published": f"data/{rid}/whatif/{jid}/current/", "cycle": cdir.name, "edits": outcomes}


def carved_blocks(region_dir: Path, ids: set[str]) -> list[dict]:
    """The carved blocks' descriptors as the what-if publishes them: id, parent, parts, values and cut ports."""
    out = []
    for i in sorted(ids):
        f = Path(region_dir) / "blocks" / f"{i}.toml"
        if not f.exists():
            continue
        b = tomllib.loads(f.read_text(encoding="utf-8"))["block"]
        out.append({"id": i, "type": b["type"], "carved_from": b["carved_from"], "reach": b.get("reach"), "name": b.get("name", ""),
                    "parts": b.get("parts", {}), "laws": b.get("laws", {}),
                    "values": {k: v.get("value") if isinstance(v, dict) else v for k, v in b.get("values", {}).items()},
                    "ports": [{k: p[k] for k in ("id", "kind", "joins", "role", "where", "quantities") if k in p} for p in b.get("port", [])]})
    return out


def listing(root: Path, jid: str, about: dict, keep: int = KEEP) -> None:
    """The region's what-if file sets, newest first (whatif/index.json); the oldest past `keep` removed."""
    p = root / "index.json"
    have = json.loads(p.read_text(encoding="utf-8")).get("whatifs", []) if p.exists() else []
    have = [w for w in have if w["id"] != jid]
    have.insert(0, {"id": jid, "title": about["title"], "finished": utc(time.time()), "path": f"{jid}/current/",
                    "edits": [o["edit"] for o in about["edits"] if o["made"]]})
    for w in have[keep:]:
        shutil.rmtree(root / w["id"], ignore_errors=True)
    _write(p, {"format": "fdmr-whatifs", "whatifs": have[:keep]})


@contextlib.contextmanager
def _no_cycle(lock: Path):
    """Yields whether no cycle is running now (the cycle's lock is free); never holds it past the test."""
    # Only the queue worker needs POSIX locks. The editor and the scenario
    # reader can validate a specification on any platform.
    import fcntl

    with open(lock, "a") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            yield False
            return
        fcntl.flock(f, fcntl.LOCK_UN)
        yield True


def _mark_stopped(jobs: Path) -> None:
    """A job still "running" while the experiments' lock is free (the caller
    holds it) was stopped from outside: marked failed, to be sent again."""
    for p in sorted(jobs.glob("*/status.json")):
        if (st := json.loads(p.read_text(encoding="utf-8"))).get("status") == "running":
            _set(st["id"], jobs, status="failed", finished=utc(time.time()),
                 error="stopped before it finished: most likely out of memory while a cycle ran beside it "
                       "(the runner gives way to its cycles), or the runner restarted. Send it again.")


def spare_turn(jobs: Path = JOBS, code: Path = CODE, now: float | None = None, counters=None) -> str | None:
    """A turn's sample of the host's use, and, when nothing waits and the
    host has been quiet, the next menu item queued as a spare-time run (#159). Returns its id."""
    from . import whatif_menu

    now = time.time() if now is None else now
    samples = whatif_menu.sample(jobs, now, **({"counters": counters} if counters else {}))
    settings = whatif_menu.spare_settings(code)
    if settings is None or queued(jobs) or not whatif_menu.quiet(samples, now, *settings):
        return None
    nxt = whatif_menu.next_spare(code, jobs, now, status)
    if nxt is None:
        return None
    region, item = nxt
    menu = whatif_menu.load(code / "regions" / region)
    per = whatif_menu.period(now, int(menu.get("period_h", 6)))
    s = enqueue(whatif_menu.spec(region, menu, item, now), jobs, now, who="spare", menu={"region": region, "item": item, "period": per})
    print(f"the host has been quiet: {region} {item} queued as a spare-time run", flush=True)
    return s["id"]


def work_once(jobs: Path = JOBS, runner=run_job, code: Path = CODE) -> str | None:
    """Run the first waiting what-if, if any, when no cycle is running and
    no experiment or other what-if holds the experiments' lock; with none
    waiting, a menu item in spare time (`spare_turn`). Returns its id."""
    from .lock import CYCLE_LOCK, EXPERIMENT_LOCK, EXPERIMENT_NICE, held

    with contextlib.suppress(OSError, ValueError):
        spare_turn(jobs, code)
    waiting = queued(jobs)
    if not waiting:
        # Nothing to start, but one killed from outside must still be marked,
        # or it says "running" for ever (the breach what-if of 30 Nov 2026).
        with contextlib.suppress(TimeoutError), held(EXPERIMENT_LOCK, wait_s=0, what="what-if sweep"):
            _mark_stopped(jobs)
        return None
    with _no_cycle(CYCLE_LOCK) as free:
        if not free:
            print("a cycle is running: the what-if waits for the next turn", flush=True)
            return None
    try:
        with held(EXPERIMENT_LOCK, wait_s=60, what="what-if"):
            with contextlib.suppress(OSError):
                os.nice(max(0, EXPERIMENT_NICE - os.nice(0)))
            _mark_stopped(jobs)
            jid = queued(jobs)[0] if queued(jobs) else None
            if jid is None:
                return None
            _set(jid, jobs, status="running", started=utc(time.time()))
            t = time.time()
            try:
                done = runner(jid, jobs)
                _set(jid, jobs, status="done", finished=utc(time.time()), seconds=round(time.time() - t), **done)
            except Exception as e:  # noqa: BLE001  recorded in its status; the next job runs next time
                traceback.print_exc()
                _set(jid, jobs, status="failed", finished=utc(time.time()), seconds=round(time.time() - t),
                     error=f"{type(e).__name__}: {e}"[:1000])
            return jid
    except TimeoutError:
        print("an experiment or another what-if holds the lock: next turn", flush=True)
        return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8092)
    w = sub.add_parser("work")
    w.add_argument("--once", action="store_true", help="one job at most, then stop (the timer's way)")
    sub.add_parser("new-key")
    sub.add_parser("list")
    sub.add_parser("quiet")
    a = ap.parse_args(argv)
    if a.cmd == "serve":
        srv = server(a.host, a.port)
        print(f"what-ifs on http://{a.host}:{a.port}/whatif, jobs in {JOBS}, key hash {KEY_FILE}", flush=True)
        srv.serve_forever()
    elif a.cmd == "work":
        while True:
            jid = work_once()
            if a.once or jid is None:
                return 0
    elif a.cmd == "new-key":
        key = new_key()
        print(f"The owner's key (shown once; enter it in the model editor, 'Owner's key'):\n{key}\n"
              f"Its SHA-256 is in {KEY_FILE}.")
    elif a.cmd == "list":
        for p in sorted(JOBS.glob("*/status.json")) if JOBS.exists() else []:
            st = json.loads(p.read_text(encoding="utf-8"))
            print(f"{st['id']}  {st['status']:8s} {st.get('who', 'owner'):7s} {st.get('region', '')}  {st.get('title', '')}")
    elif a.cmd == "quiet":  # what the spare-time check reads, to see whether it is the whole host's (#159)
        from . import whatif_menu

        c0 = whatif_menu.cpu_counters()
        time.sleep(5)
        c1 = whatif_menu.cpu_counters()
        if not (c0 and c1):
            print("no /proc/stat here")
            return 1
        print(f"processors in use over 5 s, as /proc/stat reads here: {(c1[0] - c0[0]) / max(c1[1] - c0[1], 1):.3f} of all "
              f"(compare with the host's own top or /proc/stat on the host); samples kept in {JOBS / whatif_menu.SAMPLES}; "
              f"spare-time settings {whatif_menu.spare_settings(CODE)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
