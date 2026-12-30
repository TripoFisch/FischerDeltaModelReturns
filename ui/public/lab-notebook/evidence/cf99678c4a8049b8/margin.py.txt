"""Transfer the physical district extension to other dates at independently sampled stages."""

import numpy as np
import shapely
from scipy.ndimage import (
    binary_dilation,
    binary_erosion,
    generate_binary_structure,
    label,
)
from district import grid, landsat, clip
from compare import (
    ROOT,
    HERE,
    IDS,
    z,
    x,
    y,
    inside,
    pixel_area,
    load,
    report,
    back,
    tr,
    WEST,
    NORTH,
    sha,
    imagery,
)
from fields import geometry, inputs, read
from frame import level
from terrain import water
from observe216 import BOX, U, V

BOX_ALL = (630015, 4227015, 642015, 4237005)


def connect(ok, seed, n=1):
    assert ok.dtype == seed.dtype == bool and ok.shape == seed.shape
    labels, count = label(ok, structure=generate_binary_structure(2, n))
    seen = np.zeros(count + 1, bool)
    seen[labels[seed]] = True
    seen[0] = False
    wet = seen[labels]
    assert not np.any(wet & ~ok)
    return wet


def routes(ok, seed, terrain, n):
    kernel = generate_binary_structure(2, n)
    bank = connect(ok, seed, n)
    inner = connect(ok, binary_erosion(seed, structure=kernel), n)
    rim = binary_dilation(bank, kernel) & terrain
    beyond = binary_dilation(rim, kernel) & ok
    relaxed = connect(ok, beyond | bank, n)
    assert not np.any(inner & ~bank) and not np.any(bank & ~relaxed)
    return {
        "connected": bank,
        "interior": inner,
        "one_gap": relaxed,
        "unrestricted": ok,
    }


def tests():
    live = np.array([[1, 1, 0, 1, 1, 0, 1]], bool)
    seed = np.array([[1, 0, 0, 0, 0, 0, 0]], bool)
    r = routes(live, seed, np.ones_like(live), 1)
    assert r["connected"].sum() == 2 and r["one_gap"].sum() == 4
    r = routes(live, seed, live, 1)
    assert r["one_gap"].sum() == 2
    assert not connect(live, np.zeros_like(live)).any()
    d = np.eye(3, dtype=bool)
    assert connect(d, d & np.array([[1, 0, 0]], dtype=bool), 1).sum() == 1
    assert connect(d, d & np.array([[1, 0, 0]], dtype=bool), 2).sum() == 3


def survey_lookup(lon, lat):
    r = np.floor((38.27 - lat) / 0.0001).astype(int)
    c = np.floor((lon + 121.51) / 0.0001).astype(int)
    valid = (r >= 0) & (r < 800) & (c >= 0) & (c < 1000)
    return r.clip(0, 799), c.clip(0, 999), valid


def precision(poly):
    fine, pieces = load()
    assert pieces == read(HERE / "survey.json")["pieces"]
    seed = np.zeros(fine.shape, dtype=bool)
    for row in range(0, len(fine), 60):
        group = fine[row : row + 60]
        r, c = np.indices(group.shape)
        u = WEST + c + 0.5
        v = NORTH - r - 0.5 - row
        lon, lat = back.transform(u, v)
        a, b, good = survey_lookup(lon, lat)
        mask = clip(poly, u, v) & good & ~water[a, b]
        group[~mask] = 32767
        seed[row : row + 60] = np.isin(grid(lon, lat), IDS) & mask
    return fine, seed


def test_metrics(obs, pred, use):
    false = int(np.sum(~obs & pred & use))
    miss = int(np.sum(obs & ~pred & use))
    ok = int(np.sum(obs & pred & use))
    assert false + miss == int(np.sum(use & (pred != obs)))
    return dict(
        n=int(use.sum()),
        measured=ok + miss,
        matched=ok,
        false_wet=false,
        false_dry=miss,
        error=false + miss,
        iou=ok / (ok + miss + false) if ok + miss + false else None,
    )


def score(day, ref, known, trials, obs, base, hold):
    supported = known & ref
    good = int(supported.sum())
    row = dict(
        day=day,
        total=int(ref.sum()),
        valid=good,
        scored=bool(good * 2 >= ref.sum()),
        methods={},
    )
    if not row["scored"]:
        return row
    prior = hold[1]
    paired = supported & hold[0]
    row["persistence"] = test_metrics(obs, prior, paired)
    for name, pred in trials.items():
        row["methods"][name] = dict(
            full=test_metrics(obs, pred, supported),
            matched=test_metrics(obs, pred, paired),
        )
    return row


