# Does a model that rarely shows water actually locate the low channel?

Registered 2026-12-30T16:48:46.214787+00:00 on the 2.1.5 research tree.

Does predicted wetness overlap measured water in the fresh low-flow scenes, or does the tiny total score gain disguise an almost dry simulation?

Use the earlier 25 selected 2020 to 2022 scenes as an already viewed transfer stress. Use the frozen labels without rescreening or training. Separate ordinary scores from water recall, intersection over union, balanced accuracy, predicted-only water and missed water. Compute both cumulative counts and unweighted daily medians for the two optical classifiers. Compare dry everywhere, frozen connected terrain, inferred contact, static water and the measured canal corridor.

Place the section trained on the 27 earlier near-gauge visits symmetrically about the mapped channel as an idealized water ribbon with measured width. This is a single low channel, not a flood route. Keep widths conditional on earlier observations and reject stage extrapolation. Compare the independent monotone width, rectangular width and the fitted section, plus unbuffered centreline contact. Keep levee barriers and require at least half the nominal 30 m pixel area wet. Test stability under a single 10 m cell movement east or west. Restrict the evidence to label agreement with a two-pixel cloud margin as a third diagnostic.

Require at least eight valid scenes over two years. Prefer a predictor only if it beats terrain and static water for both optical tests in pooled errors, water intersection over union and balanced accuracy without the best gain, and keeps that advantage under both 10 m shifts. Do not train a new location, width factor or threshold on these data.

Wet fields, water management, glare and wet vegetation can all disagree with surveyed channel geometry. A centreline offset does not prove a change in location or flow. The later scenes were already seen when this diagnostic was proposed.
