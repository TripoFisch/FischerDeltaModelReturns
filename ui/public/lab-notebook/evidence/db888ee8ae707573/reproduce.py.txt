"""Independent offline NCSS/coordinate/metadata verification (numpy/scipy).

No imports from the acquisition or production decoder and no model scores.
Run: python source/reproduce.py EXTRACTED_ROOT --output receipt.json
"""

from pathlib import Path
import argparse, gzip, hashlib, io, json, re
import numpy as np
from scipy.io import netcdf_file


def digest(data):
    return hashlib.sha256(data).hexdigest()


def ascii_vector(text, name):
    lines = text.splitlines()
    found = [
        i
        for i, line in enumerate(lines)
        if re.fullmatch(re.escape(name) + r"\[\d+\]", line)
    ]
    assert len(found) == 1
    idx = found[0]
    length = int(re.search(r"\[(\d+)\]", lines[idx]).group(1))
    values = np.array([float(v.strip()) for v in lines[idx + 1].split(",")])
    assert len(values) == length
    return values


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    r = a.root
    complete = r / "corrected"
    receipt = json.loads((complete / "receipt.json").read_text())
    normalized = complete / "normalized.npz"
    assert (
        digest(normalized.read_bytes())
        == "278abc139eaffc00eb8d89989d60503b1f40a951c5926fd26a784a3c3d44093c"
    )
    axistext = gzip.decompress((complete / "native-axis.txt.gz").read_bytes()).decode()
    axes = {k: ascii_vector(axistext, k) for k in ["lat", "lon"]}
    chunks = []
    checks = 0
    max_coordinate_error = 0.0
    failed = []
    # Preserve every failed reply; verify wrapping alone cannot recover its grid.
    initial = json.loads((r / "initial/receipt.json").read_text())
    for row in initial["requests"]:
        if "file" not in row:
            continue
        data = gzip.decompress((r / "initial" / row["file"]).read_bytes())
        assert digest(data) == row["sha256"]
        checks += 1
        if not row["file"].endswith(".nc.gz"):
            continue
        with netcdf_file(io.BytesIO(data), mmap=False) as f:
            lon = np.asarray(f.variables["lon"].data, float).copy()
            wrapped = (lon + 180) % 360 - 180
            error = abs(wrapped[:, None] - axes["lon"][None, :]).min(axis=1)
            assert error.max() > 1e-5
            failed.append(
                {
                    "file": row["file"],
                    "longitude_count": len(lon),
                    "reported_endpoints": lon[[0, -1]].tolist(),
                    "wrapped_endpoints": wrapped[[0, -1]].tolist(),
                    "maximum_native_axis_mismatch_degrees": float(error.max()),
                    "parse_error": row.get("parse_error"),
                }
            )
    for i, row in enumerate(receipt["requests"]):
        zipped = (complete / row["file"]).read_bytes()
        data = gzip.decompress(zipped)
        assert (
            digest(zipped) == row["compressed_sha256"]
            and digest(data) == row["sha256"]
            and len(data) == row["bytes"]
        )
        checks += 3
        with netcdf_file(io.BytesIO(data), mmap=False) as f:

            def decoded(key):
                var = f.variables[key]
                values = np.array(var.data, dtype=float, copy=True)
                # These retained NCSS responses are already decoded float data.
                assert not hasattr(var, "scale_factor") and not hasattr(
                    var, "add_offset"
                )
                if hasattr(var, "_FillValue"):
                    values[values == float(var._FillValue)] = np.nan
                assert (
                    not hasattr(var, "valid_range")
                    and not hasattr(var, "valid_min")
                    and not hasattr(var, "valid_max")
                )
                return values

            arrays = {
                k: decoded(k)
                for k in [
                    "time",
                    "lat",
                    "lon",
                    "u",
                    "v",
                    "hdop",
                    "number_of_sites",
                    "number_of_radials",
                ]
            }
            arrays["t"] = arrays.pop("time")
            assert f.variables["time"].units == b"seconds since 1970-01-01"
            assert f.variables["u"].units == f.variables["v"].units == b"m s-1"
            assert (
                f.variables["u"].dimensions
                == f.variables["v"].dimensions
                == ("time", "lat", "lon")
            )
            for coord in ["lat", "lon"]:
                distance = abs(arrays[coord][:, None] - axes[coord][None, :])
                indices = distance.argmin(axis=1)
                assert (
                    len(np.unique(indices)) == len(indices)
                    and (np.diff(indices) == 1).all()
                )
                err = float(distance.min(axis=1).max())
                assert err <= 1e-5
                max_coordinate_error = max(max_coordinate_error, err)
            assert np.array_equal(
                arrays["t"],
                np.arange(1795132800 + i * 86400, 1795132800 + (i + 1) * 86400, 3600),
            )
            assert not np.any(
                abs(arrays["u"][np.isfinite(arrays["u"])]) > 10
            ) and not np.any(abs(arrays["v"][np.isfinite(arrays["v"])]) > 10)
            for key in ["hdop", "number_of_sites", "number_of_radials"]:
                arrays[key][arrays[key] < 0] = np.nan
            chunks.append(arrays)
    with np.load(normalized) as z:
        assert set(z.files) == set(chunks[0])
        for key in z.files:
            value = (
                chunks[0][key]
                if key in ["lat", "lon"]
                else np.concatenate([chunk[key] for chunk in chunks])
            )
            assert np.array_equal(value, z[key], equal_nan=True), key
            checks += value.size
        shape = list(z["u"].shape)
        finite = int(np.isfinite(z["u"] + 1j * z["v"]).sum())
        clock = z["t"].copy()
    assert finite == 55314 and shape == [360, 41, 38]
    bounds_result = {}
    for product in ["hfradar_uswc_2km", "hfradar_uswc_500m"]:
        text = gzip.decompress(
            (r / "initial/raw" / (product + "-bounds.txt.gz")).read_bytes()
        ).decode()
        t = ascii_vector(text, "time")
        depth = ascii_vector(text, "depth_bnds")
        lines = text.splitlines()
        start = next(
            j for j, line in enumerate(lines) if line == f"time_bnds[{len(t)}][2]"
        )
        bounds = []
        for i in range(len(t)):
            label, lo, hi = lines[start + 1 + i].split(",")
            assert label == f"[{i}]"
            bounds.append([float(lo), float(hi)])
        offsets = np.asarray(bounds) - t[:, None]
        assert np.array_equal(offsets, np.tile([-1800.0, 1800.0], (len(t), 1)))
        checks += len(t) * 2
        bounds_result[product] = {
            "hours": len(t),
            "bound_offsets_seconds": [-1800, 1800],
            "depth_bounds_m": depth.tolist(),
        }
    historical = json.loads(
        (r / "initial/historical-metadata/receipt.json").read_text()
    )
    metadata = []
    for i, row in enumerate(historical):
        raw = gzip.decompress(
            (r / "initial/historical-metadata" / f"record-{i:02}.das.gz").read_bytes()
        )
        assert len(raw) == row["bytes"] and digest(raw) == row["sha256"]
        text = raw.decode()
        block = re.search(r"processing_parameters\s*\{(.*?)\}", text, re.S).group(1)
        values = {
            key: float(re.search(r"\b" + key + r"\s+([^;]+);", block).group(1))
            for key in [
                "grid_search_radius",
                "max_radial_speed",
                "max_rtv_speed",
                "max_hdop",
                "min_radar_sites",
                "min_radials",
            ]
        }
        assert (
            values["max_radial_speed"] == values["max_rtv_speed"] == 100
            and values["max_hdop"] == 1.25
            and values["min_radar_sites"] == 2
            and values["min_radials"] == 3
        )
        assert values["grid_search_radius"] == (3.0 if "2km" in row["url"] else 0.75)
        checks += 8
        metadata.append(
            {
                "url": row["url"],
                "sha256": row["sha256"],
                "processing_parameters": values,
            }
        )
    result = {
        "success": True,
        "independent_decoder": "SciPy NetCDF direct arrays and separate ASCII/DAS parsing; no acquisition or production decoder imports.",
        "source_sha256": digest(Path(__file__).read_bytes()),
        "checks": checks,
        "normalized_sha256": digest(normalized.read_bytes()),
        "normalized_shape": shape,
        "hours": len(clock),
        "finite_vectors": finite,
        "corrected_chunks": len(chunks),
        "max_native_axis_difference_degrees": max_coordinate_error,
        "initial_failed_geometry": failed,
        "time_bounds": bounds_result,
        "historical_metadata": metadata,
        "limits": "Verifies retained normalization, geometry rejection, clocks and selected historical metadata only. No model comparison, radial reconstruction, or inference that every vector obeys a strict magnitude cap.",
    }
    a.output.write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps(
            {
                k: result[k]
                for k in [
                    "success",
                    "checks",
                    "hours",
                    "finite_vectors",
                    "corrected_chunks",
                    "max_native_axis_difference_degrees",
                ]
            }
        )
    )


if __name__ == "__main__":
    main()
