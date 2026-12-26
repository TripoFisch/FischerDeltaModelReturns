"""Dispatch offline jobs to the same implementation at each stage.

The budget studies build on the operations inputs. Neither implementation
depends on the dispatcher. Unknown job kinds still fail the operations
schema before a command can be constructed.
"""

from __future__ import annotations

from pathlib import Path

from . import compute_river_budget as budget
from . import compute_river_operations as operations
from .compute_river_operations import (
    DATA_FILES, EXPERIMENT, GEOMETRY_CUTOFF, KIND, ORIGIN, PREDICTORS,
    REGION_FILES, RESULT_EXPERIMENT, _sha as _sha,
)

# The original operations constants remain available to workload clients.
__all__ = [
    "DATA_FILES", "EXPERIMENT", "GEOMETRY_CUTOFF", "KIND", "ORIGIN", "PREDICTORS",
    "REGION_FILES", "RESULT_EXPERIMENT", "prepare_payload", "validate_job",
    "command", "validate_result",
]


def _workload(kind):
    return budget if kind in (budget.KIND, budget.COMPONENT_KIND) else operations


def prepare_payload(kind: str, dest: Path, *, region: Path, data: Path | None = None,
                    run: Path | None = None, observations: Path | None = None,
                    element_m: float = 1000, solver_days: float = 21,
                    transit_plan: Path | None = None) -> dict:
    """Prepare an immutable job from existing inputs only."""
    options = dict(region=region, data=data, transit_plan=transit_plan, run=run,
                   observations=observations, element_m=element_m, solver_days=solver_days)
    if _workload(kind) is budget:
        return budget.prepare_payload(dest, kind=kind, **options)
    return operations.prepare_payload(kind, dest, **options)


def _handler(job):
    return _workload(job.get("kind") if isinstance(job, dict) else None)


def validate_job(job: dict, root: Path) -> None:
    """Check the declaration and all required inputs."""
    _handler(job).validate_job(job, root)


def command(job: dict, root: Path, output: Path, code: Path, python) -> list[str]:
    """Construct the trusted harness command after validation."""
    return _handler(job).command(job, root, output, code, python)


def validate_result(job: dict, output: Path) -> None:
    """Check that output is complete for this workload."""
    _handler(job).validate_result(job, output)
