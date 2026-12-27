"""Preserve one forecast before its targets. Later invocations only check it offline."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from math import exp, isfinite
from statistics import fmean

from early_water import CYCLE, INPUT, LAST, START, check_hours
from morgan_exchange import CAPACITY, EXCHANGE, channel, departure, relax
from morgan_memory import day_key, history, LEADS, quarter, rounded
from morgan_start import prediction
from morgan_water import DAY, DELAYS, H, HERE, SITE, read

OUTLOOK = HERE / "outlook.json"
SEAL = HERE / "sealed.json"
FILES = ("forward.md", "early_water.py", "early_weather.py", "prior.json", "prior_air.json",
         "memory.json", "initial.json", "air.json", "exchange.json", "preserve.py",
         "morgan_water.py", "morgan_memory.py", "morgan_air.py", "morgan_exchange.py", "morgan_start.py")


def digest(path):
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def forecast(prepared):
    assert INPUT <= prepared < START and quarter(INPUT) == 4 and START-INPUT == 12*H
    water = read(HERE / "prior.json")
    assert (water["input"], water["first"], water["end_exclusive"]) == (INPUT, START, LAST)
    values = {t: (v, m) for t, v, m in water["readings"]}
    assert len(values) == len(water["readings"])
    assert all(t % H == 0 and t <= INPUT and m <= INPUT for t, (v, m) in values.items())
    acquired = water["receipt"]["retrieved"]
    assert acquired <= prepared and water["qualified"] and check_hours(values, acquired)["qualified"]
    sky = read(HERE / "prior_air.json")
    assert sky["complete"] and sky["issue"] == CYCLE and sky["start"] == INPUT
    assert [r["lead"] for r in sky["receipts"]] == list(range(6, 361, 6))
    refs = [r[k] for r in sky["receipts"] for k in ("index", "field")]
    assert max(r["modified"] for r in refs) == sky["ready"] <= INPUT
    assert all(CYCLE <= r["modified"] <= r["retrieved"] <= prepared for r in refs)
    assert [t for t, v in sky["values"]] == list(range(CYCLE+6*H, LAST+1, 6*H))
    air = dict(sky["values"])
    reference = read(HERE / "air.json")["reference"]["selected"]["celsius"]
    normals = {int(k): v for k, v in read(HERE / "memory.json")["normals"].items()}
    gains = read(HERE / "initial.json")["gains"]
    section = channel()
    assert rounded(section) == read(HERE / "exchange.json")["section"]
    x = EXCHANGE*H/(section["depth"]*CAPACITY)
    result = dict(site=SITE, units="degC", quantity="UTC daily mean water temperature", prepared=prepared,
                  input=INPUT, first=START, end_exclusive=LAST, issue_air=CYCLE, gap_hours=12,
                  last_download=max(acquired, max(r["retrieved"] for r in refs)),
                  sha256_lf={name: digest(HERE/name) for name in FILES}, delays={})
    for lag in DELAYS:
        available = {t: v for t, (v, m) in values.items() if t <= INPUT-lag*H}
        h = history(available, INPUT, lag, normals)
        last = h["last"]
        change = available[last]-available[last-DAY]
        forced = still = h["anomaly"]
        # Include the gap in the thermal state, never in a target day's mean.
        for t in range(INPUT, START, H):
            _, forced = relax(forced, departure(t+H//2, air, reference), x)
            _, still = relax(still, 0., x)
        rows = []
        for lead in LEADS:
            target = START+(lead-1)*DAY
            f, s = [], []
            for t in range(target, target+DAY, H):
                weather, forced = relax(forced, departure(t+H//2, air, reference), x)
                control, still = relax(still, 0., x)
                f.append(weather)
                s.append(control)
            base = normals[day_key(target)]
            noon = target+DAY//2
            p = dict(held=h["held"], season=base, fixed=base+h["anomaly"]*exp(-(noon-last)/(14*DAY)),
                     weather=base+fmean(f), unforced=base+fmean(s))
            p.update(prediction(p, gains[f"{lag}-4-{lead}"], change))
            assert all(isfinite(v) and -2 <= v <= 40 for v in p.values())
            rows.append(dict(lead=lead, target=target, hours_to_noon=(noon-prepared)/H, predictions=p))
        result["delays"][str(lag)] = dict(history=h, change=change, rows=rows)
    return rounded(result)


def check():
    saved = read(OUTLOOK)
    receipt = read(SEAL)
    assert receipt["sha256_lf"] == digest(OUTLOOK)
    assert saved["prepared"] <= receipt["written"] < START
    assert saved == forecast(saved["prepared"])
    return receipt


def write_once(path, data):
    with path.open("xb") as stream:
        stream.write((json.dumps(data, indent=2, allow_nan=False)+"\n").encode())


if __name__ == "__main__":
    if not OUTLOOK.exists() and not SEAL.exists():
        state = forecast(int(datetime.now(timezone.utc).timestamp()))
        assert datetime.now(timezone.utc).timestamp() < START
        write_once(OUTLOOK, state)
        now = int(datetime.now(timezone.utc).timestamp())
        assert now < START
        write_once(SEAL, dict(written=now, sha256_lf=digest(OUTLOOK)))
    print(check())
