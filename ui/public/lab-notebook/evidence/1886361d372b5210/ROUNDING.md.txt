# Numeric follow-up

During the first full run the equal-end stress test triggered the independent float32 bracket guard at 51 coastal samples. Other evaluated candidates stayed within the expected two neighbours. The failed trial is available separately. In the extreme case the original current was negative and the result positive. A Python scalar minus an array-library float32 scalar produced another float32, first rounding the difference and then rounding the updated current.

Before rerunning, compute both terms in double precision and bypass a proposed rounding move whenever adding its stored difference would not recover the requested neighbouring value. Test signed reversals and near cancellation. Preserve the same physical method, gates and time window. Check the optional publisher against the previous accepted candidate in addition to repeating the complete stress series.
