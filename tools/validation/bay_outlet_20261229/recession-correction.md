# Correct the synthetic input

Pre-score correction. The initial synthetic assertion assumed all 28 days of steadily falling discharge would still leave the final value above its own lower quartile. The stated rule holds a below-quartile value, so that assertion failed before any case ran. Preserve recession.py and the failed assertion. Require a constant final-value response in this example and a falling response when a pulse is still above a preceding low quartile. Run the original unaltered forecast implementation only after those tests.
