import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture(autouse=True, scope="module")
def pompton_flow_imports(request):
    """Keep the flow replay's shared river helpers available for its module.

    The published tributaries script adds this directory on first import.
    A prior test can restore sys.path while leaving tributaries cached.
    Establish the dependency here without editing either archived test.
    """
    studies = Path(__file__).resolve().parents[2] / "tools/validation"
    if request.path.name == "test_pompton_flow.py":
        with pytest.MonkeyPatch.context() as paths:
            paths.syspath_prepend(str(studies / "green_passaic_20261227"))
            yield
    else:
        yield
