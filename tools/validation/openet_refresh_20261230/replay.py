"""Replay the calendar with scripted OpenET responses. No network access or keys.

Run with the target model's python/ on PYTHONPATH. Use the exact same script
against 2.1.4 and the candidate. All test measurements are invented.
"""
from contextlib import redirect_stdout
from datetime import date
from io import StringIO
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from urllib.error import HTTPError

from fdmr_adapters import openet
from fdmr_adapters.units import iso_utc
from fdmr_runner import fetch, soil
from fdmr_runner.cycle import fetch_args
from fdmr_runner.region import load_region
from fdmr_store import Store, Value

DAY = 86400
NOW = iso_utc("2026-12-30")
REGION = Path("regions/sf-bay-delta")
AREA = next(a for a in soil.areas(REGION) if a["site"] == "area:delta")
SAMPLES = soil.openet_samples(AREA)
PARAM = "evapotranspiration"


def dates(t):
    return date.fromordinal(date(1970, 1, 1).toordinal() + t // DAY).isoformat()


def replay(mode, hours):
    with TemporaryDirectory() as tmp:
        filename = Path(tmp) / "store.db"
        store = Store(filename)
        for i, sample in enumerate(SAMPLES):
            # The end dates reproduce the earlier receipt. The values are artificial.
            last = iso_utc("2026-12-17" if not i else "2026-12-16")
            if mode == "late-gap":
                last = NOW - 2 * DAY
            rows = [Value(t, 1.) for t in range(NOW - 60 * DAY, last + DAY, DAY)
                    if not (mode == "late-gap" and i == 1 and t == NOW - 5 * DAY)]
            store.put_values(openet.SOURCE, sample["site"], PARAM, "mm", rows)

        requests = []
        failures, kept = 0, 0
        fixed_publication = iso_utc("2026-12-16")
        fake_key = Path(tmp) / "fixture"
        fake_key.write_text("simulated", encoding="utf-8")

        def post(url, body, **kw):
            assert url == openet.URL and kw["headers"]["Authorization"] == "simulated"
            start, end = map(iso_utc, body["date_range"])
            requests.append((dates(start), dates(end)))
            # Two hypothetical 404 mechanisms, plus a true outage.
            lag = 13 if mode in ("slow-edge", "slow-empty") else 4
            latest = fixed_publication if mode == "no-new-dates" else clock - clock % DAY - lag * DAY
            if mode == "slow-empty" and end > latest:
                return []
            if (mode in ("reject-edge", "slow-edge") and end > latest) or mode == "outage" or start > latest:
                raise HTTPError(url, 404, "scripted", {}, None)
            # A repeat is deliberately different. The refresh must not revise stored days.
            return [{"time": dates(t), "et": 2.} for t in range(start, min(end, latest) + DAY, DAY)]

        args = SimpleNamespace(region=REGION, store=filename, pause=0, forecast_only=False)
        assert "--forecast-only" not in fetch_args("hourly")
        region = load_region(REGION)
        before = soil.water_in(store, AREA["site"], NOW)
        with (patch.object(openet, "KEY_FILE", fake_key), patch.object(fetch, "OPENET_KEY", fake_key, create=True),
              patch.object(openet.http, "post_json", post), redirect_stdout(StringIO()),
              patch.object(soil, "areas", return_value=[AREA]), patch.object(soil, "load", return_value=region.soil_moisture),
              patch.object(fetch.virtual, "areas", return_value=[])):
            for hour in range(hours):
                clock = NOW + hour * 3600
                run = fetch.Run(args, region, store, clock, clock - 16 * DAY)
                fetch.plan_land(run)
                for call in run.queues.get("openet", []):
                    call()
                failures += run.failures
                kept += run.attempts
        after = soil.water_in(store, AREA["site"], clock)
        newest = [dates(store.latest(openet.SOURCE, s["site"], PARAM)[0]) for s in SAMPLES]
        revised = sum(store.values(openet.SOURCE, s["site"], PARAM, fixed_publication,
                                   fixed_publication + DAY)[0].value != 1 for s in SAMPLES)
        store.close()
        return dict(hours=hours, requests=len(requests), attempts=kept, failures=failures,
                    first_two_batches=requests[0:12:6], prior_day_rewrites=revised,
                    newest_daily_dates=newest, before=before, after=after)


if __name__ == "__main__":
    cases = [
        ("no-new-dates", 1), ("late-gap", 1), ("reject-edge", 49),
        ("outage", 49), ("four-day-lag", 24 * 31)]
    if "--edge" in sys.argv:
        cases = [("slow-edge", 97), ("slow-empty", 97), ("outage", 97)]
    print(json.dumps({k: replay(k, h) for k, h in cases}, indent=2))
