"""No function imports a module under the name of one of its own arguments
(#130): `from . import releases` inside a function taking `releases` replaced
the argument, and a what-if's changed release with it, only on the path that
reached the import, which the tests did not take."""

import ast
from pathlib import Path

PYTHON = Path(__file__).resolve().parents[1]


def shadowed(tree: ast.AST) -> list[tuple[str, int, str]]:
    out = []
    for f in ast.walk(tree):
        if not isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        a = f.args
        names = {x.arg for x in a.posonlyargs + a.args + a.kwonlyargs} | {x.arg for x in (a.vararg, a.kwarg) if x}
        for node in ast.walk(f):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                for al in node.names:
                    bound = al.asname or al.name.split(".")[0]
                    if bound in names:
                        out.append((f.name, node.lineno, bound))
    return out


def test_no_function_imports_over_its_own_argument():
    found = []
    for pkg in ("fdmr_runner", "fdmr_plugins", "fdmr_adapters", "fdmr_store"):
        for p in sorted((PYTHON / pkg).rglob("*.py")):
            for name, line, bound in shadowed(ast.parse(p.read_text(encoding="utf-8"))):
                found.append(f"{p.relative_to(PYTHON)}:{line} {name}() imports {bound} over its argument")
    assert not found, "\n".join(found)


def test_the_check_sees_the_bug_it_is_for():
    src = "def f(releases):\n    from . import releases\n    return releases\n"
    assert shadowed(ast.parse(src)) == [("f", 2, "releases")]
