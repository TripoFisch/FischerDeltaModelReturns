"""Run with python checks.py. No verification observations required."""
import math
from lock import HOUR, earlier, methods

a = {0: 4, 6*HOUR: -8, 13*HOUR: 0}
assert earlier(a, sorted(a), -1) is None
assert earlier(a, sorted(a), 3*HOUR) == -2
assert earlier(a, sorted(a), 7*HOUR) is None
assert earlier(a, sorted(a), 13*HOUR) == 0
assert earlier(a, sorted(a), 14*HOUR) is None
assert methods(-4, 20, 1, 0, True)["extrapolation"] == -5
assert methods(1, 20, 5, 0, False)["extrapolation"] == 0
assert methods(1, 20, 0, 0, True)["extrapolation"] == 1
assert methods(2, 4, 2, 25*HOUR, True)["extrapolation"] == 2 - math.exp(-1)
assert methods(-4, 20, 1, 0, True)["blend"] == 8
print("Brackets, gaps, signed reversal, nonnegativity, decay and blend verified.")
