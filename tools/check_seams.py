"""Check the module seams (specification section 4.3).

Reads seams.toml and fails if:
  - a module depends on another module its `may_use` does not list;
  - a data-only module contains code;
  - an engine module names a place from any region's guard words
    (regions/*/region.toml, [guard] words), so nothing place-specific
    creeps into the engine (specification section 4.1);
  - engine Python code names an external model ([model_names] words) outside
    the files allowed to (its driver and its own code, #180);
  - a script module (the cycle's shell scripts) names a place.

Standard library only. Usage: python tools/check_seams.py [repo root]
"""

from __future__ import annotations

import ast
import re
import sys
import tomllib
from pathlib import Path

CODE_SUFFIXES = {".rs", ".py", ".ts", ".js", ".svelte", ".c", ".f90", ".for", ".sh"}
SKIP_DIRS = {"target", "node_modules", "__pycache__", "dist", ".venv", ".claude"}  # .claude: agents' worktrees


def files(root: Path, suffixes: set[str]) -> list[Path]:
    """The files under root with these suffixes, skipping SKIP_DIRS below root only:
    a checkout that is itself under .claude/worktrees/ is still checked (#140)."""
    out = []
    for p in root.rglob("*"):
        if p.is_file() and p.suffix.lower() in suffixes and not SKIP_DIRS & set(p.relative_to(root).parts):
            out.append(p)
    return out


def rust_deps(mod: dict, root: Path, by_crate: dict[str, str]) -> set[str]:
    cargo = tomllib.loads((root / mod["path"] / "Cargo.toml").read_text(encoding="utf-8"))
    names: set[str] = set()
    for section in ("dependencies", "dev-dependencies", "build-dependencies"):
        names |= set(cargo.get(section, {}))
    return {by_crate[n] for n in names if n in by_crate}


