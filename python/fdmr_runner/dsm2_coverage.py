"""Read-only native and published record extents for new Delta products (#267).

Only HDF5 shapes/attributes and FDF headers/descriptors are read. Finite values,
provider horizons and prospective availability are deliberately not inferred.
"""

from pathlib import Path
import struct

from .forecast_coverage import Axis, Window, assess


def field_header(path: Path, expected_reach: str) -> tuple[Axis, dict[str, str]]:
    """Bounded FDF v1 header reader; validate payload size without loading field values."""
    with path.open("rb") as stream:
        def read(n):
            value = stream.read(n)
            if len(value) != n:
                raise ValueError(f"truncated field header: {path.name}")
            return value

        def string():
            size = struct.unpack("<H", read(2))[0]
            if size > 4096:
                raise ValueError(f"oversized Delta field descriptor: {path.name}")
            return read(size).decode("utf-8")

        if read(4) != b"FDF1" or struct.unpack("<HH", read(4))[0] != 1:
            raise ValueError(f"unsupported Delta field header: {path.name}")
        reach = string()
        dims, elements, layers, count, start, step, nfields = struct.unpack("<BIIIqIH", read(27))
        if reach != expected_reach or dims != 1 or elements < 1 or layers != 1 or nfields > 64:
            raise ValueError(f"inconsistent Delta field header: {path.name}")
        axis = Axis(start, step, count)
        fields, sizes = {}, []
        for _ in range(nfields):
            name, unit = string(), string()
            encoding, _, _ = struct.unpack("<Bdd", read(17))
            if name in fields or encoding not in (0, 1):
                raise ValueError(f"invalid Delta field descriptor: {path.name}")
            fields[name] = unit
            sizes.append(4 if encoding == 0 else 2)
        if path.stat().st_size != stream.tell() + elements * layers * count * sum(sizes):
            raise ValueError(f"inconsistent Delta field payload size: {path.name}")
        return axis, fields


def publication(window: Window, tidefile: Path, ec_file: Path | None, pub: Path, reach: str, days: list[str]) -> dict:
    """Assess required channel flow and EC; optional temperature/sediment do not substitute."""
    import h5py
    from fdmr_plugins.dsm2.fields import interval_s, tidefile_start

    native: dict[str, Axis | None] = {"flow": None, "ec": None}
    published: dict[str, list[Axis]] = {name: [] for name in native}
    errors = []
    for name, path, dataset in (("flow", tidefile, "hydro/data/channel flow"),
                                ("ec", ec_file, "output/channel avg concentration")):
        try:
            if path is None or not path.exists():
                continue
            with h5py.File(path, "r") as h:
                if name == "ec" and b"ec" not in [v.strip() for v in h["output/constituent_names"][:]]:
                    continue
                data = h[dataset]
                native[name] = Axis(tidefile_start(data.attrs["start_time"][0]),
                                    interval_s(data.attrs["interval"][0]), int(data.shape[0]))
        except (OSError, KeyError, ValueError, TypeError, IndexError) as exc:
            errors.append({"field": name, "source": path.name, "error": str(exc)[:200]})
    for day in days:
        for name, suffix, expected, required in (
                ("flow", ".fdf", reach, {"flow_up": "m3/s", "flow_down": "m3/s"}),
                ("ec", ".quality.fdf", f"{reach}:quality", {"ec": "uS/cm"})):
            path = pub / reach / f"{day}{suffix}"
            try:
                if not path.exists():
                    continue
                axis, descriptors = field_header(path, expected)
                if all(descriptors.get(k) == v for k, v in required.items()):
                    published[name].append(axis)
            except (OSError, ValueError) as exc:
                errors.append({"field": name, "source": path.name, "error": str(exc)[:200]})
    result = assess(window, native, published)
    result["native_files"] = {"flow": tidefile.name, "ec": ec_file.name if ec_file is not None else None}
    result["spatial_scope"] = "channel fields only; not reservoir or node fields"
    result["published_axis_basis"] = "written FDF headers; EC may contain padding outside its native axis"
    if errors:
        result["inspection_errors"] = errors
        result["record_extent_status"] = "unknown"
    return result
