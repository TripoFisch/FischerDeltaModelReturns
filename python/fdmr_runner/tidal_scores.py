"""Prospective checks of the *published* tidal fields.

Run after the public link switches, under the region's cycle lock. Preserve
the values before the field files rotate. Keep these checks separate from
the nightly river ledger, its hindcasts and its operational baselines.
"""

from __future__ import annotations

import json
import math
import sqlite3
import sys
import time
import tomllib
from contextlib import closing
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from . import ledger

HOUR = 3600
DAY = 24 * HOUR
WINDOW = 30 * DAY


@dataclass(frozen=True)
class Gauge:
    site: str
    name: str
    channel: str
    source: str
    role: str
    measure: str = "level"
    qualifier: str | None = None
    section: int | None = None
    datum: str | None = None

    @property
    def field(self):
        return "flow_down" if self.measure == "flow" else "level"


def gauges_for(region_dir: Path):
    """Read the fixed station-to-field mappings beside the region's network."""
    cfg = tomllib.loads((region_dir / "tidal_scores.toml").read_text(encoding="utf8"))
    gauges = [Gauge(**g) for g in cfg["gauges"]]
    if not gauges or len({g.site for g in gauges}) != len(gauges):
        raise ValueError("empty or duplicate gauge configuration")
    for g in gauges:
        if g.section is not None:
            if type(g.section) is not int or g.section < 0 or g.measure != "level" or not g.datum:
                raise ValueError(f"invalid station section {g.site}")
        if g.measure not in {"flow", "level", "change"} or g.role not in {
            "independent",
            "regional",
            "boundary",
        }:
            raise ValueError(f"invalid gauge {g.site}")
    return gauges


def archive(data: Path, region: str):
    db = sqlite3.connect(data / "store" / f"tidal-scores-{region}.sqlite")
    db.executescript("""
    CREATE TABLE IF NOT EXISTS issues(
        token TEXT PRIMARY KEY, cycle TEXT, published INTEGER, clock INTEGER,
        proof TEXT, version TEXT, predictions TEXT);
    CREATE TABLE IF NOT EXISTS radar(
        site TEXT, t INTEGER, value REAL, PRIMARY KEY(site,t)) WITHOUT ROWID;
    CREATE TABLE IF NOT EXISTS radar_review(
        id INTEGER PRIMARY KEY, checked INTEGER, day INTEGER);
    INSERT OR IGNORE INTO radar_review VALUES (1,0,-1);
    CREATE TABLE IF NOT EXISTS radar_latest(
        site TEXT PRIMARY KEY, checked INTEGER, t INTEGER) WITHOUT ROWID;
    """)
    return db


def receipt(path: Path, index: dict) -> int | None:
    """A later retry at the same nominal hour cannot certify an older build."""
    if not path.is_file() or not index.get("publication_token"):
        return None
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        row = db.execute(
            """SELECT published,made FROM publication_receipts
            JOIN cycles USING(cycle,kind) WHERE kind='live' AND cycle=?""",
            (ledger.stamp(index["now"]),),
        ).fetchone()
    if (
        row
        and (ledger._made(row[1]) or {}).get("publication_token")
        == index["publication_token"]
    ):
        return row[0]
    return None


def predictions(cdir: Path, entry: dict, gauges, cutoff: int) -> dict:
    sections = [g for g in gauges if getattr(g, "section", None) is not None]
    gauges = [g for g in gauges if getattr(g, "section", None) is None]
    out = {}
    if sections:
        from . import tidal_stations

        out.update(tidal_stations.read(cdir, entry, sections, cutoff, ledger.stamp(entry["now"])))
    if not gauges:
        return out
    geometry = json.loads((cdir / "geometry/tidal.json").read_bytes())["elements"]
    names = [el["name"] for el in geometry]
    for field in sorted({g.field for g in gauges}):
        points = [g for g in gauges if g.field == field]
        if any(names.count(g.channel) != 1 for g in points):
            raise ValueError("missing or ambiguous tidal gauge channel")
        cols = [names.index(g.channel) for g in points]
        block = ledger.series(cdir, entry, entry["time"], field, cols, cutoff)
        if block is None:
            continue
        t0, step, matrix = block
        if step != 900 or t0 % step:
            raise ValueError("unaligned tidal timestamps")
        for g, column in zip(points, matrix.T):
            # Exact sample times only. Keep gaps as gaps, including missing days.
            out[g.site] = [
                [t0 + i * step, float(v)]
                for i, v in enumerate(column)
                if cutoff < t0 + i * step <= cutoff + 14 * DAY and math.isfinite(v)
            ]
    return out


