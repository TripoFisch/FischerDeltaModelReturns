"""Reproduce the proposed change in a private scratch module only."""

from __future__ import annotations

import hashlib
import importlib.util
import os
from pathlib import Path

from fdmr_runner import publish

BASE_SHA256 = "314b66e5c1db96aaac74bceef6a2499c6c633af77600a4676728508a7607c3dc"

# These additions use the driver's configured kind and source, never a
# particular region or ocean. Public warning labels contain no local path.
BEFORE_LINKS = """    # A configured ocean reach can be skipped before its first publication.
    from .drivers import DRIVER

    sea_driver = DRIVER["cmems-sea"]
    expected_sea = set()
    if not (hindcast or whatif or trial) and (Path(region_dir) / sea_driver.config).is_file():
        expected_sea = {r["id"] for r in region.reaches
                        if r.get("kind") == sea_driver.kind and sea_driver.matches(r)}
"""

OLD_MISSING = """            problems.append({"step": f"linked reach {extra}", "error": "not published: no reach.json there"})
"""
SAFE_MISSING = """            # Empty latest directory after an interrupted first publication.
            label = next((rid for rid in expected_sea
                          if extra.parts[-4:] == (rid, region.id, "published", "latest")), extra)
            problems.append({"step": f"linked reach {label}", "error": "not published: no reach.json there"})
"""
AFTER_STEPS = """        # Do not invent a failed step or duplicate an existing failure.
        for rid in sorted(expected_sea - ids):
            if not any(p["step"] in (rid, f"linked reach {rid}") for p in problems):
                problems.append({"step": f"linked reach {rid}", "error": "no offshore forecast available"})
"""


def source(text: str) -> str:
    """The changed producer is an isolated proposal, never installed."""
    before = "    reach_age: dict[str, int] = {}\n"
    after = "    # The prediction ledger (fdmr_runner.ledger): this cycle's predictions kept\n"
    for anchor, replacement in (
        (before, BEFORE_LINKS + before),
        (OLD_MISSING, SAFE_MISSING),
        (after, AFTER_STEPS + after),
    ):
        if text.count(anchor) != 1:
            raise RuntimeError("The source changed. Reassess this proposal.")
        text = text.replace(anchor, replacement)
    return text


CANDIDATE_SHA256 = "1667fedcd44967318529ea24f80369270b4609d0108505d5f34dae1670e33b81"


def original_bytes(raw: bytes) -> bytes:
    """Recover the exact control when run against the exact proposed revision."""
    found = hashlib.sha256(raw).hexdigest()
    if found == BASE_SHA256:
        return raw
    if found == CANDIDATE_SHA256:
        text = raw.decode("utf-8")
        text = (
            text.replace(BEFORE_LINKS, "", 1)
            .replace(SAFE_MISSING, OLD_MISSING, 1)
            .replace(AFTER_STEPS, "", 1)
        )
        recovered = text.encode("utf-8")
        if hashlib.sha256(recovered).hexdigest() == BASE_SHA256:
            return recovered
    raise RuntimeError(
        "Set FDMR_OFFSHORE_PUBLISHER to a preserved exact publisher from the experiment"
    )


def frozen_source() -> bytes:
    pinned = os.environ.get("FDMR_OFFSHORE_PUBLISHER")
    path = Path(pinned) if pinned else Path(publish.__file__)
    return original_bytes(path.read_bytes())


def _load(empty: Path, label: str, raw: bytes, expected: str):
    """Use only hash-verified sources in a new, non-importable scratch folder."""
    if hashlib.sha256(raw).hexdigest() != expected:
        raise RuntimeError("Source digest mismatch")
    if any(empty.iterdir()):
        raise ValueError("Fresh scratch directory required")
    isolated = empty / f"{label}.py"
    with isolated.open("xb") as handle:
        handle.write(raw)
    spec = importlib.util.spec_from_file_location(
        f"fdmr_runner._offshore_{label}", isolated
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("Failed to load scratch publisher")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def baseline(empty: Path):
    return _load(empty, "baseline", frozen_source(), BASE_SHA256)


def candidate(empty: Path):
    proposed = source(frozen_source().decode("utf-8")).encode("utf-8")
    return _load(empty, "proposal", proposed, CANDIDATE_SHA256)
