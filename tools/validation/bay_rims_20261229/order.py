"""Initialize the archived work paths before importing the scoring module."""

from importlib import import_module
from pathlib import Path


def start():
    archived = import_module("history")
    root = archived.WORK
    assert root.name == "rims" and root != archived.PREVIOUS
    assert not list(root.glob("observed-*.npz"))
    assert not list(Path().glob("levels-*.json"))
    assert not list(Path().glob("vector-*.json"))
    assert not Path("formal.json").exists()
    marks = archived.frozen("order")
    scorer = import_module("rims_score")
    assert scorer.WORK == root
    assert scorer.meter.STORE == archived.PREVIOUS
    scorer.main()
    archived.save(
        "order",
        {
            "identity": marks,
            "scores": archived.digest(Path("formal.json")),
            "observations": len(list(root.glob("observed-*.npz"))),
            "failure": "rims_score.py line 9, history.py line 28. State path assertion blocked all comparisons before scoring.",
            "entry": "Import protected history first and invoke frozen rims_score.main().",
        },
    )


if __name__ == "__main__":
    start()
