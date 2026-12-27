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


MODELS = '\n[model_names]\nwords = ["dsm2"]\nallowed = ["python/fdmr_geo/driver.py"]\n'


def test_an_external_model_is_named_in_code_only_where_allowed(tmp_path):
    """#180: a model's name in engine code (a name, an import, a string) is a
    problem outside [model_names] allowed; in a comment or docstring it is not."""
    root = checkout(tmp_path / "a", '"""Checked against DSM2."""\nX = 1  # as dsm2 does')
    (root / "seams.toml").write_text(SEAMS + MODELS, encoding="utf-8")
    (root / "python" / "fdmr_geo" / "driver.py").write_text("from fdmr_plugins import dsm2\n", encoding="utf-8")
    r = run(root)
    assert r.returncode == 0, r.stdout
    (root / "python" / "fdmr_geo" / "x.py").write_text('def f():\n    """DSM2."""\n    return "dsm2.toml"\n', encoding="utf-8")
    r = run(root)
    assert r.returncode == 1 and "external model 'dsm2' named in code in python/fdmr_geo/x.py:3" in r.stdout.replace("\\", "/")
    (root / "python" / "fdmr_geo" / "x.py").write_text("X = 1\n", encoding="utf-8")
    (root / "python" / "fdmr_geo" / "driver.py").write_text("X = 2\n", encoding="utf-8")
    r = run(root)  # the ratchet: a file that no longer names one comes off the list
    assert r.returncode == 1 and "no longer names a model" in r.stdout


def test_a_script_module_is_checked_for_places_and_models(tmp_path):
    root = checkout(tmp_path / "b", "X = 1")
    (root / "runner").mkdir()
    (root / "runner" / "cycle.sh").write_text("# runs dsm2 for Suisun\nrun_it\n", encoding="utf-8")
    seams = SEAMS + '\n[modules.schedule]\nkind = "script"\npath = "runner"\nengine = true\nmay_use = []\n' + MODELS
    (root / "seams.toml").write_text(seams.replace('allowed = ["python/fdmr_geo/driver.py"]', "allowed = []"), encoding="utf-8")
    r = run(root)
    assert r.returncode == 1 and "place-specific word 'Suisun'" in r.stdout and "external model" not in r.stdout
    (root / "runner" / "cycle.sh").write_text("run dsm2\n", encoding="utf-8")
    r = run(root)
    assert r.returncode == 1 and "external model 'dsm2' named in runner/cycle.sh:1" in r.stdout.replace("\\", "/")


def test_unknown_owners_and_module_cycles_cannot_pass(tmp_path):
    root = checkout(tmp_path / "repo", "X = 1")
    (root / "python" / "loose.py").write_text("X = 2", encoding="utf-8")
    bad = SEAMS.replace("may_use = []", 'may_use = ["missing", "geo"]')
    (root / "seams.toml").write_text(bad, encoding="utf-8")
    result = run(root)
    assert result.returncode == 1
    assert "unknown dependency missing" in result.stdout
    assert "cycle in may_use" in result.stdout
    assert "unassigned runtime code: python/loose.py" in result.stdout


def test_lazy_import_cycle_names_both_files(tmp_path):
    root = checkout(tmp_path / "repo", "def run():\n    from . import y")
    (root / "python/fdmr_geo/y.py").write_text("from fdmr_geo.x import run", encoding="utf-8")
    result = run(root)
    assert result.returncode == 1 and "Python import cycle" in result.stdout
    assert "fdmr_geo.x" in result.stdout and "fdmr_geo.y" in result.stdout


def test_browser_side_effects_and_dynamic_imports_cross_a_seam(tmp_path):
    root = checkout(tmp_path / "repo", "X = 1")
    entry = root / "ui/src/view/map.svelte"
    entry.parent.mkdir(parents=True)
    (root / "ui/src/worker").mkdir()
    (root / "seams.toml").write_text(SEAMS + """
[modules.view]
kind = "ts"
path = "ui/src/view"
may_use = []
[modules.worker]
kind = "ts"
path = "ui/src/worker"
may_use = []
""", encoding="utf-8")
    for stmt in ('import "../worker/setup"', 'import("../worker/solver")', 'export{x}from "../worker/x"'):
        entry.write_text(f"<script>{stmt}</script>", encoding="utf-8")
        result = run(root)
        assert result.returncode == 1 and "view: depends on worker" in result.stdout, result.stdout
    entry.write_text('/* import "../worker/no" */\n// import "../worker/no"', encoding="utf-8")
    assert run(root).returncode == 0


def test_cargo_target_specific_dependency_can_use_a_local_alias(tmp_path):
    root = checkout(tmp_path / "repo", "X = 1")
    for crate in ["a", "b"]:
        path = root / "crates" / crate
        path.mkdir(parents=True)
        (path / "Cargo.toml").write_text("", encoding="utf-8")
        with (root / "seams.toml").open("a", encoding="utf-8") as f:
            f.write(f'\n[modules.{crate}]\nkind="rust"\npath="crates/{crate}"\ncrate="{crate}"\nmay_use=[]\n')
    (root / "crates/a/Cargo.toml").write_text(
        """[target.'cfg(unix)'.dependencies]\nlocal = { package = "b", path = "../b" }""", encoding="utf-8")
    result = run(root)
    assert result.returncode == 1 and "a: depends on b" in result.stdout
