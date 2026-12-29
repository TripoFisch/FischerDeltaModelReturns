# Straight-channel comparison after the tidal dock tests

Use the [experimental setup](delft-study.md) and [entrance rules](dock-guide.md). Compile with the guest compiler and C++17 in private scratch. The two additional controls share the same density forcing and vertical diffusion as the eight-layer arm 6 in momentum.cpp. Each scheme changes the entrance response or the transport of along-channel momentum. Keep all experimental settings and both length thresholds, including the three missing minima. All positions are in prototype metres.

```sh
for source in rigter momentum control_momentum; do
  g++ -std=c++17 -O3 -Wall -Wextra -pedantic -fPIC -shared "$source.cpp" -o "$SCR/$source.so"
done
python -B rigter.py
for n in 500 250; do
  python -B rigter_depth.py "$n"
  python -B momentum.py "$n" 8 6 1
  python -B crosslab.py "$n" 14289
done
```

The arm field of a cross file encodes the supplemental mechanism, not the mixing law. A positive dmax in the file indicates over-penetration at the farthest reach. Subtract the measured minimum similarly for dmin. The statistics are the mean of absolute discrepancies for each separate response, over distinct physical settings. Swing is maximum minus minimum. Center is the simple midpoint. A periodic result only establishes numerical settling. This study compares measured responses on an already explored tank and does not measure forecast skill.
