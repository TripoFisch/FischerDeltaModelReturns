"""The prediction ledger (issue #9): what each cycle predicted at every check
point, kept beside what the cycle was built from, and scored against what was
measured once the time has come.

- Check points: every map station where a model covers it (overlays.toml, the
  quality fields: temperature, salinity, conductance), every river gauge
  below a release (region.toml `role = "main"`: flow at its element), and
  every network flow check that names its channel (dsm2.toml [[checks]] with
  `channel`: the channel's flow, the mean of its two ends). Optional network conductance
  checks require the assigned channel to agree with the gauge location.
- Recorded: from each distinct issued cycle, irrespective of sensor lag,
  each point's predicted value at the cycle's time and ahead of it, hourly to
  48 hours and six-hourly after (LEADS_S), read from the published files
  themselves, as the map shows them. Beside them, the cycle's own description
  of how it was made (index.json, without its large arrays).
- Scored: each prediction whose time has passed against the reading nearest
  that time (within MATCH_S), as measured less predicted, grouped by kind of
  cycle (`live`, or `hindcast`: a run made afterwards as of a past time),
  reach, quantity and lead time (LEAD_BANDS), over the last WINDOW_DAYS days;
  beside it the same for persistence, the benchmark that nothing changes (the
  last reading at the cycle's time, held), and the skill against it
  (1 - RMS / persistence's RMS: above 0 beats it, 1 is perfect).
- Drawn: each scored station's hourly series over the same window, measured
  beside each issue day's forecast, persistence and the source model
  (station_series, #146), small enough to publish nightly.

The ledger is one SQLite file per region, apart from the measurement store.
Nothing here changes a prediction: it only keeps and scores them.
"""

from __future__ import annotations

import calendar
import json
import sqlite3
import time
import zlib
from pathlib import Path

import numpy as np

from fdmr_store import Store

from .baselines import persistence as _persistence, related_values as _related_values
from .region import load_region

HOUR = 3600
EVERY_S = 6 * HOUR - 15 * 60  # optional sampling outside the scheduled publisher
LEADS_S = [h * HOUR for h in range(0, 48)] + [h * HOUR for h in range(48, 15 * 24 + 1, 6)]
MATCH_S = 30 * 60  # a reading counts for a prediction within this of its time
WINDOW_DAYS = 30  # scores cover the last 30 days of kept cycles (FDMR's choice)
LEAD_BANDS = [("0-6 h", 0, 6), ("6-24 h", 6, 24), ("1-2 days", 24, 48), ("2-5 days", 48, 120), ("5-15 days", 120, 361)]
MODEL_NEAR_KM = 1.0  # km: a station is compared with a reach it stands within this of (FDMR's choice)
BIG_KEYS = ("certainty", "lines")  # index.json arrays too large to keep with every cycle

SCHEMA = """
CREATE TABLE IF NOT EXISTS cycles (
    cycle INTEGER NOT NULL, kind TEXT NOT NULL DEFAULT 'live', recorded INTEGER NOT NULL, made TEXT NOT NULL,
    PRIMARY KEY (cycle, kind));
CREATE TABLE IF NOT EXISTS points (
    id INTEGER PRIMARY KEY, reach TEXT NOT NULL, source TEXT NOT NULL, site TEXT NOT NULL,
    parameter TEXT NOT NULL, field TEXT NOT NULL, element INTEGER NOT NULL, name TEXT, relation TEXT,
    UNIQUE (reach, source, site, parameter, field, element, relation));
CREATE TABLE IF NOT EXISTS predictions (
    cycle INTEGER NOT NULL, kind TEXT NOT NULL DEFAULT 'live', point INTEGER NOT NULL, t INTEGER NOT NULL, value REAL NOT NULL,
    source REAL,
    PRIMARY KEY (cycle, kind, point, t)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS publication_receipts (
    cycle INTEGER NOT NULL, kind TEXT NOT NULL, published INTEGER NOT NULL,
    PRIMARY KEY (cycle, kind));
CREATE TABLE IF NOT EXISTS failed_cycles (
    cycle INTEGER NOT NULL, kind TEXT NOT NULL, token TEXT NOT NULL, recorded INTEGER NOT NULL, made TEXT NOT NULL,
    PRIMARY KEY (cycle, kind, token)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS failed_predictions (
    cycle INTEGER NOT NULL, kind TEXT NOT NULL, token TEXT NOT NULL, point INTEGER NOT NULL, t INTEGER NOT NULL,
    value REAL NOT NULL, source REAL,
    PRIMARY KEY (cycle, kind, token, point, t)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS baseline_snapshots (
    cycle INTEGER NOT NULL, kind TEXT NOT NULL, point INTEGER NOT NULL, state TEXT NOT NULL,
    PRIMARY KEY (cycle, kind, point)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS failed_baseline_snapshots (
    cycle INTEGER NOT NULL, kind TEXT NOT NULL, token TEXT NOT NULL, point INTEGER NOT NULL, state TEXT NOT NULL,
    PRIMARY KEY (cycle, kind, token, point)) WITHOUT ROWID;
"""
# `source` is the source model's own value at the same point and time, before
# our correction (NOAA's forecast as NOAA gives it, a river's temperature
# before it is corrected toward its stations), where the reach publishes it
# (index.json, a reach's `source_fields`); NULL where it has none (#103).
# A cycle is keyed by its time and its kind, so a hindcast made as of a past
# time never replaces the live cycle kept at that same time (#54).


