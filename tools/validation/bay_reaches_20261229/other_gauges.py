"""Freeze a cross-station test using registered channels and the archived geometry."""

import tomllib
from unittest.mock import patch

from flow_truth import TRANSFORM, Point, channels

import rotation as clock
from collect_meters import CONFIG, SITES
from mouth_seal import series
from response_fit import EXTRA, mask, proposals
from rotation import CASES, SCR, TR, digest, forecast, history, json, mt, np, save

OUT = SCR / "others"
OUT.mkdir(exist_ok=True)
CONTROL = mt.CHANNEL
REGISTER = {
    a["channel"]: str(a["site"])
    for a in tomllib.loads(CONFIG.read_text())["net_checks"]
    if a["source"] == "usgs"
}
assert len(REGISTER) == 11 and all(REGISTER[c] == site for c, site in CONTROL.items())


def registry(database):
    geo = channels()
    original = json.loads((TR / "public-flow.json").read_text())
    out = {}
    for ch, site in REGISTER.items():
        data, meta = database[site]
        assert len(meta["locations"]) == 1
        coord = meta["locations"][0]
        point = Point(TRANSFORM(*coord))
        s, line = geo[ch]
        frac = line.project(point) / line.length
        near = sorted((float(a.distance(point)), n) for n, (_, a) in geo.items())
        if ch in CONTROL:
            assert abs(original[str(ch)]["fraction"] - frac) < 1.0e-10
        out[ch] = dict(
            site=site,
            name=SITES[site],
            location=coord,
            channel=ch,
            up=s["up"],
            down=s["down"],
            axis=line.length,
            offset=line.distance(point),
            fraction=frac,
            closest=near[0][1],
            separation=near[1][0] - near[0][0],
            nearest=near[:3],
            prior=ch in CONTROL,
            count=len(data),
            flags=meta["flags"],
        )
    save("others-locations.json", out)
    return out


def create():
    database = dict(series(2026))
    loc = registry(database)
    original = json.loads((mt.HERE / "response-lock.json").read_text())
    records = {}
    controls = 0
    for case in CASES:
        st, _ = history(case)
        w, _, g, i, _, _, times = st[:7]
        mid = times[1:] - 150
        for ch, site in REGISTER.items():
            flow = w.flow[1:, g.channel_ids.index(ch)].astype(float)
            fraction = loc[ch]["fraction"]
            archive = database[site][0]
            tests = clock.scenarios() + [(k, 0, 0, 0, 1.0, False) for k in EXTRA]
            for pos, f in [
                ("axis", fraction),
                ("up", 0.0),
                ("down", 1.0),
                ("middle", 0.5),
            ]:
                # Compute the point from end fluxes in native up-to-down orientation.
                q = flow @ np.array([1.0 - f, f])
                for row in tests if pos == "axis" else tests[:1]:
                    test = row[0]
                    source = mask(archive, times[i], test) if test in EXTRA else archive
                    with patch.object(clock, "options", proposals):
                        item = forecast(row, mid, q, times, source, times[i], times[-1])
                    if item is None:
                        continue
                    t, z, info = item
                    hashes = {k: digest(v) for k, v in z.items()}
                    tag = f"{case}-{ch}-{test}"
                    if pos == "axis" and ch in CONTROL:
                        assert hashes == original[tag]["hash"]
                        controls += 1
                    # Holding means the last admissible report at the original
                    # issue. Keep unavailable baselines as missing values.
                    u = info["stop"] + np.arange(-287, 1) * 900
                    held = (
                        np.array([source.get(int(n), [np.nan])[0] for n in u]) * row[4]
                    )
                    if row[5]:
                        held[(np.arange(288) // 12) % 4 == 3] = np.nan
                    finite = held[np.isfinite(held)]
                    value = float(finite[-1]) if len(finite) else None
                    tag += "-" + pos
                    records[tag] = dict(**info, hash=hashes, held=value, site=site)
                    np.savez_compressed(OUT / f"{tag}.npz", time=t, **z)
        del st, w
        print(case, len(records), controls, flush=True)
    assert controls == len(original)
    save("others-seal.json", dict(controls=controls, records=records))


if __name__ == "__main__":
    create()
