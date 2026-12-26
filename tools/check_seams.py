"""Check the module seams (specification section 4.3).

Reads seams.toml and fails if:
  - a module depends on another module its `may_use` does not list;
  - a module is missing, the allowed dependency graph cycles, or a runtime
    source file lives outside the declared modules and exemptions;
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
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

TS_SUFFIXES = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts", ".svelte"}
CODE_SUFFIXES = TS_SUFFIXES | {".rs", ".py", ".c", ".f90", ".for", ".sh"}
RUNTIME_ROOTS = ("python", "crates", "ui/src", "runner", "regions", "text", "substances")
SKIP_DIRS = {"target", "node_modules", "__pycache__", "dist", ".venv", ".claude"}  # .claude: agents' worktrees


def files(root: Path, suffixes: set[str]) -> list[Path]:
    """The files under root with these suffixes, skipping SKIP_DIRS below root only:
    a checkout that is itself under .claude/worktrees/ is still checked (#140)."""
    out = []
    # Prune build trees before descent. Paths above the checkout never count.
    for p in root.iterdir():
        if p.is_dir():
            if p.name not in SKIP_DIRS and not p.is_symlink():
                out.extend(files(p, suffixes))
        elif p.suffix.lower() in suffixes and p.is_file():
            out.append(p)
    return out


def rust_deps(mod: dict, root: Path, by_crate: dict[str, str]) -> set[str]:
    cargo = tomllib.loads((root / mod["path"] / "Cargo.toml").read_text(encoding="utf-8"))
    names: set[str] = set()
    # A dependency keeps its package identity under a local or platform alias.
    for table in [cargo, *cargo.get("target", {}).values()]:
        for section in ("dependencies", "dev-dependencies", "build-dependencies"):
            for alias, spec in table.get(section, {}).items():
                names.add(spec.get("package", alias) if isinstance(spec, dict) else alias)
    return {by_crate[n] for n in names if n in by_crate}


def python_imports(
    root: Path, modules: dict, by_package: dict[str, str],
) -> tuple[dict[str, set[str]], list[str]]:
    """Check import directions between files, including lazy relative imports.

    Package initializers are modules too. An imported name can refer to a
    submodule or to a value defined in its parent. Skip self references and
    imports of libraries outside the runner.
    """
    # Reuse one syntax-tree walk for file cycles and package boundaries.
    # Retain only dependency names so the tree can be freed after each file.
    sources = {}
    packages: dict[str, set[str]] = {}
    for owner, mod in modules.items():
        if mod["kind"] != "python" or not (root / mod["path"]).is_dir():
            continue
        package = root / mod["path"]
        packages[owner] = set()
        for path in files(package, {".py"}):
            suffix = path.relative_to(package).with_suffix("").parts
            name = ".".join((mod["package"], *suffix)).removesuffix(".__init__")
            sources[name] = (owner, path)
    graph = TopologicalSorter()
    for name, (owner, path) in sources.items():
        package = name if path.stem == "__init__" else name.rpartition(".")[0]
        deps = set()
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"), filename=str(path))):
            if isinstance(node, ast.Import):
                deps.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                prefix = package.split(".") if node.level else []
                if node.level > 1:
                    prefix = prefix[:1 - node.level]
                base = ".".join([*prefix, node.module or ""]).rstrip(".")
                for alias in node.names:
                    child = f"{base}.{alias.name}"
                    deps.add(child if child in sources else base)
        for dep in deps:
            top = dep.partition(".")[0]
            if top in by_package:
                packages[owner].add(by_package[top])
        graph.add(name, *sorted((deps & sources.keys()) - {name}))
    try:
        graph.prepare()
    except CycleError as exc:
        return packages, ["Python import cycle: " + " -> ".join(exc.args[1])]
    return packages, []


# Static imports (including bare side effects), re-exports and literal
# import() expressions. Worker creation is a URL at the interface boundary,
# not a module import. This deliberately does not evaluate computed strings.
TS_IMPORT = re.compile(
    r"""(?x) \b(?:import|export)\b[\w$*,\s{}]+?\bfrom\s*['"]([^'"]+)['"] """
    r"""| \bimport\s*(?:\(\s*)?['"]([^'"]+)['"] """
)
TS_COMMENTS = re.compile(r"""(?s)/\*.*?\*/|//[^\n]*|("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')""")


def ts_deps(mod: dict, root: Path, by_path: dict[str, str]) -> set[str]:
    found: set[str] = set()
    base = root / mod["path"]
    paths = {(root / path).resolve(): name for path, name in by_path.items()}
    for f in files(base, TS_SUFFIXES):
        code = TS_COMMENTS.sub(lambda m: m[1] or " ", f.read_text(encoding="utf-8"))
        for m in TS_IMPORT.finditer(code):
            spec = m[1] or m[2]
            if spec.startswith("."):
                target = (f.parent / spec).resolve()
                found.update(name for path, name in paths.items() if target.is_relative_to(path))
    return found


def module_problems(root: Path, modules: dict, exemptions: dict) -> list[str]:
    """Keep the allowed dependency graph acyclic and all runtime code covered."""
    issues = []
    for name, mod in modules.items():
        if not (root / mod["path"]).is_dir():
            issues.append(f"{name}: missing module directory {mod['path']}")
        for dep in sorted(set(mod["may_use"]) - modules.keys()):
            issues.append(f"{name}: unknown dependency {dep}")
    try:
        TopologicalSorter({n: m["may_use"] for n, m in modules.items()}).prepare()
    except CycleError as exc:
        issues.append("cycle in may_use: " + " -> ".join(exc.args[1]))
    owners = [root / m["path"] for m in modules.values()] + [root / path for path in exemptions]
    # Setuptools copies modules here when pip builds a wheel in place.
    owners.append(root / "python" / "build")
    for base in RUNTIME_ROOTS:
        folder = root / base
        if folder.is_dir():
            for path in files(folder, CODE_SUFFIXES):
                if not any(path.is_relative_to(owner) for owner in owners):
                    issues.append(f"unassigned runtime code: {path.relative_to(root).as_posix()}")
    return issues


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
    seams = tomllib.loads((root / "seams.toml").read_text(encoding="utf-8"))
    modules: dict[str, dict] = seams["modules"]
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
    allowed = {root / f for f in seams.get("source_names", {}).get("allowed", [])}
    sources = sorted({m.group(1) for f in (root / "python" / "fdmr_adapters").glob("*.py")
                      for m in re.finditer(r'(?m)^SOURCE = "([a-z0-9-]+)"', f.read_text(encoding="utf-8"))})
    source_re = re.compile(r"""["'](""" + "|".join(re.escape(x) for x in sources) + r""")["']""") if sources else None

    problems = module_problems(root, modules, seams.get("unchecked", {}))
    python_deps, cycles = python_imports(root, modules, by_package)
    problems.extend(cycles)
    for name, mod in modules.items():
        path = root / mod["path"]
        if not path.exists():
            continue  # module_problems already reports it
        kind = mod["kind"]
        if kind == "data":
            code = files(path, CODE_SUFFIXES)
            problems += [f"{name}: data-only module contains code: {c.relative_to(root)}" for c in code]
            continue
        deps = {
            "rust": lambda: rust_deps(mod, root, by_crate),
            "python": lambda: python_deps[name],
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
