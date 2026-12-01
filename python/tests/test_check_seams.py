"""The seams check (tools/check_seams.py) checks a checkout wherever it is,
#140: one inside an agent's worktree (.claude/worktrees/...) used to pass
whatever it held, since every file's path had a `.claude` part."""

import subprocess
import sys
from pathlib import Path

TOOL = Path(__file__).resolve().parents[2] / "tools" / "check_seams.py"

SEAMS = """\
[modules.geo]
kind = "python"
path = "python/fdmr_geo"
package = "fdmr_geo"
engine = true
may_use = []
"""


def checkout(root: Path, line: str) -> Path:
    """A checkout with one engine module holding `line`, and a region guarding the word Suisun."""
    (root / "python" / "fdmr_geo").mkdir(parents=True)
    (root / "python" / "fdmr_geo" / "x.py").write_text(line + "\n", encoding="utf-8")
    (root / "regions" / "a").mkdir(parents=True)
    (root / "regions" / "a" / "region.toml").write_text('[guard]\nwords = ["Suisun"]\n', encoding="utf-8")
    (root / "seams.toml").write_text(SEAMS, encoding="utf-8")
    return root


def run(root: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", str(TOOL), str(root)], capture_output=True, text=True)


def test_a_place_name_in_engine_code_fails_inside_an_agents_worktree(tmp_path):
    root = checkout(tmp_path / ".claude" / "worktrees" / "w", 'X = "Suisun"')
    r = run(root)
    assert r.returncode == 1, r.stdout
    assert "place-specific word 'Suisun' in python/fdmr_geo/x.py:1" in r.stdout.replace("\\", "/")


def test_a_clean_checkout_inside_an_agents_worktree_passes(tmp_path):
    r = run(checkout(tmp_path / ".claude" / "worktrees" / "w", "X = 1"))
    assert r.returncode == 0, r.stdout


def test_a_worktree_inside_the_checkout_is_still_left_out(tmp_path):
    root = checkout(tmp_path / "repo", "X = 1")
    inner = root / "python" / "fdmr_geo" / ".claude" / "worktrees" / "w"
    inner.mkdir(parents=True)
    (inner / "y.py").write_text('X = "Suisun"\n', encoding="utf-8")
    r = run(root)
    assert r.returncode == 0, r.stdout
