"""Offline provenance, energy and failure checks. No observation archives."""

from datetime import datetime, timezone, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from importlib.metadata import version
import json
import platform
import shutil
import subprocess
import sys

from collect import HERE, BASE, EXTRA, DATES, case, digest
import rasterio


def moment(values):
    return datetime(
        int.from_bytes(values[:2], "big"), *values[2:7], tzinfo=timezone.utc
    )


def product(field, cycle, end, element):
    """Verify the binary interval independently of filename or plain-text index.

    WMO product definition template 4.8. Octet numbers in the specification
    begin at one in each section. In particular, octet 47 records the average
    and 50 to 53 its duration. The forecast offset refers to the beginning.
    """
    raw = field.read_bytes()
    assert (
        raw[:4] == b"GRIB"
        and raw[7] == 2
        and int.from_bytes(raw[8:16], "big") == len(raw)
    )
    cursor = 16
    sections = {}
    while cursor < len(raw) - 4:
        count = int.from_bytes(raw[cursor : cursor + 4], "big")
        number = raw[cursor + 4]
        assert count >= 5 and cursor + count <= len(raw) - 4 and number not in sections
        sections[number] = raw[cursor : cursor + count]
        cursor += count
    assert raw[cursor:] == b"7777"
    reference = sections[1]
    assert moment(reference[12:19]) == cycle and reference[11] == 1
    body = sections[4]
    assert int.from_bytes(body[7:9], "big") == 8
    assert body[11] == 2 and body[22] == 1
    assert body[17] == 1 and int.from_bytes(body[18:22], "big") == end - 6
    assert moment(body[34:41]) == cycle + timedelta(hours=end)
    assert body[41] == 1 and int.from_bytes(body[42:46], "big") == 0
    assert body[46] == 0 and body[48] == 1 and int.from_bytes(body[49:53], "big") == 6
    with rasterio.open(field) as dataset:
        tags = dataset.tags(1)
        assert tags["GRIB_SHORT_NAME"] == "0-SFC" and tags["GRIB_UNIT"] == "[W/(m^2)]"
        assert tags["GRIB_ELEMENT"] == element
        assert int(tags["GRIB_FORECAST_SECONDS"]) == (end - 6) * 3600


def execute(work, folder, program="driver.py", reason=None):
    proc = subprocess.run(
        [sys.executable, str(work / program), str(folder)],
        capture_output=True,
        timeout=60,
    )
    if reason is not None:
        assert proc.returncode and reason in proc.stderr
        assert not (folder / "driver.json").exists()
    elif proc.returncode:
        raise ValueError(proc.stderr.decode())


