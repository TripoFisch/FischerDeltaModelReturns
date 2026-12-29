# Following one dye cloud through a reversing tide

A release can pass the same bridge three times. The timing and direction matter if we want to estimate what fish encounter near a bank. This test checks transport with measured dye. It does not measure salt, toxicity, fish behavior or a real-time forecast.

In August 1965 the tide carried dye **downstream, back upstream, then downstream again** at Cherry Street near Seattle. A second release in September was observed through its first return. The [Caltech field study](https://thesis.caltech.edu/9180/) includes a map of a submerged bar, views of banks and wake pockets, and cross-sections showing the positions of instruments. Where the meter sits matters. A reading over deep water can be faster than the channel mean.

## How close were the historical reconstructions?

Each curve error is a time in minutes. It measures how far concentration would have to move in time, on average, to match the shape of the observed record after normalizing both curves. Peak error is the absolute difference between times of greatest concentration. Each of five sites in August and seven sites in September has equal weight within its date. An eighth September site had too little signal for the main comparison. Its results are [included separately](sep-paths.json).

|Reconstruction|August curve|August peak|September curve|September peak|Right passages at Cherry, Aug and Sep|
|---|---:|---:|---:|---:|---|
|Constant speed downstream|264|184|43|19|1 of 3 and 1 of 2|
|Apply the Cherry tide everywhere|392|335|160|131|1 and 1|
|Interpolate signed meter speeds|182|222|54|60|3 and 2|
|Adjust for meter location and depth|126|52|39|33|3 and 2|
|Infer flow from water storage alone|99|118|135|122|2 and 2|
|Use the fastest sampled profile to infer mean speed|73|128|29|89|3 and 2|

The fastest-profile calculation is a sensitivity. At a bridge with two velocity readings the study used their mean. Treating the recorded value as if it came from the faster location improved aggregate shape while often choosing the wrong peak. A constant current gave a small September peak error while missing the return entirely. Count arrivals, check their direction and inspect individual reaches alongside any average.

Using raw signed speeds put the first August peak at Cherry **64 minutes early**, the returning peak 44 minutes late and the next outgoing one 60 minutes early. The greatest concentration at East Marginal appeared almost ten hours early. The depth adjustment reduced that false early arrival but still left two significant peaks where the recorded trace shows one. The stage-only alternative reduced the East Marginal curve error to 16 minutes and lost the distinction between two peaks at Cherry. The September comparison exposed its weak transfer.

## Does more complicated mixing fix it?

Resolving two mobile paths at Renton reduced August mean curve error from 182 to 181 minutes, with a larger peak error. Assuming storage near both banks gave 172 minutes. Changing the upstream boundary clock or placing the bridge at the wrong distance mattered more. Small differences in geometric assumptions and gauge placement changed the outcome. Compare [the clock experiments](aug-inputs.json), [August cases](aug-summary.json), [September cases](sep-summary.json), [checks on model resolution](transport.md) and [observations and limits](methods.md).

The source clock and separation can be corrected independently of the simulated performance. The older proxy clocks of 10:48 and 08:51 gave August Cherry curve errors of 138 and 338 minutes against 107 with the observed upstream trace. Stretching the modeled reach so that Cherry was 13.2 km from Renton instead of 4.764 km increased that error to 456 minutes. These are controlled changes to a common test, separate from the [original prior experiments](../bay_fischer_lab_20261229/field.md).

On the August run with signed point velocities a net tracer mass of one passed Cherry. The summed downstream movement was about 1.95, and upstream movement returned 0.95. Counting all downstream movement would nearly double apparent material carried through the bridge. The observed shares of local exposure in the three windows were 59%, 25% and 16%. This simulation gave only 34% in the first window and overestimated the return. Correct direction does not establish the right concentration.

## Does a water budget help?

The [volume projection](projection.md) used five common surveyed sections. It improved mean August curve alignment from 184 to 47 minutes and eliminated the false early signal at East Marginal. But omitting each velocity gauge in turn exposed larger speed errors, and the reconstruction missed a faint rise in September. [A second approach](tide.md) recovered that rise using the travel of a tide between nearby meters. It still estimated the omitted currents worse than simple interpolation.

## Decision

Keep this as a historical test. Preserve station-specific reversal and point support in further trials. Do not import a nationwide multiplier, a single delay or a channel-wide storage fraction. See the [conservation follow-up](projection.md), [protocol](design.md), [field results](details.md) and [offline reproduction](reproduce.md).
