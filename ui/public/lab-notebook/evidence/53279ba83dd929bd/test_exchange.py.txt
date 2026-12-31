"""Small geometry, balance and chronology tests. Optional archive replay in memory."""
import gzip
import json
from pathlib import Path
import sys
import time

import numpy as np

from grid import check, clock, cycle, section, stations, wet_weights
from prism import integrate
from transport import advance, exchange, lunar, simulate


def test_waterline():
    depth = np.array([[[1., -1., -1.], [-1., 1., 1.], [0., 1., 2.], [2., 2., 2.],
                       [1., 0., -1.], [-1., 0., 0.]]])
    weight = wet_weights(depth, np.ones(6))
    np.testing.assert_allclose(weight.sum(axis=-1), [[1/12, 5/12, 1., 2., 1/6, 0.]])
    np.testing.assert_allclose(weight[0, 3], [2/3]*3)
    np.testing.assert_allclose(weight[0, 0], [1/16, 1/96, 1/96])
    np.testing.assert_allclose(wet_weights(-depth, np.ones(6))-weight,
                               -(depth.sum(axis=-1, keepdims=True)+depth)/12, atol=1.e-12)
    heights = np.array([[[1., -1.], [2., 2.], [-2., -1.]]])
    speed = np.array([[[1., -1.], [-1., 1.], [1., 1.]]])
    area, flow = section(heights, speed, np.ones(3))
    np.testing.assert_allclose(area.sum(axis=-1), [[.25, 2., 0.]])
    np.testing.assert_allclose(flow, [[[1/6, 0.], [.5, .5], [0., 0.]]])
    np.testing.assert_allclose(area[0, 0], [5/24, 1/24])


def test_projection():
    levels = np.array([[10., 20.], [12., 18.], [10., 20.]])
    section_area = np.array([[1., 0., 1.]]*3)
    flows = np.ones((3, 3, 2))
    flows[:, 1] = 0
    a, b, _ = exchange(levels, section_area, flows)
    assert np.max(np.abs(a[:, :, 1])) == np.max(np.abs(b[:, :, 1])) == 0
    initial = np.array([[7., 25.], [7., 25.]])
    result, audit = advance(initial, levels, a, b, np.tile(initial, (2, 1, 1)))
    np.testing.assert_allclose(result, np.tile(initial, (2, 3, 1, 1)))
    assert audit["content_error"] < 1.e-12
    for net in (True, False):
        output, _ = integrate(initial, levels, a[:, 2], b[:, 2], np.tile(initial, (2, 1, 1)), net)
        np.testing.assert_allclose(output, np.tile(initial, (2, 1, 1)))
    varying = np.array([[11., 1.], [23., 31.]])
    mixture, _ = advance(varying, levels, a, b, np.tile(initial, (2, 1, 1)))
    assert np.min(mixture[:, :, :, 0]) >= 7 and np.max(mixture[:, :, :, 0]) <= 23
    assert np.min(mixture[:, :, :, 1]) >= 1 and np.max(mixture[:, :, :, 1]) <= 31


def test_reversible_order():
    # Two deposits, with different concentrations, then return only the newer one.
    levels = np.array([[10., 20.], [11., 20.], [12., 20.], [11., 20.], [10., 20.]])
    incoming, outgoing = np.zeros((4, 3)), np.zeros((4, 3))
    incoming[:2, 1], outgoing[2:, 1] = 1., 1.
    donor = np.zeros((4, 2, 1))
    donor[:, 0, 0] = [10., 20., 30., 40.]
    record, audit = integrate(np.zeros((2, 1)), levels, incoming, outgoing, donor)
    np.testing.assert_allclose(record[:, 0, 0], [10/11, 30/12, 10/11, 0.])
    assert audit["return_m3"] == 2.


def test_clocks():
    x = np.arange(26.)
    expected = lunar(x, np.arange(0, 70))
    assert expected[0] == 25 and expected.min() >= 0. and expected.max() <= 25.
    np.testing.assert_array_equal(lunar(np.r_[1.e9, x], np.arange(70)), expected)
    try:
        simulate({}, 1, {"temperature":np.zeros(2)})
    except ValueError as exc:
        assert "unexpected forcing" in str(exc)
    else:
        raise AssertionError("future tracer accepted")


def compare(rows, path):
    count = 0
    with gzip.open(path) as file:
        for row, original in zip(rows, file, strict=True):
            current = (json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False)
                       +"\n").encode()
            check(current == original, "prediction replay differs")
            count += 1
    return count


def full_replay(root, dest):
    import forward
    import prism
    import response
    import returns
    import seal
    import supply
    import verification
    import volume

    reach, meta, _ = cycle(root)
    links = stations(root, clock(meta["cycle"]))
    patches = list(seal.support(reach, links))
    for name, method in (("issued", seal.native_run), ("history", seal.archive_run)):
        audit = json.loads((dest/(name+".json")).read_bytes())
        compare(method(root, reach, patches, audit), dest/(name+".jsonl.gz"))
    compare(supply.replays(root, reach, links, {}), dest/"supply.jsonl.gz")
    compare(prism.simulations(root, reach, links, {}), dest/"prism.jsonl.gz")
    for name, module in (("verification", verification), ("response", response), ("return", returns)):
        observed = json.loads(json.dumps(module.verify(root, dest), allow_nan=False))
        check(observed == json.loads((dest/(name+".json")).read_bytes()), "score drift "+name)
    inferred = json.loads(json.dumps(volume.analysis(root, dest), allow_nan=False))
    check(inferred == json.loads((dest/"volume.json").read_bytes()), "volume proxy")
    receipt = json.loads((dest/"issued.json").read_bytes())
    if clock(receipt["sealed"]) < time.time():
        pending = forward.actual(root, dest, clock(receipt["sealed"]))
        assert not pending["elapsed"]
        for k in ("prospective", "prospective_corrected"):
            for row in pending[k]["5000"].values():
                assert not any(stat["all"]["n"] for stat in row.values())
    print("All four forecast files and four result sets reproduced in memory.")


if __name__ == "__main__":
    test_waterline()
    test_projection()
    test_reversible_order()
    test_clocks()
    print("Geometry, projected flow, fast exchange, return order and forcing controls passed.")
    if len(sys.argv) > 1:
        full_replay(*map(Path, sys.argv[1:3]))
