"""Compare every input table to its frozen pre-correction counterpart at this revision."""

import copy
import hashlib
import tomllib

import numpy as np
from fdmr_runner.network_run import salinity_from_chloride
from fdmr_plugins.open_network.salt import fixed_chloride

from salt_audit import HERE, ROOT, THREE, probe, read, save, original, inspect


def verify():
    records = original()
    assert inspect(records, read(HERE / "issued.json")) == read(HERE / "audit.json")
    result = {}
    for slug, info in records["regions"].items():
        if info["kind"] == "separate":
            result[slug] = dict(kind="separate")
            continue
        raw = (ROOT / "regions" / slug / "tidal.toml").read_bytes().replace(b"\r\n", b"\n")
        sha = hashlib.sha256(raw).hexdigest()
        salt = tomllib.loads(raw.decode()).get("salt")
        control = info["fixed_or_observed"]
        if slug not in THREE:
            assert salt == control
            assert sha == info["sha256"], (slug, sha, info["sha256"])
            result[slug] = dict(kind="unchanged", sha256=sha)
            continue
        expected = copy.deepcopy(control)
        expected["publish_salinity_f32"] = True
        rows = {}
        for key in ("boundary", "rivers"):
            for inlet, source in expected[key].items():
                target = source.pop("value")
                source["salinity_psu"] = target
                assert source == salt[key][inlet]
                ocean, river, initial = probe(source, source)
                errors = [np.max(np.abs(salinity_from_chloride(c) - target)) for c in (ocean, river, initial)]
                assert max(errors) <= 1.0e-10
                chloride = fixed_chloride(source)
                assert all(np.all(c == chloride) for c in (ocean, river, initial))
                rows[inlet] = dict(
                    role=key, assumed_psu=target, chloride_mg_l=chloride, maximum_error=float(max(errors))
                )
        assert salt == expected
        result[slug] = dict(kind="explicit", sha256=sha, sources=rows)

    # Feed different observed chloride values through both arrays and initial channel water.
    def observed(source, site, q, t0, t1):
        assert source == "rws" and site == "fixture" and q == "chloride"
        return [(0, 200.0), (300, 500.0)]

    station = dict(source="rws", site="fixture")
    ocean, river, initial = probe(station, station, observed)
    assert np.all(initial == 200.0) and np.array_equal(ocean, [200.0, 500.0]) and np.array_equal(ocean, river)
    return dict(
        regions=result,
        measured_fixture_mg_l=ocean.tolist(),
        reference_psu=float(salinity_from_chloride(19374)),
    )


if __name__ == "__main__":
    results = verify()
    save(HERE / "conversion.json", results)
    print({k: len(r.get("sources", {})) for k, r in results["regions"].items()})
