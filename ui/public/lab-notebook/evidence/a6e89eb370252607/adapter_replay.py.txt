"""Offline replay. Responses are archived public replies. The two-row cache is synthetic."""
import hashlib
import json
from pathlib import Path
import sys
from unittest.mock import patch

from fdmr_adapters import cdec
from fdmr_store import Store


class Archive:
    def __init__(self, url, *pages):
        self.url, self.pages = url, list(pages)
        self.calls = 0

    def get_json(self, url):
        if self.url and self.url != url:
            raise ValueError("Unexpected query")
        self.calls += 1
        return self.pages.pop(0)


def run(path):
    manifest = json.loads(Path(__file__).with_name("receipts.json").read_bytes())
    records = {r["name"]: r for r in manifest["responses"]}

    def payload(name):
        data = (path / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != records[name]["sha256"]:
            raise ValueError("Source changed")
        return json.loads(data)

    results = {}
    start = cdec.to_utc("2026-06-15 00:00")
    end = cdec.to_utc("2026-06-16 23:59")
    for site, parameter, frequency in [("LIS", "discharge", "E"), ("MRZ", "gage_height", "E"),
                                       ("NHG", "reservoir_outflow", "H"), ("DLC", "discharge", "H"),
                                       ("HRO", "pumping", "D")]:
        key = f"short-{site}.json"
        before, later = payload(key), payload("again-" + key)
        if before or not later or records[key]["url"] != records["again-" + key]["url"]:
            raise ValueError("Wrong archive pairing")
        args = (site, parameter, start, end, frequency)
        seed = Store()
        client = Archive(records[key]["url"], later)
        cdec.CdecAdapter(seed, client).fetch_values(*args)
        observed = seed.values("cdec", site, parameter, start, end)
        if len(observed) < 2:
            results[site] = dict(available=len(observed), insufficient_overlap=True)
            seed.close()
            continue
        cache = Store()
        cache.put_values("cdec", site, parameter, cdec.SENSORS[parameter].unit, observed[:2])
        client = Archive(records[key]["url"], before, later)
        # Each case represents a separate polling cycle. No network or real sleeping.
        with patch.object(cdec, "_next_empty_probe", 0.0, create=True), patch.object(cdec, "sleep", create=True) as wait:
            n = cdec.CdecAdapter(cache, client).fetch_values(*args)
        final = cache.values("cdec", site, parameter, start, end)
        results[site] = dict(cached_before=2, kept=n, retained=len(final), available=len(observed),
                             matches_complete_reply=final == observed, requests=client.calls, waits=wait.call_count)
        for store in (cache, seed):
            store.close()
    return {"adapter_sha256": hashlib.sha256(Path(cdec.__file__).read_bytes()).hexdigest(), "cases": results}


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(json.dumps(run(Path(sys.argv[1])), sort_keys=True, indent=2) + "\n", encoding="utf8")
