# Decision record • 30 December 2026

## Author instruction and scope

The author wrote in the current project conversation on 30 December 2026, Singapore time:

> I approve protocol-v3.2 ON CONDITION that you first make the single design change below as protocol-v3.3, all tests pass, and nothing else in the design changes. Keep all earlier tags and files.

Record this as conditional approval of the v3.3 amendment. The author's report of a completed independent check and the validation of its export are separate events. The export was unavailable at the time of this record. No independent decision, source value or personal annotation has been inferred.

## Decisions and reasons

1. **RQ2 history.** The level of a pooled local rate can change with the season and accumulated follow-up. Subtract the same-cutoff peer log odds from the local log odds after clipping each rate to [0.001, 0.999]. Later application uses the same transform on the paired frozen rates. Use raw r in a sensitivity only. The direct comparison with peers remains secondary. Never substitute zero for missing history.
2. **No other design change.** Reuse the v3.2 fitting functions for M0, the raw sensitivity, RQ3 and prior-only histories. Keep all row restrictions, blocks, maturity and receipt rules, shrinkage, weights, RQ1, RQ3 and Holm membership. Add block-by-lead accounting so the final eligible row count equals the sum of correct and wrong decisions.
3. **Seasonal diagnostic.** The author specified four calendar amplitudes and three district signal strengths. Use the original seed and repetitions, a cosine peaking in mid-August and the original null tolerance. Require no systematic null gain and clear gains in all positive-signal scenarios. The [control plan](CONTROL_PLAN.md) was fixed before simulation. A failed control or failed software check blocks development. The raw sensitivity cannot replace the amended primary term. Report the small losses under the null.
4. **Interpretation.** Early 2025 blocks have no usable history. One development year cannot fully separate district effects from seasonal effects. A matched peer rate can remove a common log-odds shift in an idealised case. Incomplete sampling, clipping and unequal local seasonality can still distort the contrast.
5. **Independent audit.** Apply the unchanged v3.2 source gate to 100 completed author decisions. If any row is invalid or at least two decisions are confirmed disagreements, stop and identify affected records privately. With a valid export and zero or one disagreement, the author authorises development without further approval once all other conditions hold. Do not put the export in version control.
6. **Development.** Decide weather in 2024 by the fixed rule, then generate 2025 out-of-time predictions, baselines, reliability, withholding, explanation stability and error-warning fits. Report negative results and the planned intervals. Label these analyses development. Never interpret a fitted warning score from that year as later performance.
7. **Preservation and release.** Add versioned files only. Use the existing approach of a one-time, parent-restricted snapshot workflow for the requested new tag. It requires successful CI for this push, verifies earlier tags and can only create protocol-v3.3. No changes to any earlier file, tag, website or schedule. No OSF filing, publication or submission. Keep 2026 outcomes sealed until all protocol requirements, OSF registration and the author's subsequent exact “UNLOCK 2026” instruction have been satisfied.
