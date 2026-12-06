"""Bounded, fixed-window 500m radar acquisition; never scores model currents."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np
from scipy.io import netcdf_file

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "python"))
from fdmr_adapters.hfradar import parse_nc


def sha(data):
    return hashlib.sha256(data).hexdigest()


def clean(value):
    if isinstance(value, bytes):
        return value.decode("utf8", "replace")
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    return value


def metadata(data):
    with netcdf_file(io.BytesIO(data), mmap=False) as dataset:
        result = {
            "attributes": {k: clean(v) for k, v in dataset._attributes.items()},
            "variables": {},
        }
        for name, value in dataset.variables.items():
            row = {
                "dimensions": value.dimensions,
                "shape": value.data.shape,
                "attributes": {k: clean(v) for k, v in value._attributes.items()},
            }
            if name in ("time", "time_bnds", "depth", "depth_bnds", "lat", "lon"):
                row["values"] = value.data.tolist()
            result["variables"][name] = row
        return result


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    plan_file = Path(__file__).with_name("plan.json")
    plan = json.loads(plan_file.read_text())
    acquisition = plan["acquisition"]
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "raw").mkdir()
    (args.output / "plan.json").write_bytes(plan_file.read_bytes())
    (args.output / "acquire.py").write_bytes(Path(__file__).read_bytes())
    receipt = {
        "plan_sha256": sha(plan_file.read_bytes()),
        "source_sha256": sha(Path(__file__).read_bytes()),
        "started_utc": datetime.now(UTC).isoformat(),
        "requests": [],
    }

    def request(url, stem, netcdf=False):
        row = {"url": url, "started_utc": datetime.now(UTC).isoformat()}
        receipt["requests"].append(row)
        try:
            with urlopen(url, timeout=acquisition["socket_timeout_seconds"]) as reply:
                row["status"] = reply.status
                data = reply.read(acquisition["maximum_response_bytes"] + 1)
            if len(data) > acquisition["maximum_response_bytes"]:
                raise ValueError("Response exceeds declared bound")
            suffix = ".nc.gz" if netcdf else ".txt.gz"
            raw = args.output / "raw" / (stem + suffix)
            raw.write_bytes(gzip.compress(data, mtime=0))
            row.update(
                bytes=len(data),
                sha256=sha(data),
                file=raw.relative_to(args.output).as_posix(),
                compressed_sha256=sha(raw.read_bytes()),
            )
            return data
        except (OSError, ValueError) as error:
            row["error"] = type(error).__name__ + ": " + str(error)
            return None
        finally:
            row["finished_utc"] = datetime.now(UTC).isoformat()
            write(args.output / "receipt.json", receipt)

    for dataset in ("hfradar_uswc_2km", acquisition["dataset"]):
        base = "https://dods.ndbc.noaa.gov/thredds/dodsC/" + dataset
        for kind, extension in [
            ("dds", ".dds"),
            ("das", ".das"),
            ("bounds", ".ascii?time,time_bnds,depth,depth_bnds"),
        ]:
            request(base + extension, dataset + "-" + kind)
            print(
                dataset,
                kind,
                receipt["requests"][-1].get("error", "retained"),
                flush=True,
            )
    start = int(datetime.fromisoformat(acquisition["start_utc"]).timestamp())
    end = int(datetime.fromisoformat(acquisition["end_exclusive_utc"]).timestamp())
    south, north, west, east = acquisition["box_south_north_west_east"]
    chunks = []
    for index, clock in enumerate(range(start, end, 24 * 3600)):

        def iso(t):
            return datetime.fromtimestamp(t, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")

        params = {
            "var": acquisition["raw_variables"],
            "south": south,
            "north": north,
            "west": west,
            "east": east,
            "horizStride": 1,
            "time_start": iso(clock),
            "time_end": iso(min(clock + 23 * 3600, end - 3600)),
            "timeStride": 1,
            "accept": "netcdf",
        }
        url = (
            acquisition["server"]
            + "/"
            + acquisition["dataset"]
            + "?"
            + urlencode(params, doseq=True)
        )
        data = request(url, f"window-{index:02d}", netcdf=True)
        if data is not None:
            write(args.output / f"metadata-{index:02d}.json", metadata(data))
            try:
                current = parse_nc(data, provider="ndbc_ncss")
                if current.t.min() < clock or current.t.max() >= min(
                    clock + 24 * 3600, end
                ):
                    raise ValueError("Returned times outside fixed request")
                if chunks and (
                    not np.array_equal(current.lat, chunks[0].lat)
                    or not np.array_equal(current.lon, chunks[0].lon)
                ):
                    raise ValueError("Provider grid changed")
                chunks.append(current)
                receipt["requests"][-1]["finite_vectors"] = int(
                    np.isfinite(current.u + 1j * current.v).sum()
                )
            except (KeyError, OSError, ValueError) as error:
                receipt["requests"][-1]["parse_error"] = (
                    type(error).__name__ + ": " + str(error)
                )
        write(args.output / "receipt.json", receipt)
        print(
            "window",
            index,
            {
                k: v
                for k, v in receipt["requests"][-1].items()
                if k in ("finite_vectors", "error", "parse_error")
            },
            flush=True,
        )
    if chunks:
        arrays = {
            name: np.concatenate([getattr(c, name) for c in chunks])
            for name in ("t", "u", "v")
        }
        arrays.update(lat=chunks[0].lat, lon=chunks[0].lon)
        keys = set.intersection(*(set(c.quality) for c in chunks))
        arrays.update(
            {name: np.concatenate([c.quality[name] for c in chunks]) for name in keys}
        )
        np.savez_compressed(args.output / "normalized.npz", **arrays)
        receipt["normalized"] = {
            "sha256": sha((args.output / "normalized.npz").read_bytes()),
            "hours": len(arrays["t"]),
            "shape": arrays["u"].shape,
            "finite_vectors": int(np.isfinite(arrays["u"] + 1j * arrays["v"]).sum()),
        }
    receipt["finished_utc"] = datetime.now(UTC).isoformat()
    write(args.output / "receipt.json", receipt)


if __name__ == "__main__":
    main()
