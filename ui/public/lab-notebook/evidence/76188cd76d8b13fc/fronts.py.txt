"""Local ordered transport with a physical or numerical redistribution of each half."""

from unittest.mock import patch
import sys
import numpy as np
from reach_policy import Policy
import local_trials

MODES = ("single", "frontspread", "limited", "slack", "terminal", "limitall")


def bound(mean, diff, left, right):
    """Both equally sized groups stay inside the neighboring range."""
    span = np.minimum(np.maximum(left, right) - mean, mean - np.minimum(left, right))
    return np.clip(diff, -np.maximum(0.0, span), np.maximum(0.0, span))


class Front(Policy):
    def __init__(self, tr, channels, arm):
        assert arm in MODES
        super().__init__(tr, channels, "flat" if arm == "single" else "ordered")
        self.mode = arm
        self.previous = None

    def begin(self, *args):
        super().begin(*args)
        if self.mode == "slack":
            direction = np.sign(self.ql + self.qr)
            if self.previous is not None:
                sel = direction * self.previous <= 0
                self.a[sel] = self.b[sel] = (self.a[sel] + self.b[sel]) * 0.5
            self.previous = direction

    def finish(self, m, vol, flux, node):
        super().finish(m, vol, flux, node)
        if self.mode in ("single", "slack"):
            return
        v = vol[self.cells]
        mean = 0.5 * (self.a + self.b)
        d = 0.5 * (self.a - self.b)
        if self.mode == "frontspread":
            # Face conductance at half spacing is doubled. Decay of
            # contrast for two half volumes with rate 2E is 8E/V.
            e = np.zeros_like(d)
            n = np.zeros_like(d)
            for j in (self.il, self.ir):
                e[j] += self.rate
                n[j] += 1.0
            assert np.all(n > 0)
            d *= np.exp(-8.0 * self.h * e / (n * v))
        elif self.mode == "terminal":
            d[self.up] = 0.0
            d[self.down] = 0.0
        else:
            left, right = mean.copy(), mean.copy()
            left[self.ir] = mean[self.il]
            right[self.il] = mean[self.ir]
            left[self.up] = node[self.net.up[self.ch]]
            right[self.down] = node[self.net.down[self.ch]]
            d = bound(mean, d, left, right)
        self.a, self.b = mean + d, mean - d
        assert min(self.a.min(), self.b.min()) >= 0.0
        err = np.max(
            abs((self.a + self.b) * 0.5 * v - m[self.cells])
            / np.maximum(1.0, m[self.cells])
        )
        assert err < 1.0e-8
        self.step_error = max(self.step_error, float(err))


if __name__ == "__main__":
    for a in sys.argv[2:]:
        with (
            patch.object(local_trials, "Policy", Front),
            patch.object(
                local_trials,
                "REACHES",
                (51,) if a != "limitall" else local_trials.REACHES,
            ),
        ):
            local_trials.run(sys.argv[1], a)