def run():
    tests()
    previous = read(HERE / "district.json")
    assert sha(ROOT / "county.geojson") == previous["source_sha256"]
    geo = read(ROOT / "county.geojson")["features"][0]["geometry"]
    district = shapely.geometry.shape(geo)
    poly = shapely.transform(district, tr.transform, interleaved=False)
    shapely.prepare(poly)
    u, v = np.meshgrid(
        np.arange(BOX_ALL[0] + 15, BOX_ALL[2], 30),
        np.arange(BOX_ALL[3] - 15, BOX_ALL[1], -30),
    )
    lon, lat = back.transform(u, v)
    model = np.isin(grid(lon, lat), IDS)
    outer = clip(poly, u, v) & ~model
    assert int(outer.sum()) == previous["regions"]["district_only"]["total"]
    a, b, good = survey_lookup(lon, lat)
    terrain = clip(district, x, y) & ~water

    def sample(field):
        return np.where(good, field[a, b], False)

    common = outer & sample(terrain)
    far = common & ~binary_dilation(model, np.ones((3, 3), bool))
    # One-metre terrain covers part of the district. Test this smaller subset separately.
    cols = (BOX[0] - BOX_ALL[0]) // 30
    rows = (BOX_ALL[3] - BOX[3]) // 30
    slices = np.s_[rows : rows + U.shape[0], cols : cols + U.shape[1]]
    assert np.array_equal(u[slices], U) and np.array_equal(v[slices], V)
    subset = np.zeros_like(common)
    subset[slices] = True
    subset &= common
    startx = BOX[0] - WEST
    starty = NORTH - BOX[3]
    terrain_window = np.s_[
        starty : starty + 30 * U.shape[0], startx : startx + 30 * U.shape[1]
    ]
    data, labels, _ = inputs()
    beds = geometry()[1][0]
    earlier = read(HERE.parent / "new_hope_events_20261230/baseline.json")
    rows = {obj["acquisition"][:10]: obj for obj in earlier["earlier"]}
    rows.update(data["photos"])
    before = ["1985-09-26", "1985-11-06"]
    dry = np.ones_like(common)
    clear = np.ones_like(common)
    for day in before:
        ok, w = landsat(day, rows[day], BOX_ALL)
        clear &= ok
        dry &= ~w
    fine, seed = precision(poly)
    out = dict(
        starting_pixels=dict(
            district_gap=int(outer.sum()),
            covered_ground=int(common.sum()),
            both_dry=int((common & clear & dry).sum()),
            away_from_grid=int(far.sum()),
            fine_covered=int(subset.sum()),
        ),
        days={},
        sensors={day: rows[day]["sha256"] for day in before},
    )
    hold = (dry & clear, np.zeros_like(dry))
    for day in (
        "1986-03-14",
        "1986-03-21",
        "1986-04-06",
        "1986-04-22",
        "1986-05-08",
        "1986-05-24",
    ):
        h = level(beds, labels[day][0])
        if day == "1986-03-21":
            assert abs(h - previous["stage_m"]) < 1e-12
        ok, obs = landsat(day, rows[day], BOX_ALL)
        # No target pixels outside the original model supply the level.
        inside_values = np.bincount(
            grid(lon[model], lat[model]),
            weights=(ok & obs)[model],
            minlength=len(imagery.BLOCK.bed),
        )[IDS]
        total = np.bincount(
            grid(lon[model], lat[model]), minlength=len(imagery.BLOCK.bed)
        )[IDS]
        clear_count = np.bincount(
            grid(lon[model], lat[model]),
            weights=ok[model],
            minlength=len(imagery.BLOCK.bed),
        )[IDS]
        assert np.array_equal(
            np.where(clear_count * 2 >= total, inside_values * 2 > clear_count, -1),
            labels[day][0],
        )
        known = ok & dry & clear
        trials = {"no_extension": np.zeros_like(obs)}
        added = {}
        for n in (1, 2):
            for name, f in routes(terrain & (z < h), inside, terrain, n).items():
                key = name + "_" + str(n * 4)
                trials[key] = sample(f)
                extra = (~np.isin(grid(x, y), IDS)) & f
                added[key] = dict(
                    area=float(extra.sum() * pixel_area),
                    storage=float((h - z[extra]).sum() * pixel_area),
                )
        curves = connect(fine < h * 100, seed)
        wet = curves[terrain_window].reshape(U.shape[0], 30, U.shape[1], 30)
        one_m = np.zeros_like(common)
        one_m[slices] = wet.sum(axis=(1, 3)) > 450
        added["fine_4"] = dict(
            area=int((curves & ~seed).sum()),
            storage=float((h - 0.01 * fine[curves & ~seed]).sum()),
        )
        result = {}
        for key, field, methods in [
            ("covered", common, trials),
            ("far", far, trials),
            ("fine_coverage", subset, dict(trials, fine_4=one_m)),
        ]:
            result[key] = score(day, field, known, methods, obs, model, hold)
        assert all(x["storage"] >= 0 for x in added.values())
        out["days"][day] = dict(
            level_m=h,
            storage=added,
            groups=result,
            other_wet=int((known & obs & outer & ~common).sum()),
            all_clear=int((known & outer).sum()),
        )
        out["sensors"][day] = rows[day]["sha256"]
        if int((known & common).sum()) * 2 >= int(common.sum()):
            hold = (known, obs)
    return out


if __name__ == "__main__":
    assert __debug__
    out = run()
    print(out["starting_pixels"])
    for day, r in out["days"].items():
        print(day, r["level_m"], r["storage"]["connected_4"])
        for key, d in r["groups"].items():
            print(
                key,
                d["valid"],
                d.get("persistence", {}).get("error"),
                [e["full"]["error"] for e in d["methods"].values()],
            )
    report(out, HERE / "gap.json")
