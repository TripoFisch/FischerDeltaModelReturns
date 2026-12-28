"""Build a separate research copy of the pinned transport limiter."""

import hashlib
import shutil
from pathlib import Path


def prepare(source, folder):
    src = Path(source) / "fdmr_plugins"
    path = src / "transport/__init__.py"
    ref = "4abd878fb7a6e1b789871e5d3f2b070411465e15eb21e019152e184ee2f75cff"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == ref
    out = Path(folder) / "fdmr_plugins"
    shutil.copytree(src, out)
    data = path.read_text()
    before = "alone = out & (q_into_node >= (1.0 - 1e-9) * w_in_all[end_node])"
    after = """donors = getattr(net, "parent_ports", None)
                supplied = q_into_node if donors is None else np.bincount(
                    donors, np.maximum(0., q_into_node), len(end_node))[donors]
                alone = out & (supplied >= (1.0 - 1e-9) * w_in_all[end_node])"""
    assert data.count(before) == 1
    (out / "transport/__init__.py").write_text(data.replace(before, after))


if __name__ == "__main__":
    import sys

    prepare(*sys.argv[1:])