def python_deps(mod: dict, root: Path, by_package: dict[str, str]) -> set[str]:
    found: set[str] = set()
    for f in files(root / mod["path"], {".py"}):
        tree = ast.parse(f.read_text(encoding="utf-8"), filename=str(f))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                tops = [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                tops = [node.module.split(".")[0]]
            else:
                continue
            found |= {by_package[t] for t in tops if t in by_package}
    return found


TS_IMPORT = re.compile(r"""(?:import|export)[^'"]*?from\s*['"]([^'"]+)['"]|import\s*\(\s*['"]([^'"]+)['"]""")


def ts_deps(mod: dict, root: Path, by_path: dict[str, str]) -> set[str]:
    found: set[str] = set()
    base = root / mod["path"]
    for f in files(base, {".ts", ".js", ".svelte"}):
        for m in TS_IMPORT.finditer(f.read_text(encoding="utf-8")):
            spec = m.group(1) or m.group(2)
            if not spec.startswith("."):
                continue
            target = (f.parent / spec).resolve()
            for path, name in by_path.items():
                if target.is_relative_to((root / path).resolve()):
                    found.add(name)
    return found


def model_names_in(f: Path, word_re: re.Pattern) -> list[tuple[int, str]]:
    """(line, word) for each external model's name a Python file uses as
    code: in a name, an attribute, an import or a string that is not a
    docstring. Comments and docstrings may cite a model (what was checked
    against what); code may not depend on one."""
    tree = ast.parse(f.read_text(encoding="utf-8"), filename=str(f))
    docs = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                docs.add(id(first.value))
    out = []
    for node in ast.walk(tree):
        texts: list[str] = []
        if isinstance(node, ast.Name):
            texts = [node.id]
        elif isinstance(node, ast.Attribute):
            texts = [node.attr]
        elif isinstance(node, ast.alias):
            texts = [node.name]
        elif isinstance(node, ast.ImportFrom) and node.module:
            texts = [node.module]
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs:
            texts = [node.value]
        for t in texts:
            if m := word_re.search(t):
                out.append((getattr(node, "lineno", 0), m.group(1)))
    return out


def model_name_problems(root: Path, modules: dict, cfg: dict) -> list[str]:
    """Engine Python code that names an external model (seams.toml
    [model_names] words) outside the files and folders allowed to (its
    driver and the code that is that model's own: #180). The list is a
    ratchet: a new file naming a model is a problem, and making one
    model-neutral takes it off the list."""
    words = cfg.get("words", [])
    if not words:
        return []
    word_re = re.compile(r"(?<![a-z0-9])(" + "|".join(re.escape(w) for w in words) + r")(?![a-z0-9])", re.I)
    allowed = [root / a for a in cfg.get("allowed", [])]
    out, used = [], set()
    for name, mod in modules.items():
        if not mod.get("engine") or not (root / mod["path"]).exists():
            continue
        if mod["kind"] == "script":  # a shell script's commands, not its comments
            for f in files(root / mod["path"], CODE_SUFFIXES):
                for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                    if (m := word_re.search(line)) and not line.lstrip().startswith("#"):
                        out.append(f"{name}: external model '{m.group(1)}' named in {f.relative_to(root)}:{i}")
            continue
        if mod["kind"] != "python":
            continue
        for f in files(root / mod["path"], {".py"}):
            ok = [a for a in allowed if f == a or f.is_relative_to(a)]
            hits = model_names_in(f, word_re)
            if ok and hits:
                used.update(ok)
            elif hits:
                line, w = min(hits)
                out.append(f"{name}: external model '{w}' named in code in {f.relative_to(root)}:{line} "
                           "(seams.toml [model_names]: only a model's driver and its own code may)")
    for a in allowed:
        if a not in used and a.exists():
            out.append(f"[model_names] allows {a.relative_to(root)}, which no longer names a model in code: take it off")
    return out


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1])
    modules: dict[str, dict] = tomllib.loads((root / "seams.toml").read_text(encoding="utf-8"))["modules"]
    by_crate = {m["crate"]: n for n, m in modules.items() if m["kind"] == "rust"}
    by_package = {m["package"]: n for n, m in modules.items() if "package" in m}  # Python import names
    by_path = {m["path"]: n for n, m in modules.items()}

    guard: set[str] = set()
    for region in sorted((root / "regions").glob("*/region.toml")):
        guard |= set(tomllib.loads(region.read_text(encoding="utf-8")).get("guard", {}).get("words", []))
    guard_re = re.compile(r"\b(" + "|".join(re.escape(w) for w in sorted(guard)) + r")\b", re.I) if guard else None

    # Data sources are named only through their adapters (#66): a string
    # literal of an adapter's SOURCE in other engine code is a problem, except
    # in the files seams.toml [source_names] allows (the fetch dispatcher).
    seams = tomllib.loads((root / "seams.toml").read_text(encoding="utf-8"))
    allowed = {root / f for f in seams.get("source_names", {}).get("allowed", [])}
    sources = sorted({m.group(1) for f in (root / "python" / "fdmr_adapters").glob("*.py")
                      for m in re.finditer(r'(?m)^SOURCE = "([a-z0-9-]+)"', f.read_text(encoding="utf-8"))})
    source_re = re.compile(r"""["'](""" + "|".join(re.escape(x) for x in sources) + r""")["']""") if sources else None

    problems: list[str] = []
    for name, mod in modules.items():
        path = root / mod["path"]
        if not path.exists():
            continue  # a module not written yet
        kind = mod["kind"]
        if kind == "data":
            code = files(path, CODE_SUFFIXES)
            problems += [f"{name}: data-only module contains code: {c.relative_to(root)}" for c in code]
            continue
        deps = {
            "rust": lambda: rust_deps(mod, root, by_crate),
            "python": lambda: python_deps(mod, root, by_package),
            "ts": lambda: ts_deps(mod, root, by_path),
            "script": lambda: set(),  # shell scripts: no module dependencies, but checked for place names
        }[kind]() - {name}
        for bad in sorted(deps - set(mod["may_use"])):
            problems.append(f"{name}: depends on {bad}, which seams.toml does not allow")
        if mod.get("engine") and guard_re:
            for f in files(path, CODE_SUFFIXES):
                for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                    if m := guard_re.search(line):
                        problems.append(f"{name}: place-specific word '{m.group(1)}' in {f.relative_to(root)}:{i}")
        if mod.get("engine") and kind == "python" and name != "adapters" and source_re:
            for f in files(path, CODE_SUFFIXES):
                if f in allowed:
                    continue
                for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                    if (m := source_re.search(line)) and not line.lstrip().startswith("#"):
                        problems.append(f"{name}: source '{m.group(1)}' named outside its adapter in {f.relative_to(root)}:{i}")

    problems += model_name_problems(root, modules, seams.get("model_names", {}))

    # Every listed exemption must exist, so a moved folder is not silently unchecked.
    for path in [*seams.get("unchecked", {}), *seams.get("model_names", {}).get("allowed", [])]:
        if not (root / path).exists():
            problems.append(f"[unchecked] or [model_names] names {path}, which does not exist")
    for p in problems:
        print(p)
    checked = [n for n, m in modules.items() if (root / m["path"]).exists()]
    print(f"seams: {len(checked)} modules checked, {len(guard)} guard words, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
