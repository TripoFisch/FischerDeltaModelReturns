# Do the native arrival routines end exactly at the requested time?

Registered December 29, 2026 UTC before evaluating this experiment.

Do both ordinary and bank-storage arrival estimates accidentally count an event that occurs just after the window closes?

A synthetic check of one routine found late times. Repeat it across both native routines, seeds, release offsets and windows, including boundary equality. Compare a minimal opt-in patch on copies of the original Rust modules, leaving code and production untouched. Check existing module tests, trace known callers and distinguish mechanism from observed production impact.

Require zero after-window accepted events, exact preservation of every in-window value at identical seed, equality allowed, and no failures in existing module tests. Make no claim about live use from an isolated synthetic case.

Measured laboratory findings from H. B. Fischer's 1966 Caltech thesis, DOI 10.7907/8D5C-BV11. A physical scale experiment can test mechanisms under its own conditions. It cannot validate a field forecast on its own. Compare coefficients, finite-duration spreading, measured tracer support and numerical behavior separately. No copyrighted pages or images in the notebook. No operational change.
