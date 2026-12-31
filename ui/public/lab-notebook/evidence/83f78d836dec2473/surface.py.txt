"""Read only the first issued forcing. Supply the previously used C30 solar scenario."""

import datetime as dt
import hashlib

import h5py
import numpy as np
from acquire import FIRST, SUPPORT, ensure, name, read
from fdmr_plugins.temperature import WATER_RHO_CP

FIRST_DIGEST = "6a40bac35ac68ae40c54b6f21bc18f9d3eb2b8d73be1fbc6dda82e0fea4edcc9"
LABELS = {
    "net_heat_flux": b"Surface Net Heat Flux",
    "sensible_heat_flux": b"Sensible Heat Flux",
    "latent_heat_flux": b"Latent Heat Flux",
    "long_wave": b"Long Wave Radiation",
    "short_wave": b"Short Wave Radiation",
}


def solar(time, lat, lon):
    """Vectorized C30 shortwave hypothesis at fixed cloud fraction 0.22."""
    now = dt.datetime.fromtimestamp(time, dt.UTC)
    day = now.timetuple().tm_yday
    solar_hour = (now.hour + now.minute / 60.0 + lon / 15.0) % 24.0
    decl = np.deg2rad(23.44 * np.sin(2 * np.pi * (284.0 + day) / 365.25))
    angle = np.deg2rad(15.0 * (solar_hour - 12.0))
    latitude = np.deg2rad(lat)
    sine = np.sin(latitude) * np.sin(decl) + np.cos(latitude) * np.cos(decl) * np.cos(angle)
    radiation = 1361.0 * np.maximum(sine, 0.0) * (0.76 ** (1.0 / np.maximum(sine, 0.08)))
    return (1.0 - 0.06) * (1.0 - 0.65 * 0.22**2) * radiation


def describe(v, area):
    return {
        "minimum": float(v.min()),
        "maximum": float(v.max()),
        "area_mean": float(np.average(v, weights=area)),
        "area_rms": float(np.sqrt(np.average(v * v, weights=area))),
    }


def read_flux(p):
    ensure(WATER_RHO_CP == 4186000.0, "changed volumetric heat capacity")
    raw, n = read(p.a.raw, FIRST)
    ensure(n == 0 and hashlib.sha256(raw).hexdigest() == FIRST_DIGEST, "wrong archived forcing")
    records = {}
    chunks = {}
    with h5py.File(p.a.raw / name(FIRST)) as source:
        for key, label in LABELS.items():
            item = source[key]
            ensure(
                item.attrs["units"] == b"W m-2"
                and item.attrs["location"] == b"node"
                and item.attrs["long_name"] == label
                and item.shape == (1, 54120),
                "wrong heat field",
            )
            ensure(item.id.get_num_chunks() == 1, "unexpected forecast layout")
            chunk = item.id.get_chunk_info(0)
            chunks[key] = (int(chunk.byte_offset), int(chunk.byte_offset + chunk.size))
            records[key] = item[0].astype(float)
        exact = source["Times"][0].tobytes().decode("ascii")
        measured = dt.datetime.fromisoformat(exact).replace(tzinfo=dt.UTC).timestamp()
        elapsed = measured - dt.datetime(2013, 1, 1, tzinfo=dt.UTC).timestamp()
        clock_error = float(source["time"][0]) - elapsed
        ensure(measured == p.times[0] and abs(clock_error) < 1e-6, "wrong forecast clock")
    x = p.env.t.dual_area
    area = p.g.area
    ensure(np.allclose(p.g.G @ x, area, rtol=1e-12, atol=1e-6), "weight changed")
    for a in records.values():
        ensure(np.isfinite(a).all() and np.max(abs(a)) < 5000.0, "unsupported flux values")
    later = {}
    for k in SUPPORT[1:]:
        ranges = []
        for wet in (False, True):
            data, offset = read(p.a.raw, k, wet)
            stop = offset + len(data)
            ranges.append([offset, stop])
            for left, right in chunks.values():
                ensure(stop <= left or offset >= right, "unexpected later energy fields")
        later[str(k)] = ranges
    q = records["net_heat_flux"]
    s = records["short_wave"]
    dry = records["sensible_heat_flux"] + records["latent_heat_flux"] + records["long_wave"]
    components = {}
    for sign in (-1, 1):
        for light in (-1, 0, 1):
            components[f"dry_{sign}_sun_{light}"] = describe(q - sign * dry - light * s, x)
    mapped = {key: (p.g.G @ (value * x)) / area for key, value in records.items()}
    base = mapped["net_heat_flux"]
    incoming = mapped["short_wave"]
    ensure(np.max(abs(incoming)) < 1.0e-3, "nonzero archived shortwave at start")
    times = p.times[0] + 1800.0 * np.arange(25)
    solar_field = np.stack([solar(t, p.env.data.mesh.lat, p.env.data.mesh.lon) for t in times])
    ensure(
        solar_field.shape == (25, len(area)) and np.max(solar_field[0]) == 0.0,
        "unexpected solar field",
    )
    summary = {
        "text_time": exact,
        "numeric_clock_difference_s": clock_error,
        "source": FIRST_DIGEST,
        "capacity": WATER_RHO_CP,
        "start": int(p.times[0]),
        "chunks": chunks,
        "later_ranges": later,
        "components": components,
        "fields": {k: describe(v, x) for k, v in records.items()},
        "regions": {
            k: {
                "initial": describe(base[m], area[m]),
                "sunlight": [float(np.average(row[m], weights=area[m])) for row in solar_field],
            }
            for k, m in p.sites.items()
            if m.any()
        },
    }
    return base, solar_field, summary


if __name__ == "__main__":
    from audit import save
    from march_inputs import parser, prepare

    opts = parser().parse_args()
    a, b, metadata = read_flux(prepare(opts))
    save(opts.out, metadata)
