"""Prepare the Battery research outlook once, then verify the sealed files offline."""

from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
from math import isfinite
from pathlib import Path
import sys

from harbor_morning import CUTOFF, DELAYS, OFFSET
from harbor_tendency import HERE, adjusted, features, prior, read, save
from intake_columbia import H, checked, coops, instant, utc

SITE = "8518750"
DAY = date(2026, 12, 27)
T = instant("2026-12-27T14:00Z")
STOP = T + 2 * H
URL = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?product=water_temperature&application=Sturgeon&station=8518750&begin_date=20261224%2000:00&end_date=20261227%2012:00&time_zone=gmt&units=metric&interval=h&format=json"
OUTLOOK = HERE / "outlook.json"
SEAL = HERE / "sealed.json"
FILES = ("forward.md", "morning.md", "recent.md", "harbor_morning.py", "harbor_tendency.py",
         "battery_outlook.py", "intake.json", "morning.json", "../harbor_heat_20261227/stations.json",
         "../harbor_heat_20261227/local_decay.py", "../harbor_heat_20261227/thermometers.py",
         "../columbia_thermal_20261227/intake_columbia.py")


def digest(path):
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def capture(folder):
    ref = checked(folder, "fetch.jsonl")["battery.json"]
    assert ref["url"] == URL
    payload = read(folder / "battery.json")
    assert payload["metadata"]["name"] == "The Battery"
    observations, removed = coops(payload, SITE, URL)
    assert all(T - 86 * H <= t <= T - 2 * H for t in observations)
    return dict(receipt=ref, site=SITE, excluded=removed, readings=sorted([t, v] for t, v in observations.items()))


def forecast(prepared):
    source = read(HERE / "intake.json")
    receipt = source["receipt"]
    assert T <= receipt["retrieved"] <= prepared < STOP
    assert receipt["url"] == URL and source["site"] == SITE
    assert CUTOFF == 14 and DAY.isoformat() == utc(T)[:10]
    values = dict(source["readings"])
    assert len(values) == len(source["readings"])
    assert all(t % H == 0 and T - 86 * H <= t <= T - 2 * H and -2 <= v <= 40 for t, v in values.items())
    archive = read(prior.HERE / "stations.json")["hourly"][SITE]
    _, _, obs = prior.inputs({k: v for k, v in archive.items() if date.fromisoformat(k).year in prior.EARLY})
    climate = prior.regular(obs)
    normal = {}
    for step in range(-4, 15):
        day = DAY + timedelta(days=step)
        normal[day.toordinal()] = climate[prior.calendar_day(day)]
    study = read(HERE / "morning.json")
    out = dict(site=SITE, units="degC", target="Water temperature, UTC daily mean",
               prepared=prepared, prepared_utc=utc(prepared), received=receipt["retrieved"],
               reference=T, sha256_lf={name: digest(HERE / name) for name in FILES}, delays={})
    for delay in DELAYS:
        data = study[f"{SITE}-{delay}"]
        assert data["decision"]["passed"] and data["cutoff_hour"] == CUTOFF and data["delay"] == delay
        available = {t: v for t, v in values.items() if T - delay * H - 72 * H < t <= T - delay * H}
        absolute = DAY.toordinal() * 24 + CUTOFF
        hours = {absolute + (t - T) // H: v for t, v in available.items()}
        state = prior.recent(hours, normal, DAY, OFFSET + delay)
        assert state and state[1] == max(hours)
        signals = features(hours, normal, DAY, OFFSET + delay, state)
        rows = []
        season = prior.season(DAY + timedelta(days=1))
        for target, p in prior.predict(state, DAY, normal, data["base"]):
            lead = (target - DAY).days
            predictions = dict(zip(prior.METHODS, p, strict=True))
            predictions["trial"] = adjusted(lead, p[-1], signals, data["fit"][season])
            assert all(isfinite(v) and -2 <= v <= 40 for v in predictions.values())
            noon = instant(target.isoformat() + "T12:00Z")
            past = data["scores"][str(lead)]["trial"]
            rows.append(dict(day=lead, date=str(target), hours_to_noon=round((noon - prepared) / H, 6),
                             predictions={k: round(v, 8) for k, v in predictions.items()},
                             past_trial_errors=[past["p10"], past["p90"]]))
        assert len(rows) == 14
        out["delays"][str(delay)] = dict(hours=len(hours), latest=utc(max(available)), rows=rows)
    return out


def check():
    saved, seal = read(OUTLOOK), read(SEAL)
    assert seal["sha256_lf"] == digest(OUTLOOK)
    assert saved["prepared"] <= seal["written"] < STOP
    assert saved == forecast(saved["prepared"])
    return seal


def clock():
    return int(datetime.now(timezone.utc).timestamp())


if __name__ == "__main__":
    if len(sys.argv) == 2:
        save(HERE / "intake.json", capture(Path(sys.argv[1])))
    if not OUTLOOK.exists() and not SEAL.exists():
        result = forecast(clock())
        assert clock() < STOP
        save(OUTLOOK, result)
        stamp = clock()
        assert stamp < STOP
        save(SEAL, dict(written=stamp, sha256_lf=digest(OUTLOOK)))
    print(check())
