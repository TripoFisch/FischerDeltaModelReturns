# How much did channel shape add?

This diagnostic was planned after the main comparison showed an improvement for the smooth rule over the issued forecasts and a much smaller advantage over using storage alone. Antioch and Emmaton contributed the two largest changes. This check uses the same data and cannot provide independent confirmation. Keep the original decisions and metrics.

Compare the smooth rule against the issued estimate, identical storage on every supported forecast, a common half delay and half storage mixture, and the same width-to-depth ranks reversed. Allow all comparator changes only on the very same supported forecast points as the smooth rule. On unsupported points all versions retain the original forecast. A separate sensitivity uses only sites with agreement between the archived element and the configuration on every selected start.

Compute the mean station root mean square error for each alternative, using every conductivity site, dropping each site in turn, dropping each publication date in turn, dropping Antioch and Emmaton together and dropping those two plus the original two focus sites. Report benefits in µS/cm, with a positive number indicating a lower error for the smooth rule.

Treat a geometry-specific advantage over uniform storage as unresolved if the mean advantage disappears when removing any one publication date or station on either lead day, or if reversing the ranks performs as well. Retain the two-day trial as evidence for a timing and storage response if appropriate. These stress tests cannot authorize a solver change.
