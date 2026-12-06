"""Continue the single coordinate-corrected acquisition, reusing its first day."""

from __future__ import annotations

import argparse
import gzip
import json
import re
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np

if __package__:
    from .acquire import metadata, parse_nc, sha, write
else:
    from acquire import metadata, parse_nc, sha, write


def native_axes(path):
    text = gzip.decompress(path.read_bytes()).decode()
    return {
        name: np.fromstring(
            re.search(r"\n" + name + r"\[\d+\]\n(.*?)\n\n", text, re.DOTALL)[1], sep=","
        )
        for name in ("lat", "lon")
    }


def validate(current, axes, start):
    if not np.array_equal(current.t, np.arange(start, start + 24 * 3600, 3600)):
        raise ValueError("Incomplete or shifted day")
    for name in ("lat", "lon"):
        found = getattr(current, name)
        difference = abs(found[:, None] - axes[name][None, :])
        if np.max(difference.min(axis=1)) > 1e-5 or len(
            np.unique(difference.argmin(axis=1))
        ) != len(found):
            raise ValueError(
                "Subset coordinates differ from the independent native grid"
            )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("first_day", type=Path)
    p.add_argument("native_axis", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    folder = Path(__file__).parent
    plan = json.loads((folder / "plan.json").read_text())
    amendment = json.loads((folder / "coordinate-amendment.json").read_text())
    axes = native_axes(a.native_axis)
    config = plan["acquisition"]
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "raw").mkdir()
    receipt = {
        "started_utc": datetime.now(UTC).isoformat(),
        "source_sha256": sha(Path(__file__).read_bytes()),
        "helper_sha256": sha((folder / "acquire.py").read_bytes()),
        "plan_sha256": sha((folder / "plan.json").read_bytes()),
        "amendment_sha256": sha((folder / "coordinate-amendment.json").read_bytes()),
        "native_axis_sha256": sha(a.native_axis.read_bytes()),
        "requests": [],
    }
    for filename in (
        "plan.json",
        "coordinate-amendment.json",
        "complete_clipped.py",
        "acquire.py",
    ):
        (a.output / filename).write_bytes((folder / filename).read_bytes())
    (a.output / "native-axis.txt.gz").write_bytes(a.native_axis.read_bytes())
    start = int(datetime.fromisoformat(config["start_utc"]).timestamp())
    end = int(datetime.fromisoformat(config["end_exclusive_utc"]).timestamp())
    chunks = []
    south, north, west, east = amendment["box_south_north_west_east"]
    for index, clock in enumerate(range(start, end, 24 * 3600)):
        row = {"index": index, "started_utc": datetime.now(UTC).isoformat()}
        receipt["requests"].append(row)
        try:
            if index == 0:
                first = json.loads((a.first_day / "receipt.json").read_text())
                data = gzip.decompress((a.first_day / "first-day.nc.gz").read_bytes())
                if sha(data) != first["sha256"]:
                    raise ValueError("Retained first-day identity changed")
                row.update(url=first["url"], reused_first_day=True)
            else:

                def iso(t):
                    return datetime.fromtimestamp(t, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")

                params = {
                    "var": config["raw_variables"],
                    "south": south,
                    "north": north,
                    "west": west,
                    "east": east,
                    "horizStride": 1,
                    "time_start": iso(clock),
                    "time_end": iso(clock + 23 * 3600),
                    "timeStride": 1,
                    "accept": "netcdf",
                }
                row["url"] = (
                    config["server"]
                    + "/"
                    + config["dataset"]
                    + "?"
                    + urlencode(params, doseq=True)
                )
                with urlopen(
                    row["url"], timeout=config["socket_timeout_seconds"]
                ) as reply:
                    row["status"] = reply.status
                    data = reply.read(config["maximum_response_bytes"] + 1)
                if len(data) > config["maximum_response_bytes"]:
                    raise ValueError("Response exceeds declared bound")
            raw = a.output / "raw" / f"window-{index:02d}.nc.gz"
            raw.write_bytes(gzip.compress(data, mtime=0))
            row.update(
                bytes=len(data),
                sha256=sha(data),
                compressed_sha256=sha(raw.read_bytes()),
                file=raw.relative_to(a.output).as_posix(),
            )
            write(a.output / f"metadata-{index:02d}.json", metadata(data))
            current = parse_nc(data, provider="ndbc_ncss")
            validate(current, axes, clock)
            if chunks and (
                not np.array_equal(current.lat, chunks[0].lat)
                or not np.array_equal(current.lon, chunks[0].lon)
            ):
                raise ValueError("Provider grid changed between chunks")
            chunks.append(current)
            row["finite_vectors"] = int(np.isfinite(current.u + 1j * current.v).sum())
        except Exception as error:
            row["error"] = type(error).__name__ + ": " + str(error)
            write(a.output / "receipt.json", receipt)
            raise
        finally:
            row["finished_utc"] = datetime.now(UTC).isoformat()
            write(a.output / "receipt.json", receipt)
        print("window", index, "finite vectors", row["finite_vectors"], flush=True)
    arrays = {
        name: np.concatenate([getattr(c, name) for c in chunks])
        for name in ("t", "u", "v")
    }
    arrays.update(lat=chunks[0].lat, lon=chunks[0].lon)
    for name in set.intersection(*(set(c.quality) for c in chunks)):
        arrays[name] = np.concatenate([c.quality[name] for c in chunks])
    np.savez_compressed(a.output / "normalized.npz", **arrays)
    receipt["normalized"] = {
        "sha256": sha((a.output / "normalized.npz").read_bytes()),
        "hours": len(arrays["t"]),
        "shape": arrays["u"].shape,
        "finite_vectors": int(np.isfinite(arrays["u"] + 1j * arrays["v"]).sum()),
    }
    receipt["finished_utc"] = datetime.now(UTC).isoformat()
    write(a.output / "receipt.json", receipt)


if __name__ == "__main__":
    main()
