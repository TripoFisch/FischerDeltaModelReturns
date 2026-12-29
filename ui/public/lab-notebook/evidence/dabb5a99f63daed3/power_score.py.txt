"""Keep the audited paired scoring conventions and only change the arm names."""

import inspect
import regional_scores

if __name__ == "__main__":
    src = inspect.getsource(regional_scores.score)
    before = '("control", "local", "confined", "passing", "localnear")'
    assert src.count(before) == 1
    src = src.replace(before, '("control", "ordinary", "paid", "reverse", "buoyancy")')
    namespace = vars(regional_scores).copy()
    exec(compile(src, "<paired score>", "exec"), namespace)
    namespace["score"]("power")
