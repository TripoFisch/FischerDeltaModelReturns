# From the A8 feeder to San Francisco’s tide gauge

An experiment for Sturgeon 2.1.3, 29 December 2026. No release or public forecast changes.

**A heat budget helped in the slough and at Alameda. It hurt at San Francisco.** The best older control held the starting water anomaly and added a quarter of a filtered air-temperature change. Our new trial let incoming sunlight and air heat the water column while exchange with surrounding water carried heat away. At each site the only temperature observations available for fitting came from the 14 days before launch.

The surroundings were represented by the local fitted background temperature plus the starting offset decaying over one week. The exchange time was three days. These are experimental assumptions. No inlet temperature or exchange rate was measured. This version ranked first among physical candidates at Alviso. It was then tested unchanged against the unopened San Francisco and Alameda water archives.

| 14-day forecasts | Earlier control | Heat plus exchange | Difference |
| --- | ---: | ---: | ---: |
| Both Alviso thermometers | 2.160°C | 1.282°C | 0.878°C lower |
| Both independent pier thermometers | 1.106°C | 0.990°C | 0.116°C lower |
| San Francisco alone | 0.900°C | 1.185°C | 0.285°C higher |
| Alameda alone | 1.275°C | 0.753°C | 0.523°C lower |
| November at both piers | 1.114°C | 0.735°C | 0.379°C lower |
| March at both piers | 1.099°C | 1.186°C | 0.088°C higher |

Each error is the square root of mean squared temperature differences on matched readings. The station groups contain 10,699 and 10,593 valid quarter-hour target bins. They share only four forecast starts, all at 00 UTC, on 15 and 29 November 2016 and 15 and 29 March 2017. The 21,292 matched bins are correlated. The weather is a GEFS retrospective forecast generated later. These tests cannot establish how an actually issued model performed.

## Why keep the current model?

* At San Francisco on 29 March, the registered transfer rose from 0.776 to 2.011°C. That loss alone exceeded the 0.1°C allowance. Dropping the 15 November start also reversed the pooled pier gain.
* The Alviso slough result on 29 November rose from 0.869 to 1.865°C. Error in warm exposure across the Alviso sites increased by 82 degree-hours, despite the overall improvement and better cold exposure. The water never exceeded the 24°C indicator in these windows. The exposure statistics use each launch's prior temperature deciles.
* A simpler equal mixture of the slab and earlier 48-hour control reached 0.896°C at the piers. It ranked first only after opening those observations. Its spring loss remained.
* The two-metre heat budget on its own did worse than the older control. Neither these results nor a wet triangle support an operational choice of a two-metre mixing depth. Advection from the ocean and prior water history are plausible explanations to test.

The [Alviso results](development.json) record all original and alternative methods, sensitivities and ranking. The [pier transfer](transfer.json) records the same calculations after freezing that ranking. [Independent tests](audit.json) retain all paired gains, losses, warm and cold errors and omitted-start checks. [The preceding study](../bay_seasons_20261229/README.md) describes the weather files and approved water observations.

## Shorelines and entry points

The San Francisco and Alameda gauge coordinates fell in connected water at all 16 test stages and on all three grids. Hydraulic depth at San Francisco varied from 5.58 m on the original grid to 4.54 m on the finest. Alameda changed from 6.66 to 8.06 m. These are interpolated mesh values. Sensor height, stratification and heat capacity can differ.

Neither Alviso thermometer was inside the mesh. The nearest connected triangle was 50 m from the main slough station and 685 m from the feeder station. On the feeder's direct line only 19% of samples were in mapped water. The [route comparison](corridor.json) found a continuous, much less direct path curving alongside the embanked ponds toward the town. It followed 987 m with four-neighbor movement and 797 m with diagonal movement where the photograph and mapped water agreed. Those numbers describe the pixel grid. A diagonal can cut corners and neither distance establishes an actual hydraulic length.

The two models need different follow-ups. The temperature calculation should handle different exchange with ocean water at San Francisco. The geometry needs a surveyed branch pointing toward the A8 feeder, with its gate and other basin exits checked before changing any connections.

See [the aerial inspection](observations.md), [model geometry](geometry.json), [station clocks](clock.json), [input identities](sources.json) and the [replay guide](reproduce.md).
