"""Cold-current stress on the independently added path, with unchanged stages."""

import circuit
import sys


def test(c, arm):
    if arm == "vanish":
        circuit.TESTS[arm] = (0.0004, 2250.0)
        circuit.run(c, arm)
        return
    assert arm in ("stilltiny", "stillwater")
    circuit.TESTS[arm] = circuit.TESTS["tiny" if arm == "stilltiny" else "sidewater"]
    f = circuit.adapted(
        circuit.run,
        "h.initial[1].append(([z0, z[1]], (np.asarray(q) * fraction).tolist()))",
        "h.initial[1].append(([z0, z[1]], [0.0,0.0]))",
    )
    f(c, arm)


if __name__ == "__main__":
    test(*sys.argv[1:])
