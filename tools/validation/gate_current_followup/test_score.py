import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import snapshot_comparison


def test_old_snapshot_keeps_new_bracket_depth_failures_and_common_mask():
    rows = [
        {'ensemble': 1, 'obs': [1, 0], 'snapshot': [0, 0], 'bracketed': [1, 0], 'uniform': [0.5, 0]},
        {'ensemble': 2, 'obs': [3, 0], 'snapshot': [0, 0], 'bracketed': None, 'uniform': None},
    ]
    result = snapshot_comparison(rows)
    assert result['original_snapshot_pairs'] == 2
    assert result['common_pairs'] == result['unsupported_at_new_brackets'] == 1
    assert result['methods_on_common_support']['snapshot']['vector_rmse_m_s'] == 1
    assert result['original_snapshot_full_support']['vector_rmse_m_s'] == pytest.approx(5 ** .5)
