"""A ROMS model's output as a 2D mesh reach (issue #113): its curvilinear grid
read from the model's own files (`grid`), each water cell split into two
triangles (`mesh`), and its fields put on the triangles' nodes (`fields`).
Model-wide: any ROMS model can be published this way; the box cut from it and
the reach it joins are the region's."""
