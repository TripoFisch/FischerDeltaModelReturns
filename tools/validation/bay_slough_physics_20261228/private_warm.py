import hashlib
import pickle
from pathlib import Path


def warm_cache(qd, case, package):
    """Memoize only the legacy water part, before any candidate exists.

    Each case runs serially inside its own private working directory. Check
    the package, clock, concentration and checksum before reading this run's
    private cache. Never load caches from a different workspace.
    """
    original = qd.run

    def run(*args, **kwargs):
        if not args or not isinstance(args[0], (str, Path)):
            return original(*args, **kwargs)
        if len(args) != 7 or args[5] or kwargs != {"every": args[4] + 1}:
            return original(*args, **kwargs)
        key = (
            package,
            case,
            int(args[3]),
            int(args[4]),
            str(args[6]),
            str(Path(args[0]).name),
        )
        data = Path(case + "-cold.bin")
        stamp = data.with_suffix(".sha256")
        if stamp.exists():
            assert data.resolve().parent == Path.cwd() and not data.is_symlink()
            raw = data.read_bytes()
            assert hashlib.sha256(raw).hexdigest() == stamp.read_text()
            k, result = pickle.loads(raw)
            if k != key:
                raise ValueError("pre-transfer water window changed")
            return result
        result = original(*args, **kwargs)
        raw = pickle.dumps((key, result), protocol=5)
        with data.open("xb") as f:
            f.write(raw)
        stamp.write_text(hashlib.sha256(raw).hexdigest())
        return result

    return run
