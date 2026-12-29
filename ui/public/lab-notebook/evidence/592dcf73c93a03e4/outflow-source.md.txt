# Source transport on the same public water years

The [planned comparison](shoal-outflow-plan.md) remains unchanged. The official CSV links redirect to a California open-data bucket. The verified HTTPS request for the 2021 resource returned HTTP 403. Acquisition stopped without reading a table. The state-wide catalogue and the originating agency use different record identifiers. [The DWR metadata](dayflow-store.json) confirms the four precise agency resource IDs and names are available independently as public DataStore tables.

Use the agency’s standard DataStore endpoint for each of those IDs. Limit to 380 rows and 1.5 MB each, exclude redirects, require the full record count and keep the raw responses outside Git. Recheck schema and date bounds before interpreting rows. Filter to calendar 2021, 2023 and 2024 before any analysis. No 2025 water year. Record metadata, accessed time, byte counts and checksums. This changes the encoding of the same resource. Hashes are specific to the JSON response.

The original file retrieval errors remain visible in [the initial receipt](dayflow-requests.json), [the recorded agency redirect](dayflow-public.json) and [the 403 response](dayflow-verified.json). No agency credentials are used.
