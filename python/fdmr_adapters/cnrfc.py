"""California Nevada River Forecast Center: hourly deterministic river forecasts
(specification section 6). A regional adapter.

CNRFC publishes, per forecast group, a zipped CSV issued several times a day:
hourly flows from about five days back to about ten days ahead, one column per
forecast point, in thousands of cubic feet per second. Columns typed QINE are
flow at the point, matching the USGS gauges there; others (local inflows, SQIN)
are not used. Values are stored in m3/s, each tagged with the issue it came
from, so a later issue replaces an earlier one hour by hour.

The CSV's times carry no zone and are taken as UTC: checked against the
USGS gauge at Bend Bridge, whose reading at 18:00 UTC on 24 Nov 2026
matches the forecast's 18:00 row (tests/test_cnrfc.py).

References: ref:cnrfc (references.toml).
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import re
import time
import zipfile
from calendar import timegm
from collections.abc import Iterable
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import strptime

from fdmr_store import Store, Value

from . import http
from .units import KCFS, iso_utc

BASE = "https://www.cnrfc.noaa.gov"
INDEX = f"{BASE}/deterministicHourlyProductCSV.php"
SOURCE = "cnrfc"
MAX_GAP_S = 3600  # hourly product, never interpolate across a missing forecast hour


def _get(url: str) -> bytes:
    return http.request(url, timeout=60)


def issue_time(issue: str) -> int:
    """An issue stamp such as "2026112418" as seconds since 1970 (UTC)."""
    return timegm(strptime(issue, "%Y%m%d%H"))


def latest_file(group: str, index_html: str) -> str | None:
    """The newest file name for a forecast group, from the index page."""
    names = sorted(set(re.findall(rf"(\d{{10}})_{re.escape(group)}_csv_export\.zip", index_html)))
    return f"{names[-1]}_{group}_csv_export.zip" if names else None


def parse(zip_bytes: bytes, points: Iterable[str]) -> tuple[str, dict[str, list[Value]]]:
    """Flows for the wanted forecast points, from one zipped CSV.
    Returns (issue, {point: values in m3/s})."""
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        name = z.namelist()[0]
        issue = name.split("_", 1)[0]
        rows = list(csv.reader(io.StringIO(z.read(name).decode("utf-8", "replace"))))
    head, kind = rows[0], rows[1]
    want = set(points)
    cols = {h: i for i, (h, k) in enumerate(zip(head, kind)) if h in want and k == "QINE"}
    out: dict[str, list[Value]] = {p: [] for p in cols}
    for r in rows[2:]:
        if not r or not r[0].strip():
            continue
        t = iso_utc(r[0])
        for p, i in cols.items():
            if i < len(r) and r[i].strip():
                out[p].append(Value(t, float(r[i]) * KCFS, issue))
    return issue, out


def _issued(stamp: str) -> int | None:
    if not re.fullmatch("[0-9]{10}", stamp):
        return None
    try:
        return issue_time(stamp)
    except ValueError:
        return None


def _replace(path: Path, content: bytes) -> None:
    pending = None
    try:
        with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            pending = Path(tmp.name)
            tmp.write(content)
            tmp.flush()
            os.fsync(tmp.fileno())
        pending.replace(path)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)


def _receipt(path: Path, data: bytes) -> int | None:
    """Return the receipt for these exact bytes. A broken receipt is never legacy."""
    try:
        raw = json.loads(path.with_suffix(".receipt.json").read_bytes())
    except FileNotFoundError:
        return None
    if (not isinstance(raw, dict) or raw.get("group") != path.parent.name
            or raw.get("issue") != path.stem or raw.get("sha256") != hashlib.sha256(data).hexdigest()
            or type(raw.get("received")) is not int or raw["received"] <= 0):
        raise ValueError("CNRFC archive receipt mismatch")
    return raw["received"]


def _preserve(path: Path, data: bytes, received: int) -> None:
    """Write the receipt first. A partial update cannot certify stale bytes."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_bytes() == data:
        try:
            earlier = _receipt(path, data)
        except ValueError:
            earlier = None
        if earlier is not None and earlier <= received:
            return
    receipt = {"issue": path.stem, "group": path.parent.name, "received": received,
               "sha256": hashlib.sha256(data).hexdigest()}
    _replace(path.with_suffix(".receipt.json"), (json.dumps(receipt, sort_keys=True) + "\n").encode())
    _replace(path, data)


def _archives(archive: Path, group: str, at: int, require_receipt: bool):
    for path in sorted((Path(archive) / group).glob("*.zip"), reverse=True):
        stamp = _issued(path.stem)
        if stamp is None or stamp > at:
            continue
        try:
            data = path.read_bytes()
            received = _receipt(path, data)
        except (FileNotFoundError, ValueError):
            continue
        if received is None:
            if require_receipt:
                continue
        elif received > at:
            continue
        yield path.stem, data


def archived_issue(archive: Path, group: str, at: int, *, require_receipt: bool = False) -> bytes | None:
    """Read the newest eligible raw archive. Use river_forecast to validate its CSV.

    Older archives prove only their issue label. Set require_receipt to exclude
    them when testing what had actually been received at the requested time.
    """
    return next((data for _, data in _archives(archive, group, at, require_receipt)), None)


