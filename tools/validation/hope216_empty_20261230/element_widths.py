"""Compare empty schemas with actual rows for each element alone and together."""

from pathlib import Path
import sys
from collections import Counter

from candidate import baseline, wrapper, revised, ACTUAL, ROOT, AFTER
from contract import HERE, save, sha, test_case as exercise, fixture

# Expected columns independent of the candidate: one prescribed link flow
# and volume, two pool flows plus level and volume, two breach flows and volume.
EXPECTED = {"link": 2, "pool": 4, "block": 3, "combined": 9}


def network(mod, name, n):
    base = "channel" if name == "combined" else "stage"
    net, r, _ = fixture(mod, base, n)
    initial = r.initial[2]
    if name == "link":
        net.nodes = 2
        net.node_ids.append(1)
        r.initial[0].append(0.0)
        r.stage.append((1, [0.01] * n))
    downstream = net.nodes - 1
    if name in ("combined", "pool"):
        openings = [(0, 0.0, 0.0, 0, []), (downstream, 0.0, 0.0, 1, [])]
        net.pools.append((([0.0, 1.0], [1.0e6, 1.0e6]), openings, -1))
        net.pool_names.append("pair")
        r.params.extend([(0, 0, [80.0] * n), (0, 1, [20.0] * n)])
        initial.append([0.0, 0.0, 0.0])
    if name in ("link", "combined"):
        net.links.append((0, 1))
        net.gate_names.append("one")
        r.params.append((len(initial), 0, [2.0] * n))
        initial.append([0.0])
    if name in ("block", "combined"):
        # Five physical faces attached to two links. One transfer
        # unknown per breach, not per face or initial-state entry.
        breaches = [
            (0, [(0, 0), (4, 0), (8, 0)], []),
            (downstream, [(7, 1), (11, 1)], []),
        ]
        net.flooded.append(
            (4, 4, 100.0, [-2.0] * 16, [0.025] * 16, breaches, (-1, -1), ([], [], []))
        )
        net.flooded_names.append("five faces")
        initial.append([0.0])
    return net, r, EXPECTED[name]


def run(path, source_file):
    assert __debug__ and path.is_dir() and not path.is_relative_to(ROOT)
    saved = sha(ACTUAL)
    source = baseline(source_file)
    current = wrapper(path, "tested_before", source)
    proposed = wrapper(path, "tested_after", revised(source))
    assert sha(path / "tested_after.py") == AFTER
    rows = {}
    for name, width in EXPECTED.items():
        group = []
        for n, every in [(29, 1), (29, 12), (29, 29), (29, 30), (0, 1)]:
            for points in (False, True):
                before = exercise(current, name, n, every, points, network)
                after = exercise(proposed, name, n, every, points, network)
                assert before["native"] == after["native"]
                assert before["shape"] == after["shape"]
                assert after["shape"][-1] == [n // every, width]
                if before["status"] != "exception":
                    assert before == after
                if after["status"] == "restricted":
                    assert points and name in ("block", "combined") and every != 1
                else:
                    assert after["status"] == "pass"
                group.append(
                    dict(
                        steps=n,
                        every=every,
                        points=points,
                        stage_flow_element_shapes=after["shape"],
                        current=before["status"],
                        candidate=after["status"],
                        native_value_digest=before["native"],
                        candidate_array_digest=after.get("values"),
                    )
                )
        live_widths = {
            x["stage_flow_element_shapes"][2][1]
            for x in group
            if x["steps"] and x["every"] <= x["steps"] and x["candidate"] == "pass"
        }
        no_output = {
            x["stage_flow_element_shapes"][2][1]
            for x in group
            if x["every"] > x["steps"] and x["candidate"] == "pass"
        }
        assert live_widths == no_output == {width}
        rows[name] = group
        print(
            name,
            width,
            *[Counter(x[key] for x in group) for key in ("current", "candidate")],
        )
    assert sha(ACTUAL) == saved
    save(
        dict(
            widths=EXPECTED,
            cases=rows,
            breaches=2,
            faces=5,
            pool_openings=2,
            link_count=1,
            source=AFTER,
        ),
        HERE / "widths.json",
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), Path(sys.argv[2]) if len(sys.argv) > 2 else ACTUAL)
