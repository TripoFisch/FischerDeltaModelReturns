"""Use the same observations and checks as the lossless control."""
from pathlib import Path
import sys
from work import CASES
from grade_heads import main


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:]),modes=CASES)
