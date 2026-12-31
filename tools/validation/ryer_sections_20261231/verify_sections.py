"""Recheck measured geometry, station decisions and leave-one-start-out stability."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch
from math import isclose

from grade_sections import CONFIG,METHODS,rows,read,omit,compare,conclusion
from section_run import shape_summary, holdout, records
import verify_island

HERE = Path(__file__).resolve().parent


def matched(computed,saved):
    for trial,original in zip(computed,saved,strict=True):
        assert trial.keys()==original.keys()
        for key,value in trial.items():
            if isinstance(value,(str,bool)):
                assert str(value)==original[key]
            else:
                assert isclose(float(value),float(original[key]),abs_tol=1.e-11)


def main():
    matched(shape_summary(),rows(HERE/"geometry.csv"))
    matched(holdout(records()),rows(HERE/"withheld_sections.csv"))
    for name in CONFIG:
        with patch.object(verify_island,"OPTIONS",("plain","paired",*METHODS)),patch.object(
                verify_island,"HERE",HERE/name):
            with redirect_stdout(StringIO()):
                verify_island.validate()
        matched(omit(HERE/name),rows(HERE/name/"omitted.csv"))
    matched(compare(HERE),rows(HERE/"mesh.csv"))
    assert conclusion(HERE,HERE)==read(HERE/"decision.json")
    print("Rechecked three profiles, 72 new water trajectories and all support tests.")


if __name__=="__main__":
    main()