class CnrfcAdapter:
    def __init__(self, store: Store, get=_get, archive: Path | None = None, keep_days: int = 60) -> None:
        """With `archive`, every issue fetched is kept there as it came
        (`<group>/<issue>.zip`, `keep_days` days), so a hindcast can use the
        forecast that was in force at its time."""
        self.store, self.get = store, get
        self.archive, self.keep_days = archive, keep_days

    def held(self, issue: str, points: Iterable[str]) -> bool:
        """Whether every point already holds this issue (checked at its issue hour)."""
        t = issue_time(issue)
        for p in points:
            v = self.store.values(SOURCE, p, "discharge", t, t + 1)
            if not v or v[0].qualifier != issue:
                return False
        return True

    def fetch(self, group: str, points: Iterable[str]) -> tuple[str, int]:
        """Fetch the latest issue for a group and store its flows for `points`.
        Returns (issue, number of values stored); 0 if that issue is already held."""
        points = list(points)
        html = self.get(INDEX).decode("utf-8", "replace")
        name = latest_file(group, html)
        if not name:
            raise ValueError(f"no CNRFC file listed for group {group}")
        if self.held(name.split("_", 1)[0], points):
            return name.split("_", 1)[0], 0
        data = self.get(f"{BASE}/csv/{name}")
        received = int(time.time())
        issue, flows = parse(data, points)
        if issue != name.split("_", 1)[0] or _issued(issue) is None:
            raise ValueError("CNRFC advertised issue differs from CSV")
        if self.archive is not None:
            d = Path(self.archive) / group
            _preserve(d / f"{issue}.zip", data, received)
            for old in d.glob("*.zip"):
                stamp = _issued(old.stem)
                if stamp is not None and stamp < received - self.keep_days * 86_400:
                    old.unlink()
                    old.with_suffix(".receipt.json").unlink(missing_ok=True)
        n = sum(self.store.put_values(SOURCE, p, "discharge", "m3/s", vs) for p, vs in flows.items())
        return issue, n


# What the runner reads of this source by name (fdmr_runner.forecast.river_forecast,
# fdmr_runner.publish; #180).
FORECAST_WHO = "River Forecast Center {point}"


def live_series(store: Store, point: str, now: int, end: int, *, available_by: int | None = None) -> list[Value]:
    """Use one issue throughout. Pointwise upserts can leave older hours in gaps.

    Each native file labels its samples with the issue in sortable UTC order.
    Untagged stores remain readable only without an explicit receipt deadline
    and when no issued values are present. A receipt check can withhold a
    revised reading, but cannot recover older bytes overwritten by the store.
    """
    if available_by is None:
        rows = store.values(SOURCE, point, "discharge", now - 86_400, end)
    else:
        # Explicit receipt deadline for evidence checks. The live run normally
        # fetches after the nominal origin and publishes after collection.
        rows = [Value(t, value, tag) for t, value, tag, _ in
                store.snapshot_values(SOURCE, point, "discharge", now - 86_400, end, available_by)]
    tags = {v.qualifier for v in rows if v.qualifier}
    if not tags:
        return rows if available_by is None else []
    for tag in sorted(tags, reverse=True):
        issued = _issued(tag)
        if issued is not None and issued <= now and (available_by is None or issued <= available_by):
            return [v for v in rows if v.qualifier == tag]
    return []


def river_forecast(store, spec: dict, site: str, now: int, end: int, hindcast: bool,
                   *, require_receipt: bool = False) -> list[tuple[int, float]] | None:
    """A River Forecast Center forecast at `spec["point"]`: live, the latest
    fetched, from a day before `now` to a day past `end`; in a hindcast, the
    issue that was in force at `now`, if it was archived beside the store
    (`spec["group"]`, archived_issue). Set require_receipt when reconstructing
    only what had arrived by the model origin. One rule for every reach (#74)."""
    if not hindcast:
        fv = live_series(store, spec["point"], now, end + 86_400, available_by=now if require_receipt else None)
        return [(v.t, v.value) for v in fv] or None
    if store.folder is None or not spec.get("group"):
        return None
    archive = store.folder / "cnrfc-issues"
    for stamp, data in _archives(archive, spec["group"], now, require_receipt):
        try:
            issue, got = parse(data, [spec["point"]])
        except (ValueError, IndexError, zipfile.BadZipFile, csv.Error, EOFError):
            continue
        if issue == stamp:
            return [(v.t, v.value) for v in got.get(spec["point"], [])] or None
    return None


def forecast_issued(store, spec: dict, site: str, parameter: str, *, now: int | None = None) -> tuple[int, int] | None:
    """The forecast in use's newest value and when it was fetched (Store.latest), at its point."""
    if now is None:
        return store.latest(SOURCE, spec["point"], "discharge")
    rows = live_series(store, spec["point"], now, now + 16 * 86_400)
    if not rows:
        return None
    return store.latest(SOURCE, spec["point"], "discharge", qualifier=rows[-1].qualifier)