def capture(db, data: Path, region: str, gauges, cdir: Path | None = None):
    """Only an exact receipt permits recovery from a rotated snapshot.
    When watching current directly, the sighting is a conservative upper
    bound on release time for cycles between ledger receipts.
    """
    live = cdir is None
    if live:
        cdir = (data / "publish" / region / "current").resolve(strict=True)
    index = json.loads((cdir / "index.json").read_bytes())
    token = index.get("publication_token")
    if (
        not token
        or index["region"] != region
        or index["cycle"] != cdir.name
        or any(k in index for k in ("trial", "whatif", "hindcast"))
    ):
        return False
    if db.execute("SELECT 1 FROM issues WHERE token=?", (token,)).fetchone():
        return False
    entry = next((r for r in index["reaches"] if r["id"] == "tidal"), None)
    if not entry:
        return False
    published = receipt(data / "store/ledger" / (region + ".sqlite"), index)
    proof = "receipt"
    if published is None:
        # New station forecasts must carry their original release receipt.
        # Preserve conservative current-link timing for older reach records.
        if not live or any(g.section is not None for g in gauges):
            return False
        published, proof = math.ceil(time.time()), "current"
    clock = max(ledger.stamp(entry["now"]), ledger.stamp(index["now"]), published)
    if clock > math.ceil(time.time()):
        return False
    try:
        fields = predictions(cdir, entry, gauges, clock)
    except ValueError as err:
        # A previously linked field can still use the broken 14-minute clock.
        print(f"{region}: skipping invalid tidal archive: {err}", file=sys.stderr)
        return False
    if not any(fields.values()):
        return False
    version = {"release": index.get("release"), **index.get("model_version", {})}
    with db:
        db.execute(
            "INSERT OR IGNORE INTO issues VALUES (?,?,?,?,?,?,?)",
            (
                token,
                cdir.name,
                published,
                clock,
                proof,
                json.dumps(version),
                json.dumps(fields, allow_nan=False),
            ),
        )
    return True


def backfill(db, data: Path, region: str, gauges, now: int) -> int:
    """Recover skipped cycles only while both their fields and live receipt exist.

    Capture current first. Never treat the discovery time of an old folder as
    an issue time. A bad or rotating folder must not block the new score.
    """
    from .publish import CYCLE

    recovered = 0
    for folder in (data / "publish" / region).iterdir():
        if not CYCLE.fullmatch(folder.name) or folder.is_symlink() or not folder.is_dir():
            continue
        try:
            index = json.loads((folder / "index.json").read_bytes())
            if ledger.stamp(index["now"]) < now - WINDOW - 2 * DAY:
                continue
            recovered += int(capture(db, data, region, gauges, folder))
        except (OSError, KeyError, ValueError, TypeError, sqlite3.Error) as err:
            print(f"{region}: skipping incomplete tidal cycle {folder.name}: {err}", file=sys.stderr)
    return recovered


def refresh_radar(db, gauges, now, get=None):
    from fdmr_adapters.ispra import quarter_hour_radar

    # A rolling overlap permits delayed observations and short outages.
    for g in gauges:
        if g.source != "ioc":
            continue
        try:
            rows = quarter_hour_radar(g.site, now - 2 * DAY, now, get)
        except (OSError, TypeError, ValueError) as err:
            print(f"IOC {g.site}: {err}", file=sys.stderr)
            continue
        with db:
            db.executemany(
                "INSERT OR REPLACE INTO radar VALUES (?,?,?)",
                [(g.site, t, v) for t, v in rows],
            )


