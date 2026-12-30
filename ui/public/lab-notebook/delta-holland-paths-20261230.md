# Which route brings sediment to Holland Cut at junction 102?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-holland-paths-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Channel 121 supplied over half of the simulated sediment entering Holland Cut through junction 102. Much of the error linked to that channel also depended on how much mud Franks Tract held back. Treat the two as connected.

## Question

Does the same route deliver most of the water, most of the sediment and most of the modeled error?

## Method

For every step in the transport solver, record water and sediment moving in both directions through four channels and the Franks Tract opening. Track all seven openings to Franks Tract. Compare each path's share of material sent into Holland Cut with its net exchange over the tide.

Replay all eight combinations of erosion on channels 120, 121 and 264. Keep the water, initial state and settling fixed. Change only whether a channel may return deposits from the bed after the start. Attribute changes in squared error around 25-hour means by restoring the three channels in all six orders.

Compare the archived channel paths with mapped water and the California Department of Water Resources elevation grid. Test how much sediment reaches Holland Cut if Franks Tract keeps all its settled mud, first alone and then with erosion also suspended on 121.

## Measured

Use historical turbidity measured by five stations and converted to estimated suspended sediment with existing regional relationships. Match 17,745 readings, including 3,892 at Holland Cut. The 2026 replays begin October 18, November 2 and November 19. The first two cover 14 days and the last covers 332 hours.

Prioritize a branch for field study if it adds short-period squared error averaged over activation orders, does so when restored last, and disabling it lowers mean absolute and root mean square error at Holland Cut on every date. Report any station losing over one percent on either error.

## Results

Of the material routed to Holland Cut from junction 102, channel 121 carried 53 to 60 percent. The Franks Tract opening supplied 24 to 30 percent, channel 264 about 16 percent, and channel 120 less than one percent. Net flow alone was misleading. The pool took in water over each period at this opening while sending out more sediment than it received there.

Channel 121 accounts for 72 percent of the additional squared error around 25-hour means when the three beds resume erosion. The rest comes from 264. Channel 120 never reaches the erosion threshold. Both 121 and 264 meet the rule for further field investigation.

Suppressing erosion on 121 cut Holland's root mean square error from 1.80, 3.77 and 3.12 to 1.07, 2.25 and 1.39 mg/L. Holding the latest optical estimate still did better at 0.56, 0.82 and 0.51. The intervention hurt Rio Vista twice and Old River once.

When Franks Tract retained its deposits, 70 to 82 percent of the short-period error reduction from pausing 121 disappeared. Combining both interventions drove the average sediment level below field estimates in all three periods. The combined test made five station-periods worse by more than one percent.

Along 121 three terrain profiles near junction 102 span 130 to 190 metres below the zero elevation cut. On the next five sections the water extends at least 600 metres on one side into shallow terrain. A single nominal width of 280 metres does not capture that transition.

## Physics

Material can return to Holland Cut through the pool directly and through channels that share openings with it. In these replays the same change in pool retention strongly affects both paths.

## Prediction

A severe pause in sediment release improves the local estimate but still loses to holding the latest measurement. Every intervention that improves Holland Cut also makes another site worse.

## Decision

Keep the current settings. Test separate deep flow and shallow storage on the 121 and 264 sides of Franks Tract, accounting for water and sediment once. Seek measurements on both sides of junctions 102 and 232 to distinguish return from local erosion.

## Limitations

The flows, sediment transfers and bed stresses are simulated. Actual cloudiness readings at one depth can depend on equipment, particle size and mixing across the channel. No laboratory sample established the concentration at an opening. Repeated passages can count the same sediment more than once.

The pool test was deliberately severe and allowed no return from the bed. Wind and current could remobilize real deposits. A mapped overlap cannot establish whether channel and pool storage are counted twice.

These are three historical replays with revised inputs and shared observations. The opening and interaction tests followed the initial results. The final period is shorter, Old River has a gap, and optical timing is uncertain when the measured tidal signal is weak.

## Reproduction

Use the study guide and checksums to reproduce the eight channel combinations, signed budgets, retention tests and map. Repeat the eight synthetic checks and verify the three original replays against their earlier concentration hashes.

Freshly rerunning November 19 without erosion on 121 and the October 18 combined test reproduced the saved arrays and sediment accounts exactly. All six numerical reports and the map regenerated byte for byte.

## Record history

- 2026-12-30 · Registered the signed opening budget, the eight bed combinations and the physical controls before running any new interventions.
- 2026-12-30 · After checking control flows, registered a Franks Tract retention test, cell stress audit and review of archived terrain.
- 2026-12-30 · After the separate interventions, registered a joint sensitivity to check how much of the apparent gain was shared. Kept the original model.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-holland-paths-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-holland-paths-20261230.json)
