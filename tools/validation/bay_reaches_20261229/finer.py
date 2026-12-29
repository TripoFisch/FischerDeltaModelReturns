"""One-grid inward boundary and a half-cell phase check in survey pixels."""

from west_grid import screen
from sherman import SCR

if __name__ == "__main__":
    for label, shift in [("fine", 0), ("shift", 1), ("phase", 0.5)]:
        folder = SCR if shift == 0 else SCR / label
        folder.mkdir(exist_ok=True)
        screen((10, 6, 4), "dutch-" + label, shift, folder)
