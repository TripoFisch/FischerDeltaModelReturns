# Can we see a real movement difference above the random choices at forks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-draws-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

By the end of a tide even two samples of the same model water can give quite different track counts.

## Question

Can we see a real movement difference above the random choices at forks?

## Method

Compare matched and independent random seeds and use cross-products between runs to separate between-method differences from random scatter.

## Measured

Compare five-minute solver output with reduced time histories on three previously checked development starts.

## Results

At hour thirteen the original reference differed from itself by 20.24% across fine bins when random seeds differed. That is close to the 20.23% for the straight reconstruction compared against an independent reference seed.

Pooling six seeds reduced the ordinary fine difference from 24.34% to 14.90% and the straight reconstruction from 19.01% to 9.15%. The advantage in squared distance survived all seed omissions in only five of the six groups for both resolutions.

## Physics

A reversal can send water back toward a different branch. The branches need consistent flows and a shared clock to carry water through a junction.

## Prediction

No field forecast skill is inferred.

## Decision

Keep independent draws and the signed cross-product estimate alongside matched seeds. Do not promote on paired movement alone.

## Limitations

Random numbers can reach different parcels after a tiny change at one fork. Estimates of squared distance can fall below zero in finite samples.

This tests numerical consistency. Forecast improvement remains unverified.

## Reproduction

Follow the methods to check the summaries or repeat the encoded transfers and native releases using the three verified water histories.

## Record history

- 2026-12-30 · Registered before inspecting the comparisons.
- 2026-12-30 · Keep independent draws and the signed cross-product estimate alongside matched seeds. Do not promote on paired movement alone.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-draws-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-tide-draws-20261230.json)