def connect(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(str(path))
    db.executescript(SCHEMA)
    _migrate(db)
    # Older ledgers gain kind by rebuilding predictions. Create this index
    # afterwards so it survives the rebuild and supports ordered point reads.
    db.execute("CREATE INDEX IF NOT EXISTS predictions_point_cycle_kind_t ON predictions(point,cycle,kind,t)")
    return db


def _migrate(db: sqlite3.Connection) -> None:
    """Bring a ledger from before #54 (cycles keyed by time alone) to the
    schema above, keeping everything in it: each prediction takes its cycle's kind."""
    cols = lambda t: [r[1] for r in db.execute(f"PRAGMA table_info({t})")]  # noqa: E731
    if "relation" not in cols("points"):  # a ledger from before sediment was scored (#40)
        db.execute("ALTER TABLE points ADD COLUMN relation TEXT")
    constraints = [row[1] for row in db.execute("PRAGMA index_list(points)") if row[2]]
    if any("relation" not in [r[2] for r in db.execute(f'PRAGMA index_info("{name}")')] for name in constraints):
        # Preserve old point IDs and predictions. New conversion calibrations
        # must acquire their own identity instead of reusing the first relation.
        points = [(*row[:-1], json.dumps(json.loads(row[-1]), sort_keys=True, separators=(",", ":")) if row[-1] else None)
                  for row in db.execute("SELECT id,reach,source,site,parameter,field,element,name,relation FROM points")]
        db.commit()
        db.execute("BEGIN")
        try:
            db.execute("""CREATE TABLE points_calibrated (
                id INTEGER PRIMARY KEY, reach TEXT NOT NULL, source TEXT NOT NULL, site TEXT NOT NULL,
                parameter TEXT NOT NULL, field TEXT NOT NULL, element INTEGER NOT NULL, name TEXT, relation TEXT,
                UNIQUE (reach, source, site, parameter, field, element, relation))""")
            db.executemany("INSERT INTO points_calibrated VALUES (?,?,?,?,?,?,?,?,?)", points)
            db.execute("DROP TABLE points")
            db.execute("ALTER TABLE points_calibrated RENAME TO points")
            db.commit()
        except Exception:
            db.rollback()
            raise
    if "kind" not in cols("cycles"):  # a ledger from before hindcasts
        db.execute("ALTER TABLE cycles ADD COLUMN kind TEXT NOT NULL DEFAULT 'live'")
    if "kind" in cols("predictions"):
        _add_source(db, cols)
        return
    db.commit()
    db.executescript("""
        BEGIN;
        CREATE TABLE predictions_k (
            cycle INTEGER NOT NULL, kind TEXT NOT NULL DEFAULT 'live', point INTEGER NOT NULL, t INTEGER NOT NULL, value REAL NOT NULL,
            PRIMARY KEY (cycle, kind, point, t)) WITHOUT ROWID;
        INSERT INTO predictions_k SELECT p.cycle, COALESCE(c.kind, 'live'), p.point, p.t, p.value
            FROM predictions p LEFT JOIN cycles c ON c.cycle = p.cycle;
        DROP TABLE predictions;
        ALTER TABLE predictions_k RENAME TO predictions;
        CREATE TABLE cycles_k (
            cycle INTEGER NOT NULL, kind TEXT NOT NULL DEFAULT 'live', recorded INTEGER NOT NULL, made TEXT NOT NULL,
            PRIMARY KEY (cycle, kind));
        INSERT INTO cycles_k SELECT cycle, kind, recorded, made FROM cycles;
        DROP TABLE cycles;
        ALTER TABLE cycles_k RENAME TO cycles;
        COMMIT;
    """)
    _add_source(db, cols)


def _add_source(db: sqlite3.Connection, cols) -> None:
    """A ledger from before the source model was kept (#103) gains its column, empty."""
    if "source" not in cols("predictions"):
        db.execute("ALTER TABLE predictions ADD COLUMN source REAL")
    db.commit()


def stamp(t: str | int) -> int:
    """A published time ("2026-11-26T17:45Z") as UTC seconds."""
    return calendar.timegm(time.strptime(t, "%Y-%m-%dT%H:%MZ")) if isinstance(t, str) else int(t)


# --- Check points --------------------------------------------------------------------------


def _station_element(gauge, overlay, geometry) -> int | None:
    """Find the observed station on this issue's river, independent of its survey.

    An explicit station check may never quietly revert to the survey position.
    Require one matching source and site and a nearby section of the right reach.
    """
    from fdmr_geo import nearest_on_line

    from . import overlays
    from .geometry import MAX_SNAP_M

    sites = [s for s in overlay.get("stations", []) if s["site"] == gauge.site
             and overlays.station_source(overlay, s) == gauge.source]
    lines = geometry.get("lines") or []
    if len(sites) != 1 or not lines or len(lines) != len(geometry["elements"]):
        return None
    station = sites[0]
    if station.get("lon") is None or station.get("lat") is None:
        return None
    point = (station["lon"], station["lat"])
    distance, element = min(((nearest_on_line(line, point)[2], i)
                             for i, line in enumerate(lines) if len(line) >= 2),
                            default=(float("inf"), None))
    return element if distance <= MAX_SNAP_M else None


def _channel_conductance(checks: list[dict], net: str, geometry: dict, store: Store, now: int,
                         points: list[dict]) -> list[dict]:
    """Keep the specified channel and position. Never snap a gauge to an adjacent waterway."""
    from collections import Counter

    import fdmr_geo

    from .geometry import MAX_SNAP_M

    elements, lines = geometry["elements"], geometry.get("lines", [])
    if len(lines) != len(elements):
        return []
    indices = {e["id"]: i for i, e in enumerate(elements)}
    occurrences = Counter(e["id"] for e in elements)
    nodes = {n["id"]: [n["lon"], n["lat"]] for n in geometry.get("nodes", [])}
    existing = {(p["source"], p["site"], p["parameter"]) for p in points}
    accepted = []
    for c in checks:
        key = (c["source"], c["site"], c["parameter"])
        if key in existing or occurrences[c["channel"]] != 1 or store.unit(*key) != "uS/cm":
            continue
        i = indices[c["channel"]]
        e, line = elements[i], lines[i]
        if (len(line) < 2 or e["up"] == e["down"] or nodes.get(e["up"]) != line[0]
                or nodes.get(e["down"]) != line[-1]):
            continue
        # The catalog uses hydraulic feet from the upstream end. Map its
        # fraction along the actual polyline, whose surveyed length differs.
        length, at = e["end_m"] - e["start_m"], c["distance"] * 0.3048
        if not (length > 0 and 0 <= at <= length):
            continue
        distances = fdmr_geo.along(line)
        if not distances[-1] > 0:
            continue
        xy = tuple(np.interp(at / length * distances[-1], distances, axis) for axis in zip(*line))
        if not fdmr_geo.distance_m(c["point"], xy) <= MAX_SNAP_M:
            continue
        # A missing or later-only series must not enlist a new check point.
        if store.last_value(*key, now - WINDOW_DAYS * 86400, now + 1) is None:
            continue
        accepted.append({"reach": net, "source": c["source"], "site": c["site"], "parameter": c["parameter"],
                         "field": "ec", "element": i, "name": c["name"]})
        existing.add(key)
    return accepted


def check_points(region_dir: Path, cdir: Path, index: dict, store: Store) -> list[dict]:
    """Where predictions can be checked, each {reach, source, site, parameter,
    field, element, name}: `field` is the published field (`flow` meaning the
    mean of a network channel's two ends where it has two). A station counts
    for what it has measured (in the store)."""
    from . import delta, overlays

    reaches = {r["id"]: r for r in index["reaches"]}
    points: list[dict] = []
    # Map stations, against whichever reach's quality covers them (its geometry
    # only: the values are read later, for the points found).
    ocfg = overlays.load(region_dir) or {}
    lookups = overlays.model_lookups(cdir, index, load=False)
    for st in ocfg.get("stations", []):
        near = None
        for lk in lookups:
            c, d = lk.station_channel(st)
            if d <= MODEL_NEAR_KM and (near is None or d < near[2]):
                near = (lk, c, d)
        if not near:
            continue
        src = overlays.station_source(ocfg, st)
        for p, f in overlays.SHOWN.items():
            if f and f in reaches[near[0].reach].get("quality_fields", []) and store.latest(src, st["site"], p):
                points.append({"reach": near[0].reach, "source": src, "site": st["site"], "parameter": p,
                               "field": f, "element": int(near[1]), "name": st["name"]})
    # River gauges below each release: flow at the gauge's element.
    region = load_region(region_dir)
    for g in region.gauges:
        r = reaches.get(g.reach)
        line = region_dir / f"{g.reach}.json"
        if g.role != "main" or not r or r.get("network") or r.get("dims") != 1 or not line.exists():
            continue
        at = json.loads(line.read_text(encoding="utf-8")).get("gauges_m", {})
        x = at.get(g.site, at.get(g.usgs_site or ""))
        if x is None:
            continue
        geometry = json.loads((cdir / "geometry" / f"{g.reach}.json").read_text(encoding="utf-8"))
        els = geometry["elements"]
        if g.flow_check_at_station:
            k = _station_element(g, ocfg, geometry)
        else:
            # A gauge below where the reach is drawn to (region.toml `drawn_to`, #187) is not on it.
            k = next((i for i, e in enumerate(els) if e["start_m"] <= x < e["end_m"]),
                     len(els) - 1 if abs(x - els[-1]["end_m"]) <= 1 else None)
        if k is not None:
            points.append({"reach": g.reach, "source": g.source, "site": g.site, "parameter": g.parameter,
                           "field": "flow", "element": k, "name": g.name})
    # A network's flow checks that name their channel.
    dcfg = delta.load(region_dir) or {}
    net = dcfg.get("reach")
    if net in reaches and (cdir / "geometry" / f"{net}.json").exists():
        geometry = json.loads((cdir / "geometry" / f"{net}.json").read_text(encoding="utf-8"))
        ids = {e["id"]: i for i, e in enumerate(geometry["elements"])}
        for c in dcfg.get("checks", []):
            if "channel" in c and c["channel"] in ids:
                points.append({"reach": net, "source": c["source"], "site": c["site"], "parameter": c.get("parameter", "discharge"),
                               "field": "flow", "element": ids[c["channel"]], "name": c["name"]})
        # Sediment against turbidity gauges, through each one's published
        # turbidity-to-SSC relation (dsm2.toml [[sediment_checks]]): the
        # measurement is turned into SSC when scored.
        if "ssc" in reaches[net].get("quality_fields", []):
            for c in dcfg.get("sediment_checks", []):
                if c.get("channel") in ids and store.latest(c["source"], c["site"], c["parameter"]):
                    points.append({"reach": net, "source": c["source"], "site": c["site"], "parameter": c["parameter"],
                                   "field": "ssc", "element": ids[c["channel"]], "name": c["name"],
                                   "relation": json.dumps({"a": c["relation"]["a"], "b": c["relation"]["b"]})})
        if "ec" in reaches[net].get("quality_fields", []) and (checks := delta.conductance_checks(dcfg, ocfg)):
            points.extend(_channel_conductance(checks, net, geometry, store, stamp(index["now"]), points))
    return points


# --- Reading the published values ----------------------------------------------------------


def series(cdir: Path, entry: dict, time_axis: dict, field: str, columns: list[int], t_from: int) -> tuple[int, int, np.ndarray] | None:
    """A published field's values at some elements from the day holding
    `t_from` on: (t0, step, values[step, column]). `flow` on a network is the
    mean of `flow_up` and `flow_down`."""
    from .cycle_fields import read_days

    quality = field not in ("flow", "flow_up", "flow_down", "area", "level", "velocity", "volume")
    two_ends = entry.get("network") or entry.get("kind") == "canal-network"  # flow at each end of a channel
    names = ["flow_up", "flow_down"] if field == "flow" and two_ends else [field]
    # Each day in its place in time; a missing day is NaN, never closed up (#59).
    t0, step, got = read_days(cdir, entry["id"], time_axis["days"], names, "quality" if quality else "flow",
                              columns=columns, skip_before=t_from, dtype=np.float32)
    if t0 is None or not all(np.isfinite(got[nm]).any() for nm in names):
        return None
    return t0, step, np.mean([got[nm] for nm in names], axis=0)


from .cycle_fields import at_times  # noqa: E402  (values at times, linear between steps; kept here for its callers)


# --- Recording -----------------------------------------------------------------------------


def made_of(index: dict) -> dict:
    """The cycle's own account of how it was made: index.json without its large arrays."""
    return {**{k: v for k, v in index.items() if k != "reaches"},
            "reaches": [{k: v for k, v in r.items() if k not in BIG_KEYS} for r in index["reaches"]]}


def _keep_issue(db, now, kind, token, every_s, version=None):
    """Decide inside the recording transaction. Archive a superseded live attempt in full."""
    if kind == "hindcast":
        return True
    live = kind == "live" or kind.startswith("live:")
    existing = db.execute("""
        SELECT c.made, r.published FROM cycles c LEFT JOIN publication_receipts r USING (cycle, kind)
        WHERE c.cycle=? AND c.kind=?""", (now, kind)).fetchone()
    if existing is not None:
        made, published = existing
        old_token = (_made(made) or {}).get("publication_token")
        if not live or published is not None or not old_token or not token or old_token == token:
            return False
        if db.execute("SELECT 1 FROM failed_cycles WHERE cycle=? AND kind=? AND token=?", (now, kind, token)).fetchone():
            return False  # stale invocation of an already superseded build
        db.execute("""INSERT INTO failed_cycles (cycle,kind,token,recorded,made)
                      SELECT cycle,kind,?,recorded,made FROM cycles WHERE cycle=? AND kind=?""", (old_token, now, kind))
        db.execute("""INSERT INTO failed_predictions (cycle,kind,token,point,t,value,source)
                      SELECT cycle,kind,?,point,t,value,source FROM predictions WHERE cycle=? AND kind=?""", (old_token, now, kind))
        db.execute("DELETE FROM predictions WHERE cycle=? AND kind=?", (now, kind))
        db.execute("""INSERT INTO failed_baseline_snapshots (cycle,kind,token,point,state)
                      SELECT cycle,kind,?,point,state FROM baseline_snapshots WHERE cycle=? AND kind=?""", (old_token, now, kind))
        db.execute("DELETE FROM baseline_snapshots WHERE cycle=? AND kind=?", (now, kind))
        return True
    # Read only the time interval that could suppress this sample. Confirmed
    # publications and pre-token legacy records count toward the live cadence.
    recent = db.execute("""
        SELECT c.made,r.published FROM cycles c LEFT JOIN publication_receipts r USING (cycle,kind)
        WHERE c.kind=? AND c.cycle>? ORDER BY c.cycle DESC""", (kind, now - every_s))
    for made, published in recent:
        previous = _made(made) or {}
        if not live or published is not None or not previous.get("publication_token"):
            # Keep the first issue of a changed code/region/calibration rather
            # than leaving its first hours absent from the matched contest.
            return bool(live and version and previous.get("model_version") != version)
    return True


def record(db: sqlite3.Connection, region_dir: Path, cdir: Path, index: dict, store: Store, every_s: int = EVERY_S,
           kind: str = "live", only: set[str] | None = None) -> int:
    """Keep this cycle's predictions if the last kept cycle of its kind is
    `every_s` old (a hindcast is always kept); returns how many values were
    kept (0 when it is too soon). A model version other than the region's
    default is its own kind, `live:<id>` (#172), and keeps only the points
    on the reaches it publishes itself (`only`): the rest are the default's."""
    now = stamp(index["now"])
    with db:
        # Serialize the eligibility check, history copy and replacement with
        # receipt creation. A read/encoding/constraint failure restores the
        # original attempt and its full prediction set.
        if not db.in_transaction:
            db.execute("BEGIN IMMEDIATE")
        else:
            db.execute("UPDATE cycles SET recorded=recorded WHERE 0")  # acquire the write lock in the caller's transaction
        if not _keep_issue(db, now, kind, index.get("publication_token"), every_s, index.get("model_version")):
            return 0
        return _record_values(db, region_dir, cdir, index, store, now, kind, only)


def _record_values(db, region_dir, cdir, index, store, now, kind, only):
    from . import baseline_archive

    recorded = int(time.time())
    reaches = {r["id"]: r for r in index["reaches"]}
    pts = [p for p in check_points(region_dir, cdir, index, store) if only is None or p["reach"] in only]
    ids = []
    for p in pts:
        relation = json.dumps(json.loads(p["relation"]), sort_keys=True, separators=(",", ":")) if p.get("relation") else None
        key = (p["reach"], p["source"], p["site"], p["parameter"], p["field"], p["element"], relation)
        row = db.execute("SELECT id FROM points WHERE reach=? AND source=? AND site=? AND parameter=? AND field=? AND element=? AND relation IS ?", key).fetchone()
        if row is None:
            row = (db.execute("INSERT INTO points (reach, source, site, parameter, field, element, relation, name) VALUES (?,?,?,?,?,?,?,?)", (*key, p["name"])).lastrowid,)
        ids.append(row[0])
    ts = np.array([now + lead for lead in LEADS_S])
    rows = []
    groups: dict[tuple[str, str], list[int]] = {}
    for i, p in enumerate(pts):
        groups.setdefault((p["reach"], p["field"]), []).append(i)
    for (reach, field), members in groups.items():
        entry = reaches[reach]
        taxis, columns = entry.get("time", index["time"]), [pts[i]["element"] for i in members]
        got = series(cdir, entry, taxis, field, columns, now)
        if got is None:
            continue
        vals = at_times(*got, ts)
        # The source model's own value beside ours, where the reach publishes it (#103).
        sname = (entry.get("source_fields") or {}).get(field)
        sgot = series(cdir, entry, taxis, sname, columns, now) if sname else None
        svals = at_times(*sgot, ts) if sgot is not None else np.full_like(vals, np.nan)
        for col, i in enumerate(members):
            rows += [(now, kind, ids[i], int(t), float(v), float(sv) if np.isfinite(sv) else None)
                     for t, v, sv in zip(ts, vals[:, col], svals[:, col]) if np.isfinite(v)]
    db.execute("INSERT OR REPLACE INTO cycles (cycle, kind, recorded, made) VALUES (?,?,?,?)",
               (now, kind, recorded, zlib.compress(json.dumps(made_of(index), separators=(",", ":")).encode()).hex()))
    db.executemany("INSERT OR REPLACE INTO predictions (cycle, kind, point, t, value, source) VALUES (?,?,?,?,?,?)", rows)
    if kind == "live" or kind.startswith("live:"):
        for pid, point in zip(ids, pts):
            state = baseline_archive.capture(store, point, reaches[point["reach"]], now, recorded)
            db.execute("INSERT OR REPLACE INTO baseline_snapshots VALUES (?,?,?,?)",
                       (now, kind, pid, json.dumps(state, separators=(",", ":"), allow_nan=False)))
    return len(rows)


def mark_published(path: Path, index: dict, published: int) -> None:
    """Receipt after successful activation, only for records from this build.

    A failed or earlier build at the same nominal issue is never certified by
    a later retry. Old archives without a token have unknown publication time.
    """
    token = index.get("publication_token")
    if not token:
        return
    db = connect(path)
    try:
        db.execute("BEGIN IMMEDIATE")  # hold the recording lock through token check and receipt insertion
        issue = stamp(index["now"])
        for kind, made in db.execute("SELECT kind,made FROM cycles WHERE cycle=?", (issue,)):
            if (_made(made) or {}).get("publication_token") == token:
                db.execute("INSERT OR IGNORE INTO publication_receipts VALUES (?,?,?)", (issue, kind, published))
        db.commit()
    finally:
        db.close()


# --- Scoring -------------------------------------------------------------------------------


def _band(lead_s: int) -> str | None:
    h = lead_s / HOUR
    return next((name for name, a, b in LEAD_BANDS if a <= h < b), None)


def _summary(d: list[tuple[float, float | None]]) -> dict:
    """Pairs of (model misfit, persistence misfit), measured less predicted."""
    a = np.array([m for m, _ in d])
    out = {"pairs": int(a.size), "mean_misfit": round(float(a.mean()), 3), "rms_misfit": round(float(np.sqrt((a ** 2).mean())), 3)}
    both = [(m, x) for m, x in d if x is not None]  # persistence needs a reading at the cycle's time
    if both:
        am = np.array([m for m, _ in both])
        ap = np.array([x for _, x in both])
        rp = float(np.sqrt((ap ** 2).mean()))
        out["persistence_pairs"] = len(both)
        out["rms_persistence"] = round(rp, 3)
        if rp > 0:  # model and persistence on the same pairs
            out["skill_vs_persistence"] = round(1 - float(np.sqrt((am ** 2).mean())) / rp, 3)
    return out


def _matches(db: sqlite3.Connection, store: Store, t_from: int, now: int):
    """Every kept prediction from t_from to now that has a reading within
    MATCH_S of its time: (point row, kind, cycle, t, measured, predicted,
    persistence, source): persistence the last reading at the cycle's time
    (within 6 hours) or None; source the source model's value or None. The parameter is renamed where a turbidity gauge is
    scored as SSC."""
    for pid, reach, source, site, parameter, name, relation in db.execute(
            "SELECT id, reach, source, site, parameter, name, relation FROM points ORDER BY reach, name").fetchall():
        preds = db.execute("SELECT cycle, kind, t, value, source FROM predictions WHERE point=? AND t>=? AND t<=? "
                           "ORDER BY cycle, kind, t",
                           (pid, t_from, now)).fetchall()
        if not preds:
            continue
        parameter, mt, mv = _readings(store, source, site, parameter, relation, t_from, now)
        if not mt.size:
            continue
        point = {"reach": reach, "source": source, "site": site, "parameter": parameter, "name": name}
        for cycle, kind, t, value, src in preds:
            k = _nearest(mt, t)
            if k is None:
                continue
            yield point, kind, cycle, t, float(mv[k]), value, _persistence(mt, mv, cycle), src


def _readings(store: Store, source: str, site: str, parameter: str, relation: str | None, t_from: int, now: int):
    """A check point's readings from 30 days before t_from (for persistence) to
    now: (parameter, times, values). A turbidity gauge scored as SSC is turned
    into SSC through its relation, and its parameter renamed."""
    vs = [(v.t, v.value) for v in store.values(source, site, parameter, t_from - 30 * 86_400, now + MATCH_S, present=True)]
    if vs and relation:
        r = json.loads(relation)
        vs = list(zip([t for t, _ in vs], _related_values([v for _, v in vs], r)))
        parameter = f"ssc (from {parameter})"
    return parameter, np.array([t for t, _ in vs], dtype=np.int64), np.array([v for _, v in vs], dtype=float)


def _nearest(mt: np.ndarray, t: int) -> int | None:
    """The reading nearest time t, if one is within MATCH_S of it."""
    j = int(np.searchsorted(mt, t))
    cand = [k for k in (j - 1, j) if 0 <= k < len(mt)]
    if not cand:
        return None
    k = min(cand, key=lambda k: abs(int(mt[k]) - t))
    return k if abs(int(mt[k]) - t) <= MATCH_S else None


def score(db: sqlite3.Connection, store: Store, now: int, days: int = WINDOW_DAYS) -> dict:
    """Every kept prediction of the last `days` whose time has come, against
    the reading nearest its time: measured less predicted, by reach, quantity
    and lead time, overall and per point."""
    t_from = now - days * 86_400
    by_group: dict[tuple, list] = {}
    per_point: dict[tuple, dict] = {}
    for point, kind, cycle, t, measured, value, persist, _ in _matches(db, store, t_from, now):
        band = _band(t - cycle)
        if not band:
            continue
        d = (measured - value, None if persist is None else measured - persist)
        key = tuple(point.values())
        per_point.setdefault(key, {"point": point, "bands": {}})["bands"].setdefault((kind, band), []).append(d)
        by_group.setdefault((kind, point["reach"], point["parameter"], band), []).append(d)
    order = [n for n, *_ in LEAD_BANDS]
    points = [{**p["point"], "leads": {f"{kd} {b}": _summary(d) for (kd, b), d in
                                       sorted(p["bands"].items(), key=lambda kv: (kv[0][0], order.index(kv[0][1])))}}
              for p in per_point.values()]
    groups = [{"kind": k, "reach": r, "parameter": p, "lead": b, **_summary(d)}
              for (k, r, p, b), d in sorted(by_group.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2], order.index(kv[0][3])))]
    n_cycles = db.execute("SELECT kind, COUNT(*) FROM cycles WHERE cycle>=? GROUP BY kind", (t_from,)).fetchall()
    return {"generated": now, "window_days": days, "cycles": sum(n for _, n in n_cycles), "cycles_by_kind": dict(n_cycles),
            "lead_bands": order, "groups": groups, "points": points}


