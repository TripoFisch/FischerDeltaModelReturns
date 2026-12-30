"""Check the survey priorities from the archived response summaries."""

import json
import sys
from pathlib import Path
from statistics import median


def check(p):
    data = json.loads(p.read_bytes())
    print(
        "Channels, numbered, maximum direct check error",
        data["n"],
        data["ranked"],
        data["direct"],
    )
    assert data["n"] == 553 and data["direct"] < 1e-8
    print("Flow sites per start", data["sites"])
    print(
        "Reach, direction, three-start median, four-start median, minimum, worst neighbor, priority"
    )
    for tag, rows in data["families"].items():
        print(tag)
        assert len(rows) == 6
        prior = 1e9
        for k, r in enumerate(rows):
            a, b = r["turner"][:3], r["turner"][3:]
            worst = min(min(row.values()) for row in r["other"])
            assert len(b) == 4 and len(a) == 3 and min(a) > 0
            if k < 5:
                assert median(a) <= prior
            else:
                print("Best local")
            prior = median(a)
            assert worst == r["worst"] and r["qualifies"] == (
                min(b) > 0 and worst >= -0.1
            )
            print(
                r["code"],
                r["direction"],
                *(round(v, 5) for v in (median(a), median(b), min(b), worst)),
                r["qualifies"],
            )


if __name__ == "__main__":
    check(
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).with_name("leverage.json")
    )
