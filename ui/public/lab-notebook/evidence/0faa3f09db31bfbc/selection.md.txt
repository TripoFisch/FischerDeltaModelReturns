# Frozen transport choices

## Middle River

The water in Railroad Cut (258–259) can move about one channel volume
during an ebb. In the December 9 development trace the pulse arrived at
the fork just as flow reversed. The [DWR field report, figure 2.2.2-42](https://mavensnotebook.com/wp-content/uploads/2024/06/EDB-Effectiveness-Rpt_2021-2022_June2024.pdf#page=124)
describes a late-ebb conductivity signal and tidal exchange with Old
River. It does not give our bank fraction. Use a separate slow part of
each existing wet volume. Estimate its share as one minus the previous
25-hour minimum volume divided by the mean, bounded between 0 and 0.5.
Drawdown releases water, filling takes water from the mobile core. Relax
the difference towards the conserved mean over six hours. Report the
whole-channel mean, including bank water. No change to the hydraulic solve.

Faster delivery alone raised the background at Victoria Canal. Its
starting correction previously attenuated across a reach where background
conductivity was nearly uniform. Extend the corridor through 152 and
153 to the next junction, retaining a gradual decrease with distance.
On six December 5–10 morning and six evening starts the short Middle
River RMSE was 13.57 µS/cm for the deployed model, 8.92 with a 40 km
decay length, 8.84 with 75 km and 10.06 without decay. Use 75 km. It
also reduced 48–119 h error at Middle River from 13.21 to 10.53 and
Victoria Canal from 18.53 to 15.70 on the morning issues. This is an
empirical covariance length, not a travel distance.

## Rush Ranch

The First Mallard inventory change ended abruptly at junctions 421
and 425. Less salty water entered 491 from 425 and reached Second
Mallard first. Smooth this transition across channels 515 and 522.
Use the same bounded residual for their adjoining ends, decreasing
linearly to zero at the far ends, evaluated at cell centres. Charge
these changes to the initial inventory. Leave the salt in 523 alone.

For the long western approach (522) estimate the longitudinal mixing
length as the RMS deviation of signed channel speed from its previous
25-hour mean divided by the semidiurnal angular frequency (period
44,712 seconds). Keep the supplied length as a floor. Limit the new
contribution to a quarter of the reach length. Use the ordinary
dispersive flux proportional to absolute flow. This is a closure for
unresolved mixing in a reversing channel. For regional context see
[Siegel et al., physical processes, pp. 1-29–30](https://sitesproject.org/wp-content/uploads/references/REF21/_Ch11_AquaticBiologicalResources/Siegel_et_al_2010_Tidal_CM_Chapter_1_Phys_Proc.pdf#page=27).
Both this closure and the bank exchange are hypotheses to test.

On the odd development mornings, extending one end with this mixing
length reduced the long salinity RMSE from 1.038 to 0.724 PSU.
Extending both gave 0.681. On the even mornings the same comparison
was 1.032, 0.780 and 0.731. A larger fixed dispersion without the
initial gradient hurt Hunter Cut early. Keep the two transitions and
the tide-based estimate. No new readings are used.

## Replay

Use the [original issue list and snapshot rules](../twentyfifth/).
Run these two changes independently and test their combination. Keep
all results, including any failed candidate. Use [the same decision
rules](protocol.md) at the published precision of the raw data.
