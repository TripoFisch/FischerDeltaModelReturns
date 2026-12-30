"""Run the new cases with the original sea module, without changing the checkout."""
import importlib.util
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import pytest
import fdmr_runner


def main():
    baseline = "ec061996c0a66ca42f8b67437160c7a8f47845d5"
    with TemporaryDirectory() as folder:
        path = Path(folder) / "sea.py"
        path.write_bytes(subprocess.check_output(["git", "show", baseline + ":python/fdmr_runner/sea.py"]))
        key = "fdmr_runner.sea"
        spec = importlib.util.spec_from_file_location(key, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[key] = fdmr_runner.sea = mod
        spec.loader.exec_module(mod)
        return pytest.main(["-q", "--tb=short", "python/tests/test_sea_component_retry.py"])


if __name__ == "__main__":
    raise SystemExit(main())