CLIM_YEARS = 15  # the climatology reads up to this many years of a point's record (FDMR's choice)
CLIM_MIN_YEARS = 3  # and is made only where the store holds at least this many years' days
CLIM_HALF_WIDTH = 7  # days either side of the day of the year
PST = 8 * HOUR


def _day_of_year(t: int) -> int:
    return time.gmtime(t - PST).tm_yday


def climatology(store: Store, source: str, site: str, parameter: str, before: int) -> dict[int, float] | None:
    """A check point's climatology (#132): each day of the year's mean of the
    store's daily means (PST days) over the CLIM_YEARS years before `before`,
    a week either side; None where the store holds fewer than CLIM_MIN_YEARS
    distinct years (the store keeps what the cycles fetched since November
    2026 unless backfilled: tools/validation/backfill_history.py)."""
    rows = store.daily_means(source, site, parameter, before - CLIM_YEARS * 366 * 86_400, before, PST)
    if len({time.gmtime(d).tm_year for d, _, _ in rows}) < CLIM_MIN_YEARS:
        return None
    by: dict[int, list[float]] = {}
    for d, v, _ in rows:
        by.setdefault(_day_of_year(d), []).append(v)
    out = {}
    for doy in range(1, 367):
        vals = [v for k in range(doy - CLIM_HALF_WIDTH, doy + CLIM_HALF_WIDTH + 1) for v in by.get((k - 1) % 366 + 1, [])]
        if vals:
            out[doy] = float(np.mean(vals))
    return out


