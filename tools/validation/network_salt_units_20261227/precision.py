"""Keep the failed compact-file result. Check the 32-bit path against the same controls."""

from pathlib import Path
import sys

from replay import Archive, paired
from salt_audit import HERE, THREE, read, save

if __name__ == "__main__":
    archive = Archive(Path(sys.argv[1]))
    prior = read(HERE / "replay.json")
    assert archive.summary == prior["drivers"] and not prior["passed"]
    results = {}
    for slug in THREE:
        control = prior["regions"][slug]
        result = paired(slug, archive, precision=True)
        for key, value in control.items():
            if key != "new_file":
                assert value == result[key], (slug, key)
        assert result["new_file"]["pass_1e_4"] and result["old_file"]["pass_1e_4"]
        assert result["new_file"]["max_channel_error"] < control["new_file"]["max_channel_error"]
        results[slug] = dict(
            **result["file_checks"],
            **result["new_file"],
            controls_identical=True,
            vertical_check=result["vertical_check"],
        )
        print(slug, results[slug], flush=True)
    save(
        HERE / "precision.json", dict(drivers_sha256=archive.summary["sha256"], regions=results, passed=True)
    )