def radar_updates(db, sites, now, get=None):
    """Explain stopped IOC reports and retry one delayed day per station.

    A station catalogue timestamp is diagnostic only. Even a long outage
    cannot create a score without an actual quarter-hour radar reading.
    """
    from fdmr_adapters import http
    from fdmr_adapters.ispra import IOC_BASE, quarter_hour_radar

    pending = [g.site for g in sites if g.source == "ioc"]
    if not pending:
        return
    latest = {}
    for site in pending:
        t, = db.execute("SELECT MAX(t) FROM radar WHERE site=? AND t<=?", (site, now)).fetchone()
        if t is None or t < now - 2 * DAY:
            latest[site] = None
    # A six-hour budget per region bounds the extra cost of missing data.
    last, cursor = db.execute("SELECT checked,day FROM radar_review WHERE id=1").fetchone()
    if last and now - last < 6 * HOUR:
        return
    if latest:
        try:
            catalogue = (get or http.get_json)(
                IOC_BASE + "?query=stationlist&format=json", timeout=7, retries=0, max_bytes=5_000_000
            )
            if not isinstance(catalogue, list):
                raise TypeError("unexpected IOC station list")
            for item in catalogue:
                if not isinstance(item, dict):
                    continue
                key = item.get("Code")
                if (key not in latest or item.get("sensor") != "rad"
                        or item.get("units") != "M" or item.get("UTCOffset") != 0):
                    continue
                try:
                    stamp = datetime.fromisoformat(item["lasttime"])
                    if stamp.tzinfo is not None and stamp.tzinfo != UTC:
                        continue
                    t = int(stamp.replace(tzinfo=UTC).timestamp())
                except (ValueError, KeyError, TypeError, OverflowError):
                    continue
                if 0 < t <= now:
                    latest[key] = t
        except (OSError, ValueError, TypeError) as err:
            print(f"IOC station catalogue: {err}", file=sys.stderr)
    with db:
        db.executemany(
            "INSERT OR REPLACE INTO radar_latest VALUES (?,?,?)",
            [(site, now, t) for site, t in latest.items() if t is not None],
        )

    # Check only dates with actual public issue tokens. Rotate through
    # missing older UTC dates instead of repeatedly hitting a single gap.
    dates = {site: set() for site in pending}
    first = now - WINDOW
    for (raw,) in db.execute(
        "SELECT predictions FROM issues WHERE proof IN ('current','receipt') AND clock BETWEEN ? AND ?",
        (first - 2 * DAY, now - 2 * DAY),
    ):
        fields = json.loads(raw)
        for site in pending:
            dates[site].update(t for t, _ in fields.get(site, []) if first < t < now - 2 * DAY)
    missing = {}
    for site, targets in dates.items():
        values = db.execute("SELECT t FROM radar WHERE site=? AND t>=?", (site, first))
        targets.difference_update(t for t, in values)
        for t in targets:
            if t <= (latest.get(site) or now):
                missing.setdefault(t // DAY, set()).add(site)
    day = min((day for day in missing if day > cursor), default=min(missing, default=-1))
    with db:
        db.execute("UPDATE radar_review SET checked=?,day=? WHERE id=1", (now, day))
    for site in sorted(missing.get(day, set())):
        try:
            rows = quarter_hour_radar(site, day * DAY, min((day + 1) * DAY - 1, now), get)
        except (OSError, TypeError, ValueError) as err:
            print(f"IOC delayed {site}: {err}", file=sys.stderr)
            continue
        with db:
            # Fill holes only. Never replace an already archived instrument reading.
            db.executemany(
                "INSERT OR IGNORE INTO radar VALUES (?,?,?)",
                [(site, t, v) for t, v in rows if t in dates[site]],
            )


def observations(db, store, g, start, now):
    if g.source == "ioc":
        query = db.execute(
            "SELECT t,value FROM radar WHERE site=? AND t BETWEEN ? AND ?",
            (g.site, start, now),
        )
    else:
        parameter, unit = (
            ("discharge", "m3/s") if g.measure == "flow" else ("water_level", "m")
        )
        query = store.execute(
            """SELECT t,value FROM obs JOIN series ON series.id=obs.series_id
            WHERE source=? AND site=? AND parameter=? AND unit=? AND t BETWEEN ? AND ?
            AND value IS NOT NULL AND (? IS NULL OR qualifier=?)""",
            (g.source, g.site, parameter, unit, start, now, g.qualifier, g.qualifier),
        )
    return {t: v for t, v in query if math.isfinite(v)}


def pairs(g, values, obs, clock, start, now):
    scale = 1 if g.measure == "flow" else 100
    for t, p in values.items():
        if not (max(start, clock) < t <= now and t in obs):
            continue
        v = obs[t]
        if g.measure == "change":
            # Both ends must be genuine future targets of this very forecast.
            a = t - HOUR
            if a <= clock or a not in obs or a not in values:
                continue
            p -= values[a]
            v -= obs[a]
        yield t, scale * p, scale * v


def daily(rows, now):
    """Summarize the same deduplicated pairs by UTC target day, newest first."""
    by_day = {}
    for t, (forecast, observed, issue) in rows.items():
        day = t // DAY * DAY
        by_day.setdefault(day, []).append((issue["published"], t, forecast - observed))
    result = []
    for day, pairs_on_day in sorted(by_day.items(), reverse=True):
        issued, targets, errors = zip(*pairs_on_day, strict=True)
        n = len(errors)
        result.append({
            "day": day,
            "partial": day < now - WINDOW or day + DAY > now,
            "first_issue": min(issued),
            "last_issue": max(issued),
            "first_target": min(targets),
            "last_target": max(targets),
            "n": n,
            "bias": round(math.fsum(errors) / n, 3),
            "rmse": round(math.sqrt(math.fsum(e * e for e in errors) / n), 3),
        })
    return result


def summarize(rows, now=None):
    if not rows:
        return None
    # Split the same pairs by the issuing version. Different windows
    # cannot establish an improvement, even when the newer error is lower.
    groups = {}
    for t, (p, v, issue) in sorted(rows.items()):
        version = issue["version"]
        key = tuple(
            version.get(k) for k in ("release", "code", "region", "calibration")
        )
        group = groups.setdefault(
            key, {"version": version, "first": t, "n": 0, "square": 0.0}
        )
        group["n"] += 1
        group["last"] = t
        group["square"] += (p - v) ** 2
    square = sum(group["square"] for group in groups.values())
    for group in groups.values():
        group["rmse"] = round(math.sqrt(group.pop("square") / group["n"]), 3)
    t = max(rows)
    p, v, issue = rows[t]
    return {
        "n": len(rows),
        **({"daily": daily(rows, now)} if now is not None else {}),
        "versions": list(groups.values()),
        "days": len({t // DAY for t in rows}),
        "rmse": round(math.sqrt(square / len(rows)), 3),
        "latest": {
            "target": t,
            "forecast": round(p, 3),
            "reading": round(v, 3),
            **issue,
        },
    }


def score(db, store, region, now, sites):
    start = now - WINDOW
    latest = dict(db.execute(
        "SELECT site,t FROM radar_latest WHERE checked BETWEEN ? AND ? AND t<=?",
        (now - DAY, now, now),
    ))
    obs = {g.site: observations(db, store, g, start - HOUR, now) for g in sites}
    bands = {
        g.site: {
            key: {} for key in ("short", "medium", "long", "next_day", "recovered")
        }
        for g in sites
    }
    # Keep the latest eligible publication on each UTC issue day per target.
    # Raw lead bands can overlap and cannot safely populate a forecast matrix.
    calendars = {g.site: {} for g in sites}
    issues = db.execute(
        """SELECT cycle,published,clock,proof,version,predictions FROM issues
        WHERE clock>=? AND clock<? ORDER BY published DESC, rowid DESC""",
        (start - 2 * DAY, now),
    )
    for cycle, published, clock, proof, version, raw in issues:
        if proof not in {"current", "receipt", "recovered"} or published >= now:
            continue
        clock = max(published, clock)
        issue = {
            "cycle": cycle,
            "published": published,
            "proof": proof,
            "version": json.loads(version),
        }
        fields = json.loads(raw)
        for g in sites:
            # A station section only has evidence from its original issue.
            # Current-link sightings and recovered reach products are legacy.
            if g.section is not None and proof != "receipt":
                continue
            readings = obs[g.site]
            bucket = bands[g.site]
            for t, p, v in pairs(
                g, dict(fields.get(g.site, [])), readings, clock, start, now
            ):
                lead = t - published
                if lead > 2 * DAY:
                    continue
                if proof == "recovered":
                    if lead < 6 * HOUR:
                        bucket["recovered"].setdefault(t, (p, v, issue))
                    continue
                day = published // DAY
                calendars[g.site].setdefault(day, {}).setdefault(t, (p, v, issue))
                # Count a target once per lead band. Next day is a separate
                # view of the same pairs and excludes today's incomplete day.
                key = "short" if lead < 6 * HOUR else "medium" if lead < DAY else "long"
                bucket[key].setdefault(t, (p, v, issue))
                if published // DAY + 1 == t // DAY < now // DAY:
                    bucket["next_day"].setdefault(t, (p, v, issue))
    return {
        "schema": 1,
        "region": region,
        "generated": now,
        "window_days": WINDOW // DAY,
        "stations": [
            {
                **vars(g),
                "last_reading": max(obs[g.site], default=None),
                "provider_last": latest.get(g.site) if g.source == "ioc" else None,
                "issued_days": [
                    cell for rows in calendars[g.site].values() for cell in daily(rows, now)
                ],
                "scores": {k: summarize(v, None if k == "recovered" else now) for k, v in bands[g.site].items()},
            }
            for g in sites
        ],
    }


def update(data, region_dir):
    region = region_dir.name
    gauges = gauges_for(region_dir)
    with closing(archive(data, region)) as db:
        capture(db, data, region, gauges)
        now = int(time.time())
        backfill(db, data, region, gauges, now)
        with db:
            db.execute("DELETE FROM issues WHERE clock<?", (now - WINDOW - 14 * DAY,))
            db.execute("DELETE FROM radar WHERE t<?", (now - WINDOW - HOUR,))
        refresh_radar(db, gauges, now)
        radar_updates(db, gauges, now)
        path = (data / "store/fdmr.sqlite").resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(path, uri=True)) as store:
            result = score(db, store, region, now, gauges)
        target = data / "publish" / region / "validation/tidal-forecasts.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        temp = target.with_suffix(".tmp")
        temp.write_text(
            json.dumps(result, allow_nan=False, separators=(",", ":")), encoding="utf8"
        )
        temp.replace(target)
        return result


if __name__ == "__main__":
    update(Path(sys.argv[1]), Path(sys.argv[2]))
