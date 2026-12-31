"""Screen real earlier publication receipts under controlled incoming feed delays."""
from contextlib import closing
import gzip
import json
from pathlib import Path
import sys
import time

import numpy as np

from coupled import DELTA, Joined, propose, unpack
from fdmr_plugins.salinity import from_conductance
from forecast import DAY, HOUR, METHODS, LEADS, STARTS, Marine, eligibility, histories, pressure
from grid import check, cycle, db, digest, iso, save
from network import harmonics, tide
from origins import record
from review import readback


CLOCKS = ("strict", "older", "recenter", "intercept")
DELAYS = (0, 3, 6, 9)


def supports(ledger, site, start, wait):
    default = (None,)*len(CLOCKS)
    if not site["connected"]:
        return default, {"status":"isolated"}
    cutoff = start-wait*HOUR
    row = ledger.execute(
        "SELECT b.state,r.published,c.recorded,p.element,b.cycle "+DELTA+
        " AND p.site=? ORDER BY r.published DESC,c.cycle DESC,p.id DESC LIMIT 1",
        (cutoff, site["site"])).fetchone()
    if row is None or row[3] != site["element"]:
        return default, {"status":"no assignment"}
    state, published, capture, _, issued = row
    state = json.loads(state)
    check(state["captured_at"] == capture and state["origin"] == issued
          and issued <= capture <= published < cutoff <= start, "delayed release")
    t, vals = unpack(state, published, start, "uS/cm")
    check(np.all((start-14*DAY <= t) & (t <= issued)), "archive clock")
    exact = t % HOUR == 0
    samples = np.full(14*24, np.nan)
    if exact.any():
        samples[(t[exact]-start)//HOUR+14*24] = vals[exact]
    salt = from_conductance(samples)
    flag, slow = tide(salt, background=True)
    info = dict(status=flag, issued=issued, captured=capture, released=published,
                last=int(t[exact][-1]) if exact.any() else None)
    if flag == "ok":
        return (slow,)*len(CLOCKS), info
    ok = np.isfinite(salt)
    relative = np.arange(-14*DAY, 0, HOUR)[ok]
    if flag == "coverage" or relative[-1] < -12*HOUR:
        return default, info
    recent = relative >= relative[-1]-24*HOUR
    if recent.sum() < 12 or np.ptp(relative[recent]) < 16*HOUR:
        return (None, slow, None, None), info
    fit = harmonics(relative)
    beta = np.linalg.lstsq(fit, salt[ok], rcond=None)[0]
    shift = (salt[ok]-fit@beta)[recent].mean()
    rest = (np.zeros(4, complex), salt[ok].min(), salt[ok].max())
    return (None, slow, (beta[0]+shift, *rest), (beta[0], *rest)), info


def delayed(base, dest, report):
    receipt, _, reference, _ = readback(dest)
    report.update(fixed=receipt["digest"], methods=CLOCKS, delays=DELAYS, starts={}, checks=0)
    reach, meta, _ = cycle(base)
    nodes, specs = np.array(receipt["nodes"]), receipt["stations"]
    graph = Marine(reach, nodes)
    count = len(set(s["index"] for s in specs))
    with closing(db(base/"mesh-history/store/fdmr.sqlite")) as conn, closing(
            db(base.parent/"scoring219/ledger/sf-bay-delta.sqlite")) as ledger:
        joined = Joined(base/"native-cycle/versions/ours", reach, nodes, meta,
                        eligibility(ledger, specs), .5)
        check(joined.entry == receipt["join"]["stations"], "network assignments")
        for start in STARTS:
            event = report["starts"][iso(start)] = {}
            level = pressure(base, reach, nodes, start)
            replay = dict(bay={}, restored={}, delta={})
            bay, _, _ = histories(start, conn, ledger, specs, len(nodes), joined, replay)
            check(replay["bay"] == receipt["starts"][iso(start)]["bay"] and
                  replay["restored"] == receipt["starts"][iso(start)]["restored"], "marine input")
            for wait in DELAYS:
                cases = [supports(ledger, entry, start, wait) for entry in joined.entry]
                groups = list(zip(*(r[0] for r in cases)))
                event[str(wait)] = dict(
                    counts=[sum(f is not None for f in group) for group in groups],
                    receipts={s["site"]:r[1] for s, r in zip(joined.entry, cases, strict=True)})
                for i in range(count):
                    def run(values):
                        rows = [propose(joined, graph, i, values+list(v), level, LEADS) for v in groups]
                        return np.stack([np.array(r["pred"])[:, 2] for r in rows], axis=1)
                    forecast = run(bay)
                    changed = bay.copy()
                    changed[i] = (1.e7, np.array([1.e8j]*4), -1.e6, 1.e7)
                    check(np.array_equal(run(changed), forecast), "self effect")
                    changed[i] = None
                    check(np.array_equal(run(changed), forecast), "missing self")
                    report["checks"] += 1
                    if not wait:
                        current = np.array(reference[i, start]["pred"])
                        check(np.array_equal(forecast[:, :2],
                                             current[:, [METHODS.index("joined"), METHODS.index("slow")]]),
                              "undelayed predictions changed")
                    yield dict(site=i, start=start, wait=wait, pred=forecast.tolist())


def seal(base, dest):
    out = dest/"synthetic.jsonl.gz"
    receipt = {}
    with out.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as f:
        for row in delayed(base, dest, receipt):
            record(f, row)
    receipt.update(sealed=iso(time.time()), digest=digest(out))
    save(dest/"delay.json", receipt)
    print(receipt["digest"], receipt["checks"])


if __name__ == "__main__":
    seal(*map(Path, sys.argv[1:3]))
