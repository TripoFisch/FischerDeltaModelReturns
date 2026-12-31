"""Independent synthetic tests of clock fences, missingness and tie handling."""
import hashlib
import json
import zlib

import numpy as np

from prior import DAY, before, check, encode, fit, merge, recent, state
from reality import match


def reject(call):
    try:
        call()
    except ValueError:
        return
    raise AssertionError("corrupt or temporally impossible input was accepted")


def test_publication_clocks():
    clean = [(4500, 7., 4700)]
    check(recent([(5500, clean), (6000, [(4500, 71., 5900)])], 6000) == (clean, 5500),
          "publication at issue leaked")
    dirty = clean+[(4501, 9., 4000), (5400, 900., 6000), (6000, 700., 6000)]
    check(before(dirty, 6000, 5999) == clean, "receipt guard failed")
    check(merge(clean, [(4500, 8., 4700)]) == [], "same receipt conflict survived")
    check(merge(clean, [(4500, 8., 4700)], [(4500, 9., 4900)]) == [(4500, 9., 4900)],
          "latest valid update lost")
    raw = encode(dict(unit="uS/cm", rows=[[4500, 7., None, 4700], [5400, 27., None, 5300]]))
    obj = dict(origin=5400, captured_at=5800, schema=1, unit="uS/cm", relation=None,
               history_sha256=hashlib.sha256(raw).hexdigest(), history_count=2,
               history_zlib_hex=zlib.compress(raw).hex())
    check(state(json.dumps(obj), 5500, 5800, 6100)[1] == clean, "bad acquisition retained")
    for edit in (dict(captured_at=6200), dict(history_sha256="0"*64),
                 dict(history_count=1), dict(unit="mS/cm")):
        reject(lambda:state(json.dumps({**obj, **edit}), 5500, 5800, 6100))
    reject(lambda:state(json.dumps(obj), 5500, 5800, 5700))


def test_sensor_support():
    start = 9*DAY+900
    axis = np.array([start+3600*j for j in range(1, 10)])
    rows = [(start+3600*i-900, 50+i%13, start+3600*i-850) for i in range(-167, 1)]
    good, status = fit(rows, start, axis)
    check(status == "ok" and good["cadence"] == 3600 and not good["fallback"], "hourly fit")
    check(fit(rows[:-7], start, axis)[1] == "stale", "stale fit")
    check(fit(rows[-60:], start, axis)[1] == "coverage", "sparse fit")
    check(fit(rows[:-25]+rows[-4:], start, axis)[0]["fallback"], "last-day fallback")
    spiked = rows+[(start, 1.e9, start), (start+900, 1.e9, start+900)]
    prior = before(spiked, start, start-1)
    check(fit(prior, start, axis)[0] == good, "future observation altered forecast")


def test_targets():
    times = np.arange(1, 15)*DAY
    record = dict(pub=0, targets=times.tolist())
    truth = {t:1. for t in times}
    truth[0] = 1.e9
    truth[DAY-900], truth[DAY+900] = 4., 500.
    del truth[DAY]
    mt = np.array(sorted(truth))
    check(match(record, truth, mt, False)[0]["values"][0] == 4., "tie")
    check(match(record, truth, mt, True)[1] == "daily", "one missing day")
    duplicate = dict(pub=0, targets=[DAY-1800]+times.tolist())
    check(len(match(duplicate, truth, mt, False)[0]["indices"]) == 14, "reading reused")
    extra = dict(pub=0, targets=[900]+times.tolist())
    check(0 not in match(extra, truth, mt, False)[0]["times"], "issuance used as outcome")


if __name__ == "__main__":
    test_publication_clocks()
    test_sensor_support()
    test_targets()
    print("History, clocks, support, future sentinels and verification ties passed.")
