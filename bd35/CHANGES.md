# What changed from v3.4 to v3.5

**Approved by the author on 30 December 2026, after the 2025 development results and before access to 2026 outcomes.** The amendment is outcome-informed. The original predictions, reference data and previous records remain unchanged.

| Topic | v3.4 | Approved v3.5 |
|---|---|---|
| RQ2 training | Earlier mature blocks in the same year, 6,208 eligible decisions | All mature 2024 out-of-time pairs establish one history per district and lead for all 8,512 eligible 2025 decisions. Freeze the coefficients and use 2025 history later. |
| Why change | Expanding support could encode the calendar | Prior-year estimates are fixed through the following window. Report the centred diagnostic. Keep the same-year fits as sensitivity only. |
| Pooling | Strength 8, separate clipping, log-odds difference | Unchanged. Keep the same benchmark, training scaler recipe, penalty, weights, maturity and support checks. |
| Stability across years | No named transfer statistic | Secondary Spearman correlation between district error rates at each lead with paired calendar blocks within years and independent draws across years. |
| Withholding | Update support at each block start in development | Main deployment analysis freezes support and rates using the previous complete issue year. Retain the 48 of 8,512 within-year diagnostic separately. |
| RQ1 | Ensemble versus persistence on log WIS | Sole primary unchanged. LightGBM versus persistence on log WIS joins the three existing Holm members after inspection of 2025 results. |
| Alerts | Emphasis on ensemble | Pair its alert counts, errors, sensitivity, false alarm fraction and Brier with persistence. Report July to September by target month and separately by issue month. No recalibration. |
| Controls | Within-year training and later scoring simulations | Three synthetic panels, four seasonal amplitudes and three district signals. All 12 cells had to pass before proceeding. |
| Reproducibility | Development freeze | Reuse saved predictions, lock error-model parameters and add a gated evaluation command with a 2025 replay. No reserved analysis has been run. |

The event definition, lead weeks, forecasting models, forecast fits, 2024 weather choice, 2025 scores, RQ3 analysis, abstention thresholds and 2027 separation are unchanged. The 2026 analysis is retrospective. Data are already public in part. No prospective status is claimed.
