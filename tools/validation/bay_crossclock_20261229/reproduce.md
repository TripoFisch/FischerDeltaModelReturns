# Reproduction and conventions

## Public audit

Run `python quickcheck.py` in this directory with Python 3.11 or later. The public check uses the standard library, SHA-256 verification, section checks and trajectory accounting. [The identity ledger](sources.json) includes earlier solver and experiment inputs. [The run log](checks.txt) reports compiler and interpreter versions.

## What is compared

At a boundary edge let h be average endpoint depth and u the inward normal speed multiplied by edge length. Between archived states 0 and 1 let s be fraction of elapsed time. The product of separate linear blends is the direct transport blend minus s(1−s)(h₁−h₀)(u₁−u₀). Integrate this quadratic over the full interval, retaining the original endpoint residuals separately. For an absolute volume sum, split each contact’s quadratic at any roots inside the interval. A dry interface is unsupported. All contacts tested here stayed wet even though the full Bay can have dry nodes.

The section comparison uses the native product of means and the [registered budgets](crossclock-volume-plan.md). The six restored opening traces use four-point Gaussian quadrature across the sloping edge, with a degree-six endpoint velocity and linear depth. Each opening’s normal velocity is constant along the edge at stored times. Interior transport is checked with the mapped axis, a uniform lattice and the quadrature points. This distinction matters when averaging pointwise velocity projections.

For [the continuous alternative](crossclock-coherent-plan.md), call the local and mean depths at endpoint i respectively hᵢ and Hᵢ, and the section’s outward velocity uᵢ. The extra normal transport at the first node of the opening is

    s(1 − s)(u₁ − u₀)(h₀ H₁ − h₁ H₀) / ((1 − s) H₀ + s H₁).

The second node has the opposite value. Assign a unit correction in this direction and scale it by the expression above. Set vertex potential values to zero. Solve for the gradients at each end, requiring no extra normal flow on adjacent shores. On each of three centroid subtriangles a cubic polynomial has ten coefficients. Endpoint values and gradients, interior agreement at the centroid and midpoint normal derivative conditions give thirty constraints per triangle. Local coordinates are translated and scaled to reduce conditioning error. The rotated gradient supplies the transport update. Centred differences at internal points, independent edge samples and the [reversal checks](crossclock-trace-plan.md) test the reconstruction.

## Numerical replay

Use [the earlier setup](../bay_impedance_20261229/reproduce.md) and the private geometry and moving pressure solutions in [the previous handoff workflow](../bay_passage_20261229/reproduce.md). Use only the named private archives. Leave their directories intact. Use one CPU, one BLAS thread, 3 GiB and LF files. Set IMPEDANCE and IMPWORK to the earlier source and private impedance directories. Keep PASSAGE, PASSWORK and the earlier environment variables. Add those study directories and this one to PYTHONPATH. Set ST to an empty private directory named crossclock containing a lab subdirectory. Run in a new directory named bay_crossclock_20261229 with all Python files, the C++ source attachment, plans and .sha256 files.

1. Run `python section.py` for the 31-contact ledger. Then `python trace_data.py` reconstructs the six local velocity polynomials and streamfunction coefficients from known endpoint solves. `python shared_trace.py` independently repeats the construction and checks edge continuity and budget.
2. Compile the [first-cell integrator](first_path.cpp.txt) in that private setup and run the [registered trajectory checks](crossclock-travel-plan.md).

```sh
g++ -O3 -std=c++17 -Wall -Wextra -Werror -shared -fPIC -x c++ first_path.cpp.txt -o "$ST/solver.so"
python travel.py
python quickcheck.py
```

3. The private reference file crossclock-research-archive.tar.gz has SHA-256 `e5dcd2303c212c9bf5fc18460de52c5cb9861ce037f831be435c6d141e3c5836`. Its [inventory](bundle.json) identifies four coefficient and four path arrays. Keep them separate when regenerating. In each path array the twenty columns are direction, slack time or interval end, signed initial speed, exit type, elapsed time, side indicator, twelve barycentric weights at 1, 7.5, 30 and 300 seconds, initial normal distance, and index opposing the opening. Exit type zero means resident, one means return, and two means another side. Missing rows have no temporal neighbour. An exit ends all later position samples.

Time steps are fixed fourth-order Runge–Kutta with bisection on steps ending outside the cell. A departure followed by return entirely within one step could go undetected. Step halving, analytic manufactured displacements in both directions and a known reversal and return test constrain this risk without eliminating it. No extension beyond the first cell is made.
