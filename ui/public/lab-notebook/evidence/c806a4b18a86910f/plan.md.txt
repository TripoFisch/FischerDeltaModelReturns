# Can we reproduce a river trial after the shared station reader changes?

Export the registered revision 4f1bd0c0d79e63fe02743f35cab918ae3843e292 into an isolated temporary directory. Before running the controls, require each source in the original registration to have the recorded SHA-256 digest. Repeat this check with the later observation-only ledger as a negative control. Require the original code to pass and the substituted ledger to fail. Never regenerate or change the registered hashes.

Run the original Feather branch and Vernalis checks from the isolated source with its own Python search path. Compare the source inventory with the private pre-issue checkout used for the scheduled locks. A change to one signature prevents replay until the original is recovered.
