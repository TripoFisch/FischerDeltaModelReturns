"""Compare delayed return scheduling with independently clocked native tracers."""

from difflib import unified_diff
from math import hypot
from pathlib import Path

from backdate import modify
from mouth_grid import LAB, ROOT, digest, freeze, read, save
from scratch import command, rewrite, sandbox

FILES = ("crates/fdmr-compute/src/region.rs", "crates/fdmr-compute/src/mesh/mod.rs")
ATTACH = Path("backward.patch.txt")


def attachment(tmp):
    pieces = []
    for file in FILES:
        left = (ROOT / file).read_text().splitlines(keepends=True)
        right = (tmp / file).read_text().splitlines(keepends=True)
        pieces.extend(
            unified_diff(left, right, fromfile="a/" + file, tofile="b/" + file)
        )
    text = "".join(pieces)
    assert text.count("--- a/") == text.count("+++ b/") == 2
    if ATTACH.is_file():
        assert ATTACH.read_text() == text
    else:
        with ATTACH.open("x") as stream:
            stream.write(text)
    return digest(ATTACH)


def run(label):
    candidate = label == "patched"
    with sandbox("fn main(){}") as tmp:
        if candidate:
            assert modify(tmp) == read("backdate")["source"]
            attachment(tmp)
        mesh = tmp / FILES[1]
        driver = Path("history.inc").read_text()
        if not candidate:
            driver = rewrite(driver, ".take_back_from_network(", ".take_parcel(", 2)
        old = "    fn tracer(u: f32, v: f32, k: f64) -> MeshTracer {"
        mesh.write_text(rewrite(mesh.read_text(), old, driver + "\n" + old))
        out = command(
            tmp,
            [
                "test",
                "--package",
                "fdmr-compute",
                "--lib",
                "history_probe",
                "--",
                "--nocapture",
                "--test-threads=1",
            ],
        )
        assert "1 passed; 0 failed;" in out
    data = {}
    lines = []
    for s in out.splitlines():
        if "TRACE " not in s:
            continue
        row = s.split("TRACE ")[-1]
        lines.append(row)
        mode, *vals = row.split()
        data.setdefault(mode, []).append([float(x) for x in vals])
    private = LAB / ("history-" + label + ".tsv")
    if private.is_file():
        assert private.read_text().splitlines() == lines
    else:
        with private.open("x") as f:
            f.write("\n".join(lines) + "\n")
    return data, digest(private)


def score(data):
    audit = {}
    for mode in ("coarse", "short", "same", "offset", "loop"):
        rows = data[mode]
        same = rows == data["again-" + mode]
        detail = {
            "rows": len(rows),
            "repeat_unchanged": same,
            "zero_at_entry": 0,
            "zero_displaced": 0,
            "wrong_phase": 0,
            "wrong_tag": 0,
            "mass_error": 0.0,
            "max_m": 0.0,
            "failed_millimetre": 0,
            "different": 0,
        }
        reference = data.get("actual-" + mode)
        if reference:
            assert len(reference) == len(rows)
        if mode == "loop":
            detail.update(loop=rows, reference=reference, wrong_ledger=0)
        entries = {
            "coarse": [
                900.0,
                842.5,
                780.0,
                693.25,
                600.0,
                600.0,
                523.125,
                300.0,
                300.0,
                217.75,
                0.0,
            ],
            "same": [600.0] * 3,
            "offset": [720.0, 660.0, 600.0],
        }
        entries["short"] = entries["coarse"]

        def primitive(t):
            return -0.125 * t + t * t / 7200

        for i, row in enumerate(rows):
            t, j, tag, x, y, phase, mass = row[:7]
            if reference:
                target = reference[i]
                assert target[0] == t
                _, _, correct, a, b, p, total = target[:7]
                if mode == "loop":
                    detail["wrong_ledger"] += int(target[8:] != row[8:])
                    assert target[1] == 1 and correct == 41 and total == 1
            else:
                dates = entries[mode]
                actual_t = dates[int(j)]
                a = 500.0 - (primitive(actual_t) - primitive(min(t, actual_t)))
                b = 92.0
                correct = j + 1
                p = -1.0
                # Each batch is recorded on both ends. A new arrival at a repeated
                # clock belongs to the new batch, without changing prior parcels.
                width = 2 if mode == "coarse" else 21
                total = 5.0 if i < 5 * width else (8.0 if i < 13 * width else 11.0)
            if mode != "loop" and t == entries[mode][int(j)]:
                detail["zero_at_entry"] += 1
                detail["zero_displaced"] += int((x, y) != (500.0, 92.0))
            detail["wrong_phase"] += int(p != phase)
            detail["wrong_tag"] += int(correct != tag)
            detail["mass_error"] = max(detail["mass_error"], abs(total - mass))
            error = hypot(x - a, y - b)
            detail["max_m"] = max(detail["max_m"], error)
            detail["different"] += int(error != 0.0)
            detail["failed_millimetre"] += int(error > 0.001)
        assert (
            len(rows)
            == {"coarse": 48, "short": 504, "same": 9, "offset": 9, "loop": 13}[mode]
        )
        audit[mode] = detail
    return audit


def main():
    frozen = freeze("history")
    summary = {"identity": frozen}
    for label in ("original", "patched"):
        data, trace = run(label)
        tests = score(data)
        summary[label] = {"tsv": trace, "tests": tests}
        for mode, row in tests.items():
            print(
                label,
                mode,
                row["max_m"],
                row["different"],
                row["wrong_phase"],
                row["wrong_tag"],
                row["mass_error"],
                row["zero_displaced"],
                flush=True,
            )
    summary["attachment"] = digest(ATTACH)
    save("history", summary)


if __name__ == "__main__":
    main()
