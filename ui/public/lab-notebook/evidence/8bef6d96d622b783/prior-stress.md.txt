# Western prior uncertainty

Keep [the earlier scoring panels](compound-replay.md) intact. Use both 25-hour path weights and the seven-day daily errors separately. Under the same environment and private scratch, run the following after the original carry calculations. Corrections to the 43 original station cells are identical before and after adding the western signal, checked before transport. Earlier location estimates can select the same transport cell but use different interpolated water. A 15-minute shift moves the earlier inputs by three five-minute slots. The missing edge stays missing. Calibration stress uses 0.97 or 1.03 on each sensor alone in the pair combinations. These are assumed bounds, not confidence limits.

```sh
arms="biasup biaslow biasswap biasanti biasfast biasslow biasmap"
for c in $CASES; do
  python -B perturb.py "$c" $arms
done
score bias fixed "$arms"
python -B compound_audit.py bias $arms
python -B western_scores.py bias bias
```

Swap lowers Sunrise and raises Cygnus. Anti reverses that pairing. Fast moves the earlier readings to an earlier nominal time. The most severe adversarial score may have different signs at launch and verification. This is possible under independent errors and unlikely under a single persistent calibration bias. Neither supports rejecting a sensor as faulty.
