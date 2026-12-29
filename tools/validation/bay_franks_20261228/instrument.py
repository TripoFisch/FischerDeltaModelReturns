"""Build an isolated transport copy with per-opening donor and inventory hooks."""

import hashlib
import shutil
import sys
from pathlib import Path

GROUPED = "307aa86aa963dfdca94cbc7f101d85ed1b8de300b58d5400db4d67fd42860699"


def instrument(folder, dest):
    src = Path(folder) / "fdmr_plugins"
    target = Path(dest) / "fdmr_plugins"
    path = Path("transport/__init__.py")
    assert hashlib.sha256((src / path).read_bytes()).hexdigest() == GROUPED
    shutil.copytree(src, target)
    code = (src / path).read_text()
    # Same opening concentration on both sides of the transfer. The parent
    # pool continues to carry the aggregate mass for external accounting.
    edits = [
        (
            "ext = ext + np.bincount(net.open_node, o_node * self.cp[net.open_pool],",
            """donor = self.cp[net.open_pool]
                if hasattr(self, "partition"):
                    assert not self.variance
                    self.partition.supply(donor, self.cp)
                ext = ext + np.bincount(net.open_node, o_node * donor,""",
        ),
        (
            "o_pool * self.cn[net.open_node] - o_node * self.cp[net.open_pool],",
            "o_pool * self.cn[net.open_node] - o_node * donor,",
        ),
        (
            "self.cp = mp / vp_b",
            """if hasattr(self, "partition"):
                    self.partition.advance(h, k, s, of, self.cn, donor, p_in, p_load, p_out, vp_a, vp_b, mp)
                self.cp = mp / vp_b""",
        ),
    ]
    for before, after in edits:
        assert code.count(before) == 1
        code = code.replace(before, after)
    (target / path).write_text(code)


if __name__ == "__main__":
    instrument(*sys.argv[1:])
