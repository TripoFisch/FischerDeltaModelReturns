# Software and numerical checks

December 28, 2026. The independent research entry point reproduced all six saved prediction matrices exactly. The raw signed budget residual divided by the initial inventory was below 4.5 × 10⁻⁸ in the revised runs. The frozen control water digests matched. Five records contain 1,344 quarter-hour estimates per station and the final one contains 1,328.

The broader repository tests were run in an isolated working directory with the v2.1.3 native extension and the local validation changes. The fish import tests use pandas 2.3.3, pyreadr 0.5.4 and openpyxl 3.1.5. The first run skipped those seven tests. The final run included them. This covers code behavior. It does not test observed fish abundance, other regions' forecasts or browser rendering.

[Commands and input locations](reproduce.md) · [Dependencies and hashes](receipts.json)

## Final results

```text
........................................................................ [ 10%]
........................................................................ [ 20%]
........................................................................ [ 31%]
........................................................................ [ 41%]
........................................................................ [ 51%]
........................................................................ [ 62%]
........................................................................ [ 72%]
........................................................................ [ 82%]
........................................................................ [ 93%]
................................................                         [100%]
696 passed in 163.03s (0:02:43)
.........                                                                [100%]
9 passed in 0.67s
All checks passed!
```

