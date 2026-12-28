"""Bend magnitude is invariant to reversal and rigid rotation."""
import sys
from pathlib import Path

import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bends import total_loss


def test_straight():
    assert total_loss(np.array([[0,0],[3,0],[10,0]]),1)["loss"]==0


def test_corner():
    pts=np.array([[0,0],[0,3],[3,3]])
    for ordered in (pts,pts[::-1],pts@np.array([[0,-1],[1,0]])):
        result=total_loss(ordered,3)
        assert result["segments"]==2
        np.testing.assert_allclose(result["loss"],1.45)


def test_degenerate():
    assert total_loss(np.array([[0,0],[0,0]]),1) is None
