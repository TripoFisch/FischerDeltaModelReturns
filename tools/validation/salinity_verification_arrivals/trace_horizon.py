"""Read-only provenance trace of the frozen forecast's 19-hour coverage tail."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import tarfile
import time

import h5py


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stamp(value):
    return int(datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp())


def iso(value):
    return datetime.fromtimestamp(value, timezone.utc).isoformat()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    evidence = args.model / "tools/validation/salinity_prospective_contest/evidence"
    declaration = json.loads((evidence / "prospective-results-s5/declaration.json").read_bytes())
    launch = declaration["launch_plan"]
    manifest = json.loads((evidence / "operational-input-manifest.json").read_bytes())
    sources = {}
    for name in ["python/fdmr_runner/delta.py", "python/fdmr_plugins/dsm2/fields.py",
                 "python/fdmr_plugins/dsm2/dss.py", "tools/validation/assimilation/forecast_origin.py"]:
        frozen = [digest for path, digest in declaration["source_files"].items() if path.endswith("/" + name)]
        assert len(frozen) == 1 and sha(args.model / name) == frozen[0]
        target = name.replace("/", "__") + ".txt"
        (args.out / target).write_bytes((args.model / name).read_bytes())
        sources[name] = dict(sha256=frozen[0], retained=target)
    members = {}
    with tarfile.open(args.archive) as archive:
        for name in ("original_inputs/000-config.inp", "original_inputs/002-hydro.inp", "original_inputs/003-qual_ec.inp"):
            member = archive.getmember(name)
            data = archive.extractfile(member).read()
            assert len(data) == manifest["files"][name]["bytes"]
            assert hashlib.sha256(data).hexdigest() == manifest["files"][name]["sha256"]
            target = name.split("/")[-1] + ".txt"
            (args.out / target).write_bytes(data)
            members[name] = dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), retained=target)
        hydro_member = archive.getmember("hydro.h5")
        digest = hashlib.sha256()
        started = time.monotonic()
        with archive.extractfile(hydro_member) as stream:
            while block := stream.read(1024 * 1024):
                digest.update(block)
                assert time.monotonic() - started < 45, "bounded local hash time exceeded"
        assert hydro_member.size == manifest["files"]["hydro.h5"]["bytes"]
        assert digest.hexdigest() == manifest["files"]["hydro.h5"]["sha256"]
        with h5py.File(archive.extractfile(hydro_member), "r") as hydro:
            flow = hydro["hydro/data/channel flow"]
            local_start = flow.attrs["start_time"][0].decode()
            interval = flow.attrs["interval"][0].decode()
            shape = list(flow.shape)
        members["hydro.h5"] = dict(bytes=hydro_member.size, sha256=digest.hexdigest(),
                                   full_member_hash_rechecked=True, local_hash_seconds=time.monotonic() - started)
    # DSM2 uses fixed PST (UTC-8), never the machine's local time or daylight saving.
    pst_offset, day = 8 * 3600, 86400
    hydro_start = int(datetime.strptime(local_start, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).timestamp()) + pst_offset
    assert interval == "5min"
    hydro_end = hydro_start + (shape[0] - 1) * 300
    run_clock = int(datetime.strptime(launch["source_run"], "%Y%m%dT%H%MZ").replace(tzinfo=timezone.utc).timestamp())
    today = (run_clock - pst_offset) // day * day + pst_offset
    generated_end = today + 14 * day
    origin, requested, declared = map(stamp, (launch["origin"], launch["requested_end"], launch["available_forcing_end"]))
    assert requested == origin + 14 * day
    assert hydro_end == generated_end == declared
    assert (requested - declared) == 19 * 3600
    config = (args.out / "000-config.inp.txt").read_text()
    assert re.search(r"^END_DATE\s+19DEC2026\s*$", config, re.M)
    assert re.search(r"^END_TIME\s+0000\s*$", config, re.M)
    receipt = {"schema": 1, "created_at": datetime.now(timezone.utc).isoformat(),
               "classification": "Read-only coverage provenance; independent of observation ranking and no forecast extension",
               "source_script_sha256": sha(Path(__file__)),
               "frozen_declaration_sha256": sha(evidence / "prospective-results-s5/declaration.json"),
               "operational_manifest_sha256": sha(evidence / "operational-input-manifest.json"),
               "source_run": launch["source_run"], "source_run_clock_from_name_utc": iso(run_clock),
               "publication_clock_pst_midnight_utc": iso(today),
               "driver_rule": "end = pst_midnight(now) + ahead * 86400, with ahead=14",
               "hydro": {"dataset": "hydro/data/channel flow", "shape": shape, "start_time_attribute_pst": local_start,
                         "interval_attribute": interval, "start_utc": iso(hydro_start), "end_utc": iso(hydro_end)},
               "research_origin_utc": iso(origin), "requested_end_utc": iso(requested), "frozen_end_utc": iso(declared),
               "available_hours_after_research_origin": (declared - origin) / 3600,
               "unavailable_tail_hours": (requested - declared) / 3600,
               "source_members": members, "executed_source_identity": sources,
               "interpretation": "The archived carrier and config stop at a run end measured from PST midnight. The contest origin is 19 hours after that midnight, so only 317 of 336 requested hours are present. This is a publication/run-clock coverage limit, not proof of an external agency forcing limit.",
               "qualification": "The driver constructs live input grids with an additional day of padding, but this trace does not establish that every underlying source has valid forecasts through an extended end. Held/repeated/forecast assumptions need their own per-source support checks.",
               "future_fix_to_evaluate": "For a new prospective issue, derive an explicit target end from frozen origin plus 14 elapsed days, require all hydraulic and boundary records through that endpoint before launch, and disclose each source's extrapolation. Test issue times across UTC/PST midnight. Do not extend or rerun this already-issued contest."}
    (args.out / "coverage-provenance.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("driver_rule", "hydro", "research_origin_utc", "requested_end_utc",
                                                  "frozen_end_utc", "available_hours_after_research_origin", "unavailable_tail_hours")}, indent=2))


if __name__ == "__main__":
    main()
