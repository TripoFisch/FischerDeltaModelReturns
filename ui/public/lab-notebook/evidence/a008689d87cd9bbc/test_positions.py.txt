"""Issue windows and the paired surface position use common hours only."""
import pytest

from positions import HOUR, common, numbers


def test_only_after_publication_and_by_end():
    doc = dict(id="x2", t0=0, step_s=HOUR, km=[61., 62., None, 65.],
               outside=["", "", "missing", ""], threshold=2640., reach="delta", field="ec")
    assert numbers(doc, 0, 2*HOUR) == [[HOUR, 62., ""], [2*HOUR, None, "missing"]]
    doc["outside"][2] = ""
    with pytest.raises(ValueError):
        numbers(doc, 0, 2*HOUR)


def test_keep_bed_separate():
    doc = dict(id="x2_bed", t0=0, step_s=HOUR, km=[60.], outside=[""], threshold=2.,
               field="salinity", layer="surface", reach="bay")
    with pytest.raises(ValueError):
        numbers(doc, -1, 0)


def test_require_overlap():
    one = [[h*HOUR, 81., ""] for h in range(21)]
    two = [[h*HOUR, 77., ""] for h in range(3,24)]
    assert common(one, two, 0) == dict(shared=18, dsm2=81., sturgeon=77.)
    assert common(one, two[1:], 0) == dict(shared=17)