def by_lead_day(db: sqlite3.Connection, store: Store, now: int, days: int = WINDOW_DAYS) -> list[dict]:
    """Forecast skill by lead time, day 1 (0-24 h ahead) to day 15, for the
    validation report (#103): per kind, reach, parameter and lead day, the
    standard measures (fdmr_plugins.measures: modelled less observed) of
    every kept prediction of the last `days` against its reading, and of
    persistence on the same pairs, with the skill against persistence; and,
    where the reach publishes its source model before our correction, the
    same for it (`source_model`, `skill_vs_source`): a correction must beat
    the source it corrects. Where the store holds years of a point's record,
    the same for its climatology (`climatology`, `skill_vs_climatology`,
    #132), made from its readings before the window (and 30 days more), so
    never from the readings it is scored on."""
    from fdmr_plugins import measures

    t_from = now - days * 86_400
    clim: dict[tuple, dict | None] = {}
    acc: dict[tuple, list] = {}
    for point, kind, cycle, t, measured, value, persist, src in _matches(db, store, t_from, now):
        day = int((t - cycle) // 86_400) + 1
        key = (point["source"], point["site"], point["parameter"])
        if key not in clim:  # a turbidity gauge scored as SSC has none: its readings are turbidity
            clim[key] = None if point["parameter"].startswith("ssc (from") else climatology(store, *key, t_from - 30 * 86_400)
        c = clim[key].get(_day_of_year(t)) if clim[key] else None
        acc.setdefault((kind, point["reach"], point["parameter"], day), []).append((measured, value, persist, src, c))
    out = []
    for (kind, reach, parameter, day), rows in sorted(acc.items()):
        o = [r[0] for r in rows]
        m = [r[1] for r in rows]
        p = [r[2] for r in rows]
        sv = [r[3] for r in rows]
        cv = [r[4] for r in rows]
        row = {"kind": kind, "reach": reach, "parameter": parameter, "lead_day": day,
               "model": measures.standard(o, m), "persistence": measures.standard(o, p),
               "skill_vs_persistence": measures.skill_vs(o, m, p)}
        if any(v is not None for v in sv):
            row["source_model"] = measures.standard(o, sv)
            row["skill_vs_source"] = measures.skill_vs(o, m, sv)
        if any(v is not None for v in cv):
            row["climatology"] = measures.standard(o, cv)
            row["skill_vs_climatology"] = measures.skill_vs(o, m, cv)
        out.append(row)
    return out


FORECAST_COLUMNS = ("point", "kind", "issue_day", "target_day", "lead_days", "n", "bias", "rmse", "crmse",
                    "correlation", "nse", "willmott", "persistence_n", "persistence_rmse", "skill_vs_persistence",
                    "source_n", "source_bias", "source_rmse", "skill_vs_source")


def forecast_days(db: sqlite3.Connection, store: Store, now: int, days: int = WINDOW_DAYS) -> dict:
    """How each day's forecast of each later day did (#103, for the review
    page of #131): per check point, kind of cycle, issue day (the UTC day of
    the cycle that made the forecast) and target day (the UTC day forecast),
    the standard measures (fdmr_plugins.measures: modelled less observed) of
    that issue day's predictions for that target day against the readings,
    and of persistence and of the source model (its own value before our
    correction, where the reach publishes one: NOAA's forecast as NOAA gives
    it, a river's temperature before its stations correct it) on the same
    pairs. Compact, for a page to read: `points` (reach, source, site,
    parameter, name), `columns` and `rows`, a row per (point, kind, issue
    day, target day); `point` is an index into `points`, days are
    YYYY-MM-DD, `lead_days` is target less issue. A missing measure is null:
    the source columns where a reach publishes no source model."""
    from fdmr_plugins import measures

    day = lambda t: time.strftime("%Y-%m-%d", time.gmtime(t))  # noqa: E731
    points: list[dict] = []
    index: dict[tuple, int] = {}
    acc: dict[tuple, list] = {}
    for point, kind, cycle, t, measured, value, persist, src in _matches(db, store, now - days * 86_400, now):
        key = tuple(point.values())
        if key not in index:
            index[key] = len(points)
            points.append(point)
        acc.setdefault((index[key], kind, cycle // 86_400, t // 86_400), []).append((measured, value, persist, src))
    r4 = lambda v: None if v is None else round(v, 4)  # noqa: E731
    rows = []
    for (p, kind, issue, target), prs in sorted(acc.items()):
        o = [x[0] for x in prs]
        m = [x[1] for x in prs]
        b = [x[2] for x in prs]
        sv = [x[3] for x in prs]
        s = measures.standard(o, m)
        po, pb = measures.pairs(o, b)
        so, sm = measures.pairs(o, sv)
        rows.append([p, kind, day(issue * 86_400), day(target * 86_400), int(target - issue), s["n"],
                     *(r4(s[k]) for k in ("bias", "rmse", "crmse", "correlation", "nse", "willmott")),
                     int(po.size), r4(measures.rmse(po, pb)), r4(measures.skill_vs(o, m, b)),
                     int(so.size), r4(measures.bias(so, sm)), r4(measures.rmse(so, sm)), r4(measures.skill_vs(o, m, sv))])
    return {"generated": now, "window_days": days, "days": "UTC", "error": "modelled less observed",
            "points": points, "columns": list(FORECAST_COLUMNS), "rows": rows,
            "versions": versions_by_day(db, now - days * 86_400, now)}


def versions_by_day(db: sqlite3.Connection, t_from: int, now: int) -> dict:
    """Which model made each issue day's forecasts: per UTC day and kind of
    cycle, each distinct `model_version` (code, region, calibration) of the
    cycles kept that day, from their own index.json (#131), with `version`,
    the model version it was, where its region names its versions (#172)."""
    out: dict[str, dict[str, list]] = {}
    for cycle, kind, made in db.execute("SELECT cycle, kind, made FROM cycles WHERE cycle>=? AND cycle<=? ORDER BY cycle",
                                        (t_from, now)):
        m = _made(made) or {}
        mv = m.get("model_version")
        if not mv:
            continue
        if m.get("version"):
            mv = {**mv, "version": m["version"]}
        seen = out.setdefault(time.strftime("%Y-%m-%d", time.gmtime(cycle)), {}).setdefault(kind, [])
        if mv not in seen:
            seen.append(mv)
    return out


def _made(text: str | None) -> dict | None:
    """A cycle's record of how it was made, as record() keeps it (zlib, as
    hex), or as plain JSON; None where there is none or it cannot be read."""
    if not text:
        return None
    for read in (lambda: zlib.decompress(bytes.fromhex(text)), lambda: text):
        try:
            got = json.loads(read())
            return got if isinstance(got, dict) else None
        except (ValueError, zlib.error):
            continue
    return None


# --- Station series ------------------------------------------------------------------------

SERIES_STEPS = 200  # a station's values are kept to 1/200 of their spread there, or a little finer (FDMR's choice)
LEADS_H = [lead // HOUR for lead in LEADS_S]


def _quantum(values: np.ndarray) -> float:
    """The step a station's values are kept to: the largest 1, 2 or 5 times a
    power of ten at most 1/SERIES_STEPS of their spread (of a tenth of their
    size where they do not vary)."""
    v = values[np.isfinite(values)]
    spread = float(v.max() - v.min()) if v.size else 0.0
    if spread <= 0:
        spread = float(np.abs(v).max()) * 0.1 if v.size else 0.0
    if spread <= 0:
        return 1.0
    most = spread / SERIES_STEPS
    e = int(np.floor(np.log10(most)))
    return max(float(f"{m}e{e}") for m in (1, 2, 5) if float(f"{m}e{e}") <= most * (1 + 1e-9))


def _changes(xs: list[int | None]) -> list[int | None]:
    """A list of whole numbers as changes: each value less the last value
    given before it (the first less 0); null stays null. A reader adds them up."""
    out: list[int | None] = []
    last = 0
    for x in xs:
        out.append(None if x is None else x - last)
        last = last if x is None else x
    return out


def station_series(db: sqlite3.Connection, store: Store, now: int, days: int = WINDOW_DAYS) -> dict:
    """Each scored station's hourly series over the last `days` (#146), for the
    validation page's drill-down: what was measured, hour by hour (the reading
    nearest each hour, within MATCH_S), and each issue day's forecast of the
    hours since (the first kept cycle of each UTC day, per kind), with
    persistence (the last reading at that cycle's time, held) and the source
    model's own value where the reach publishes one. Only check points with a
    prediction scored in the window. Every value is quantised, a whole number
    of the point's `q` (_quantum); the source model is given as its difference
    from our forecast; and each list is given as changes (_changes): small
    numbers, for a small file."""
    t_from = now - days * 86_400
    start = t_from - t_from % HOUR
    hours = (now - start) // HOUR + 1
    grid = start + HOUR * np.arange(hours, dtype=np.int64)
    lead_at = {lead: i for i, lead in enumerate(LEADS_S)}
    points = []
    for pid, reach, source, site, parameter, name, relation in db.execute(
            "SELECT id, reach, source, site, parameter, name, relation FROM points ORDER BY reach, name").fetchall():
        preds = db.execute("SELECT kind, cycle, t, value, source FROM predictions WHERE point=? AND t>=? AND t<=? ORDER BY kind, cycle, t",
                           (pid, t_from, now)).fetchall()
        if not preds:
            continue
        parameter, mt, mv = _readings(store, source, site, parameter, relation, t_from, now)
        if not mt.size or not any(_nearest(mt, t) is not None for _, _, t, _, _ in preds):
            continue  # nothing of it scored in the window
        near = [_nearest(mt, int(t)) for t in grid]
        measured = np.array([np.nan if k is None else mv[k] for k in near])
        # The first kept cycle of each UTC day, per kind: that day's forecast.
        first: dict[tuple[str, int], int] = {}
        for kind, cycle, *_ in preds:
            first.setdefault((kind, cycle // 86_400), cycle)
        runs: dict[tuple[str, int], dict] = {}
        for kind, cycle, t, value, src in preds:
            i = lead_at.get(t - cycle)
            if first[(kind, cycle // 86_400)] != cycle or i is None:
                continue
            r = runs.setdefault((kind, cycle), {"values": {}, "source": {}})
            r["values"][i] = value
            if src is not None:
                r["source"][i] = src
        every = np.concatenate([measured, [v for r in runs.values() for v in (*r["values"].values(), *r["source"].values())]])
        q = _quantum(every)
        quant = lambda v: None if v is None or not np.isfinite(v) else int(round(v / q))  # noqa: E731
        forecasts = []
        for (kind, cycle), r in sorted(runs.items()):
            n = max(r["values"]) + 1
            f = {"kind": kind, "issue_day": time.strftime("%Y-%m-%d", time.gmtime(cycle)), "cycle": int(cycle),
                 "persistence": quant(_persistence(mt, mv, cycle)), "values": _changes([quant(r["values"].get(i)) for i in range(n)])}
            if r["source"]:
                ours, theirs = [quant(r["values"].get(i)) for i in range(n)], [quant(r["source"].get(i)) for i in range(n)]
                f["source_less_forecast"] = _changes([None if a is None or b is None else b - a for a, b in zip(ours, theirs)])
            forecasts.append(f)
        points.append({"reach": reach, "source": source, "site": site, "parameter": parameter, "name": name, "q": q,
                       "measured": _changes([quant(v) for v in measured]), "forecasts": forecasts})
    return {"format": "fdmr-station-series", "version": [0, 1], "generated": now, "window_days": days, "days": "UTC",
            "start": int(start), "step": HOUR, "hours": int(hours), "leads_h": LEADS_H, "points": points}


def record_issued(db: sqlite3.Connection, region_dir: Path, cdir: Path, index: dict, store: Store,
                  kind: str = "live", only: set[str] | None = None) -> int:
    """Archive each distinct publication, including alternate model outputs.

    The scheduler controls issue frequency. A delayed gauge can make two
    nominal origins look closer together than the interval between runs.
    Keep the transaction, retry history and same-issue protections of record.
    """
    if not (kind == "live" or kind.startswith("live:")):
        raise ValueError("Expected a live forecast")
    return record(db, region_dir, cdir, index, store, every_s=0, kind=kind, only=only)


def run(region_dir: Path, cdir: Path, index: dict, store: Store, ledger_path: Path, now: int) -> dict:
    """Keep this issued cycle and score the ledger: the cycle's skill.json."""
    db = connect(ledger_path)
    try:
        kept = record_issued(db, region_dir, cdir, index, store)
        out = score(db, store, now)
        out["kept_this_cycle"] = kept
        return out
    finally:
        db.close()
