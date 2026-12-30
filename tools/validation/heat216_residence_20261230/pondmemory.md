# Does pre-issue exchange leave a temperature anomaly in storage pools?

Registered 2026-12-30T16:34:48.653743+00:00.

Can a thermally consistent starting state account for the temperature losses from turning on pool exchange only after launch?

The downstream channels carry temperatures accumulated during the earlier simulation. A pool initialized without a surface term also has that history. The first trial switched the atmosphere on at issue and improved daily changes while worsening temperature levels. Estimate the missing pool heat through the earlier restart window before allowing this heat to flow downstream.

Start only at the existing earlier thermal restart, when archived observations are still confined to initialization. Preserve the original channel, link and pool trajectories through the previous step at issue. Maintain a separate pool heat anomaly on the stored water. Exports remove the previous anomaly in proportion to their integrated treated volume. Incoming water retains the archived temperature and receives no extra heat. Apply the same atmospheric flux to the resulting perturbed pool state, using the measured model volume and reconstructed surface after advection. At issue place the remaining thermal inventory in that pool alone and record it explicitly as an initialization increment. Carry the primary [pool surface process](pondflux.md) unchanged after issue. Require closure of the earlier hypothetical storage, export and atmospheric balance, the added amount at launch, and the simulated post-issue water inventory. Do not alter any channel temperatures, forcing times or measured observations before launch.

The first alternative introduces the stored release alone without ongoing pool heating. The second neglects export of the earlier temperature anomaly but retains inflow dilution. Keep the same seven open starts. Reject runaway storage, nonfinite temperatures, near-dry pool heating or any failed heat budget. Require gains over earlier controls and the cold pool start at both temperature levels and the earlier event safeguards. No estimated export may be treated as an observed thermal contribution.

See [shared controls and decision criteria](design.md).
