"""Collect the spur and the cross levee at one metre spacing."""
from pathlib import Path
import sys
import aerial


if __name__=="__main__":
    aerial.FRAME = (616300,4233100,618300,4235500)
    aerial.SIZE = (2000,2400)
    target = Path(sys.argv[1])/"zoom"
    target.mkdir(exist_ok=True)
    aerial.grab(target,"wildlife")
