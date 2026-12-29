"""Render and verify two equivalent diffs on temporary clones of the source files."""

import subprocess
from difflib import unified_diff
from pathlib import Path

from backdate import modify
from history import FILES, attachment
from mouth_grid import ROOT, digest, read
from scratch import sandbox

SHORT = Path("entry-time.patch.txt")


def main():
    with sandbox("fn main(){}") as tmp:
        post = modify(tmp)
        assert post == read("backdate")["source"]
        assert attachment(tmp) == read("history")["attachment"]
        rows = []
        for name in FILES:
            a = (ROOT / name).read_text().splitlines(keepends=True)
            b = (tmp / name).read_text().splitlines(keepends=True)
            rows.extend(
                unified_diff(a, b, fromfile="a/" + name, tofile="b/" + name, n=2)
            )
        assert all(row.endswith("\n") and not row.endswith(" \n") for row in rows)
        text = "".join(rows)
        if SHORT.is_file():
            assert SHORT.read_text() == text
        else:
            with SHORT.open("x") as target:
                target.write(text)
    for path in ("backward.patch.txt", SHORT):
        with sandbox("fn main(){}") as tmp:
            subprocess.run(
                ["patch", "--batch", "--fuzz=0", "-p1"],
                cwd=tmp,
                check=True,
                input=Path(path).read_bytes(),
            )
            assert digest(tmp / FILES[0]) == post["region"]
            assert digest(tmp / FILES[1]) == post["mesh"]
        print(path, digest(path), "verified both postimages")


if __name__ == "__main__":
    main()
