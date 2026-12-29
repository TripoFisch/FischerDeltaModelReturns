# Test a three-channel junction

Use the Sturgeon 2.1.3 research build and the frozen
[physical section summaries](flume-sections.json). The flume
case reads no station archive. Set `MC` to an isolated working
directory. From the study directory run

```sh
python -Bu flume_one.py controls
for name in low med high compare
do
  python -Bu flume_one.py "$name"
done
```

The outlet labels are from the source's X and Y axes. The main runs
in the negative X direction. Width averages are used at the controls.
The solver starts at rest. Both outlet levels diverge symmetrically
from their common mean while total inflow rises over ten seconds.
The reported split is the outlet discharge averaged over the final
ten simulated seconds divided by prescribed inflow. Negative main
flow means that the modeled tail supplies water instead of receiving
it. Conservation does not prevent this artifact.

The control `level` retains the native pressure balance. The
`deflection` test adds one head of branch velocity. The `jet`
limit follows the ideal sharp-slit contraction π/(π+2) derived from
free-streamline theory. See the
[University of Texas introduction](https://farside.ph.utexas.edu/teaching/336L/Fluid/node89.html)
and Bird, Stewart, Lightfoot and Klingenberg, *Introductory Transport
Phenomena* (2014), discussion of a sharp-edged orifice. This is a
sensitivity bound on a branch intake. The experiment did not measure
a contraction of that size.

Every result retains outlet signs and convergence, even where an
unphysical reversal makes the absolute error uninterpretable.
An impossible throughflow is never assigned zero error or
silently removed from model selection. The 6.61 and 6.62 mm
stage figures compare section means across all eight non-control
positions within each setting and then average across the three
settings. The three apparatus conditions are distinct settings,
not independent facilities.
