"""Run one serial native case with an address-space cap and exact child CPU usage."""
import json
import resource
import subprocess
import sys
import time
from pathlib import Path


def main():
    target = Path(sys.argv[1])
    resource.setrlimit(resource.RLIMIT_AS, (2 * 1024**3, 2 * 1024**3))
    started = time.monotonic()
    code = 125
    try:
        code = subprocess.run(sys.argv[2:], check=False, timeout=1200).returncode
    except subprocess.TimeoutExpired:
        code = 124
    finally:
        usage = resource.getrusage(resource.RUSAGE_CHILDREN)
        target.write_text(json.dumps({"user_s": usage.ru_utime, "system_s": usage.ru_stime,
                                      "max_rss_KiB": usage.ru_maxrss, "wall_s": time.monotonic() - started,
                                      "exit_code": code, "address_space_limit_bytes": 2 * 1024**3}, indent=2) + "\n")
    raise SystemExit(code)


if __name__ == "__main__":
    main()