def verify(folder):
    # New private cache, no original driver. All inputs are immutable files
    # shared by link. The two tiny files used in mutation tests are copies.
    with TemporaryDirectory(dir=folder) as tmp:
        root = Path(tmp)
        work = root / "repo/tools/validation" / HERE.name
        work.mkdir(parents=True)
        for prior in [BASE, EXTRA]:
            (work.parent / prior.name).symlink_to(prior, target_is_directory=True)
        sources = {}
        for path in HERE.glob("*.py"):
            shutil.copyfile(path, work / path.name)
            sources[path.name] = digest(path)
        fresh = root / "cache"
        fresh.mkdir()
        for src in folder.iterdir():
            if src.is_file() and src.name != "driver.json":
                (fresh / src.name).symlink_to(src)
        execute(work, fresh)
        execute(work, fresh, "longwave.py")
        for label in ("driver.json", "longwave.json"):
            assert digest(HERE / label) == digest(work / label)
        report = json.loads((HERE / "driver.json").read_bytes())
        assert (
            digest(fresh / "driver.json")
            == report["driver_sha256"]
            == digest(folder / "driver.json")
        )
        series = json.loads((fresh / "driver.json").read_bytes())
        assert list(series) == DATES
        verified = {}
        total = 0
        differences = []
        for tag, item in series.items():
            _, issue, cycle = case(tag)
            stamp = cycle.strftime("%Y%m%d%H")
            point = folder / (stamp + "-sun.json")
            record = json.loads(point.read_bytes())
            hourly = record["hourly"]
            original = dict(
                zip(hourly["time"], hourly["shortwave_radiation"], strict=True)
            )
            rows = item["points"]
            assert (
                len(rows) == 336
                and item["origin"] == issue.timestamp()
                and item["cycle"] == cycle.timestamp()
            )
            energy = 0.0
            for step, p in enumerate(rows):
                end = issue + timedelta(hours=step + 1)
                assert p["t"] == end.timestamp() and p["from_s"] == p["t"] - 3600
                assert p["shortwave_wm2"] == original[end.strftime("%Y-%m-%dT%H:%M")]
                energy += p["shortwave_wm2"] * 3600
            meta = report["coverage"][tag]
            assert abs(meta["mj_m2_total"] - energy * 1e-6) < 1e-8
            for check in meta["checks"]:
                h = check["end_h"]
                path = folder / f"{stamp}-{h:03}-DSWRF.grib"
                assert digest(path) == check["sha256"]
                product(path, cycle, h, "DSWRF")
                block = [
                    p["shortwave_wm2"]
                    for p in rows
                    if (h - 6) * 3600 < p["t"] - item["cycle"] <= h * 3600
                ]
                assert len(block) == 6
                difference = sum(block) / 6 - check["native_mean_wm2"]
                assert abs(difference - check["difference_wm2"]) < 1e-10
                differences.append(difference)
            verified[tag] = dict(
                mj_m2=energy / 1e6,
                samples=len(rows),
                checked_blocks=len(meta["checks"]),
            )
            total += len(rows)
        lw = json.loads((HERE / "longwave.json").read_bytes())
        for check in lw["native"]:
            h = check["end_h"]
            product(
                folder / f"2026091800-{h:03}-DLWRF.grib", case("09-18")[2], h, "DLWRF"
            )
        assert total == 2352 and len(differences) == 16
        trials = ["unit", "instant", "late", "energy"]
        for trial in trials:
            bad = root / trial
            bad.mkdir()
            point = "2026081900-sun.json"
            tail = "2026081900-surface-after.xml"
            for src in fresh.iterdir():
                if src.name not in (point, tail, "driver.json"):
                    (bad / src.name).symlink_to(src.resolve())
            data = json.loads((fresh / point).read_bytes())
            summary = (fresh / tail).read_text()
            if trial == "unit":
                data["hourly_units"]["shortwave_radiation"] = "kWh/m²"
            if trial == "instant":
                data["hourly"]["time"][18] = data["hourly"]["time"][19]
            if trial == "late":
                a = summary.index("<LastModified>") + len("<LastModified>")
                b = summary.index("</LastModified>", a)
                summary = summary[:a] + "2026-08-19T08:01:00.000Z" + summary[b:]
            if trial == "energy":
                data["hourly"]["shortwave_radiation"][18] += 150
            (bad / point).write_text(json.dumps(data))
            (bad / tail).write_text(summary)
            execute(
                work,
                bad,
                reason=b"AssertionError"
                if trial != "energy"
                else b"At least one NOAA check failed",
            )
    return dict(
        python=platform.python_version(),
        dependencies={k: version(k) for k in ("numpy", "scipy", "rasterio")},
        code=sources,
        driver=report["driver_sha256"],
        report=digest(HERE / "driver.json"),
        longwave=digest(HERE / "longwave.json"),
        checks=verified,
        intervals=total,
        max_abs_difference_wm2=max(map(abs, differences)),
        mean_abs_difference_wm2=sum(map(abs, differences)) / len(differences),
        shortwave_blocks=len(differences),
        longwave_blocks=len(lw["native"]),
        rejected=trials,
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python with assertions")
    record = verify(Path(sys.argv[1]).resolve())
    path = HERE / "verified.json"
    raw = (json.dumps(record, indent=2, allow_nan=False) + "\n").encode()
    if path.exists():
        assert path.read_bytes() == raw
    else:
        with path.open("xb") as out:
            out.write(raw)
    print(
        record["max_abs_difference_wm2"],
        record["mean_abs_difference_wm2"],
        record["rejected"],
    )
