"""Regression tests and reproducible receipt for the original score guard."""

import hashlib
from pathlib import Path

import numpy as np

from archive_shelf import LEVELS, SITES
from shelf_scores import evaluate_panel


def test_available_pairs_only():
    y = np.ones((5, 336, len(SITES)))
    predictions = {"control": y * 2, "weighted": y * 1.1, "published": y * 3}
    q = evaluate_panel(y, predictions, LEVELS, daily=False)
    assert "weighted_vs_published" in q["decisions"]
    assert "weighted_vs_hold" not in q["decisions"]


def test_existing_results_unchanged():
    saved = {}
    for line in Path("pre-repair.sha256").read_text().splitlines():
        digest, name = line.split()
        saved[name] = digest
    for name, digest in saved.items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == digest


def test_first_lock():
    for line in Path("locked.sha256").read_text().splitlines():
        digest, name = line.split()
        data = Path(name).read_bytes()
        if name == "shelf_scores.py":
            old = b'if ref != "control" and "weighted" in trial:'
            new = b'if ref in trial and ref != "control" and "weighted" in trial:'
            assert data.count(new) == 1
            data = data.replace(new, old)
        assert hashlib.sha256(data).hexdigest() == digest
