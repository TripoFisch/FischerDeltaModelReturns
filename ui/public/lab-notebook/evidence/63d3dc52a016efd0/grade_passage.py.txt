"""Apply the unchanged storage criteria to the independent finite connection trial."""
from pathlib import Path
import sys
from grade_wet import run
from passage import OPTIONS


if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:]),modes=OPTIONS)
