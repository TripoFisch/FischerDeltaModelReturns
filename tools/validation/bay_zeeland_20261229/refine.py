"""Validate the best qualifying graph on its own doubled resolution."""

import branches
import flats
from harness import save
from qualification import GRAPHS, candidates, order, refinement
from trials import suite

if __name__ == "__main__":
    # Only the highest-ranked native geometry needs to face an independent
    # alternative. If the top option fails, report and challenge the next.
    selections = order(candidates(GRAPHS))
    summary = []
    for j, item in enumerate(selections):
        group = item["group"]
        layout = group.removesuffix("wet")
        label, gate = item["name"].rsplit("_", 1)
        design = branches.tests(layout, 750)[label]
        execute = flats.run if design[1] else branches.run
        tighter = f"refined{j + 1}"
        suite(tighter, {label: design}, runner=execute, gates=(gate,))
        check = refinement(item, tighter, item["name"])
        summary.append({"coarse": item, "fine": check})
        save("refinement", summary)
        if check["full_series_pass"]:
            break
    print(summary[-1])
