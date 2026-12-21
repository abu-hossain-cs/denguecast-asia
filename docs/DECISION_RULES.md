# Research decision rules

Source: P06 guide dated 20 December 2026, pages 3–4. The table preserves the original conditions.
See the [Stage 1 review](DATA_FEASIBILITY.md) for the current evidence.

| If you find | Then do |
| --- | --- |
| Malaysia weekly state data for 5+ seasons | GO with weekly state-level design |
| Malaysia recent years only in PDF bulletins | Extract with a tested script. If extraction errors exceed 2% on a hand-checked sample, use only the clean years. |
| Bangladesh weekly district data for 5+ seasons | Full cross-country design as planned |
| Bangladesh only monthly or by division | Model Bangladesh at division-month. Transfer at the coarser level and switch to the fallback title. |
| Bangladesh data unusable | Malaysia-only paper. Transfer test becomes state-to-state within Malaysia. Retitle. |
| Fewer than about 10 outbreak events per country | Keep alerts as a secondary analysis. WIS remains primary. |
| LightGBM no better than DLNM on validation | Use DLNM (or the ensemble) as the deployed model. Report the result honestly. |
| 90% interval coverage below 80% on validation | Add conformal recalibration before the locked test. |
| A study already does the same transfer with WIS | Narrow the novelty to what remains (for example the deployed, explainable platform) and rewrite the gap. |

## Applying the table

1. Link each decision to a dated source record or logged run. Record the denominator
   and the hand-check protocol for a PDF extraction audit.
2. Distinguish all reported dengue from haemorrhagic fever alone and from admissions.
   Document case definitions, time units and publication delays before comparison.
3. Write a separate GO, CONDITIONAL GO or NO-GO for each country in Stage 1.
   The researcher approves the spatial and temporal units before any design change.
   When the table has no matching rule, record the unresolved choice for review.
4. Keep the original title until the researcher approves a change. The guide's
   fallback title for a coarser Bangladesh analysis is *Probabilistic Climate-Informed
   Dengue Early Warning in Tropical Asia: A Leakage-Safe Evaluation in Malaysia
   with Transfer to Bangladesh*.
5. Use validation seasons for model and calibration decisions. Keep final test
   observations inaccessible until explicit release by the researcher in Stage 11.
