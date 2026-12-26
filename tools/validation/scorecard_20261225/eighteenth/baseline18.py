"""Archive the unmodified physical column and the promoted fixed-depth series."""

import sys
from unittest.mock import patch

import layer17
import rhine
from support import save

from period18 import source


def run(p, name="current"):
    sample = rhine.sample_p1_profile
    rows = []
    section = []

    def watch(z, s, h, **kwargs):
        val = sample(z, s, h, **kwargs)
        if h == -7.0:
            if not section:
                section.extend([list(kwargs["section_z"]), list(kwargs["section_w"])])
            assert (
                list(kwargs["section_z"]) == section[0]
                and list(kwargs["section_w"]) == section[1]
            )
            rows.append([*z, *s])
        return val

    with (
        patch.object(layer17, "source", source),
        patch.object(rhine, "sample_p1_profile", watch),
    ):
        ref = layer17.run(p, "fill-200")
    assert len(rows) == 1152
    save("profile_" + p, {"rows": rows, "section": section, "first": ref["start"]})
    save("nl_" + name + "_" + p, ref)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        if p != "trace":
            run(p)
