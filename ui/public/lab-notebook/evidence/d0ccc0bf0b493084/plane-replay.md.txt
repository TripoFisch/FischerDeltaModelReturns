# Gravity currents in three laboratory tanks

Begin with the articles, run sheets, reference implementations and units in
[the lock protocol](lock-study.md). This comparison adds a separate vertical
plane. A two-dimensional vertical slice can roll over. It cannot reproduce
lateral turbulence or the apparatus. Tank density relative to the receiving
fluid sets buoyancy. The Taiwanese density field is normalized by each
release's own depth average. Its initial maximum can exceed one.

Use the same private files and Python paths as the lock protocol. Use one
thread per job. Build the shared library in scratch. The displayed loop
includes every run, including the unfavorable combinations.

```sh
g++ -std=c++17 -O3 -fPIC -shared -Wall -Wextra -pedantic nose.cpp -o "$SCR/nose.so"
python -B plane.py
for lab in rome delft tai
do
    for n in 24 48 96
    do
        for arm in free limit twice loss walls
        do
            python -B overturn.py "$lab" "$n" "$arm"
        done
    done
done
python -B freeze_front.py
```

The leading threshold is primary. The speed is a least-squares slope on
the full early observation interval. The near-bed, column, tenth and
later interval checks keep the same clocks. Taiwan only needs the summary
per release. Rome and Delft retain trajectories as well. The Delft response
is an integral mass fraction divided by the initial dyed mass. Every 5 s
point in the two images represents one observation of the same run. The
scoring grid runs from 10 through 120 s. A shift of five seconds is a
sensitivity bound on the initial gate, never a fitted correction.

The final aggregator redirects the two older scratch summaries to all-*
files. Check the original Delft curve reads identically. In the integrity
table energy is the maximum computed total relative to its initial value
minus one. Tiny positive values remain in some early steps. Salt is a
normalized scalar inventory check and divergence is in inverse seconds.
The native layered equations and the slice are distinct. No regional
coefficient is selected from these tables.

