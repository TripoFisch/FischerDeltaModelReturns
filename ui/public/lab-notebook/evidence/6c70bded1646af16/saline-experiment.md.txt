# An inventory tracer for the Delft tidal channel

Start with delft-study.md and delft-flow.md. Generate the repeated hydraulic period at each spacing first. Compile with `g++ -O3 -std=c++17 -Wall -Wextra -pedantic -fPIC -shared return.cpp -o "$SCR/return.so"`. With that library use these arguments, in order, then run `python -B tag_stats.py`.

```sh
python -B saline_return.py 500 8 6 1 0 0 48 ALL
python -B saline_return.py 250 8 6 1 0 0 48 check
python -B saline_return.py 250 8 6 2 0 0 48 check
python -B saline_return.py 500 8 4 1 0 0 48 ALL
python -B saline_return.py 250 8 4 1 0 0 48 check
python -B saline_return.py 250 8 4 2 0 0 48 check
python -B saline_return.py 500 8 3 1 0 0 48 ALL
python -B saline_return.py 250 8 3 1 0 0 48 check
python -B saline_return.py 250 8 3 2 0 0 48 check
python -B saline_return.py 500 8 6 1 0.25 0 48 ALL
python -B saline_return.py 500 8 6 1 0.25 1 48 ALL
python -B saline_return.py 500 8 6 1 0.5 0 48 ALL
python -B saline_return.py 500 8 6 1 0.5 1 48 ALL
python -B saline_return.py 500 8 6 1 1 0 48 ALL
python -B saline_return.py 500 8 6 1 1 1 48 ALL
python -B saline_return.py 250 8 6 1 .5 0 48 check
python -B saline_return.py 250 8 6 1 .5 1 48 check
python -B saline_return.py 125 8 6 1 0 0 48 check
python -B saline_return.py 125 8 6 2 0 0 48 check
```

The arguments are nominal spacing, layer count, momentum law, time subdivisions per hydraulic input, mouth storage ratio, isolated layers flag, observation periods and case group. The check group uses cases 1, 4, 7, 13, 17, 18, 25, 30, 31 and 35. The finer clock holds each recorded carrier flux constant over its subdivisions. It checks transport stepping alone.

Start the tag after convergence. Label only salt inside the channel. Give the returning external water the tag fraction it actually carries. The variable called returned is cumulative inflow of old salt divided by initial salt. Recrossings count each time. It is not a probability. Section levels are zero-based from the surface downwards. Column sums give integrated salt flux per unit width. The timing of peak departure samples within the tide. The time integral uses trapezoids over period ends, stops at 48 tides and counts time back inside after reentry. It is a restricted inventory time. It is coarse where the first tide almost empties the channel. Use the end-of-period fractions for that comparison.

The optional exterior volume is zero, one quarter, one half or one times the positive integral of tidal discharge relative to the cycle mean. Initially using positive net inflow in the pilot gave a vanishing storage volume under through-flow and failed the boundedness guard (-11). The oscillatory convention fixes that degeneracy without reference to measured reach. A single well-mixed volume shares all outgoing salt. The separate version stores the layer outflows independently. In each, net water replenishment at the far face carries marine salt in, or the current stored concentration out, with the corresponding tag fraction. This tests unresolved recirculation with boxes. There is no resolved offshore wave or measured return time here.

