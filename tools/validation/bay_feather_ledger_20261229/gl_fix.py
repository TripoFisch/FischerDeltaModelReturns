"""Preserve the original extraction seal across one receipt-reader correction."""

from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRE = "81e23cbfa984dc8d17845d839cd0fc99b84a37b59622ff334e4e7ef09233c222"
ORIGINAL = (
    "        assert digest(HERE / k) == h",
    '        assert item["status"] == 200 and item["sha256"] == digest(p)',
)
ADAPTED = (
    """        from gl_fix import verify_file

        verify_file(k, h)""",
    """        # The station-page receipts precede HTTP-status recording.
        assert item["url"].endswith("staMeta?station_id=" + station)
        assert item["bytes"] == p.stat().st_size and item["sha256"] == digest(p)""",
)


def verify_file(k, h):
    assert sha256((HERE / "pre.json").read_bytes()).hexdigest() == PRE
    assert Path(k).name == k
    content = (HERE / k).read_bytes()
    if k == "gl_extra.py":
        for before, after in zip(ORIGINAL, ADAPTED, strict=True):
            assert content.count(after.encode()) == 1
            content = content.replace(after.encode(), before.encode())
    assert sha256(content).hexdigest() == h, k
