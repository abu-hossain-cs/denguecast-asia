# Bangladesh v3 · decision log

## 29 December 2026 · scope and preservation

The new brief supersedes the two-country plan. Preserve main, its three protocol tags, existing working files and public site. The unfinished review is archived on archive-two-country at the archive-two-country-snapshot tag. The Bangladesh branch starts at main 75787ad. New work lives separately under bd3. This is a proposed replacement study. Approval for earlier protocols does not apply to it. Use public sources only, never fit a model to actual observations before v3 approval and withhold the 2026 values. No health page will be deployed. Existing decision history remains in docs/DECISIONS.md.

## Before reading the development panel · audit plan

* Treat the reporting hospital's district as the unit. Keep city and non-city Dhaka for diagnostics, combine for the 64-district analysis only with both components present. Test disjointness and avoid adding an already inclusive division. Use new_total_24h only. A seven-day sum requires seven valid observations. Use Saturday through Friday, Asia/Dhaka. No automatic imputation.
* As an initial volume screen, use only complete weeks fully in 2022–24, at least 90% complete, 30 nonzero weeks and 10 weeks with five or more reported hospital admissions. Also report stricter support. This does not certify predictive reliability. Pool estimation across districts. Withhold unsupported local grades. No data-driven change of the volume rule.
* For source comparison select 25 district-days per year, spread across quarters and all divisions and covering all districts, including Dhaka components. Use deterministic seed 29501. Sample days with a district table and an official PDF URL. Record retrieval or layout failures, keep a reserve within stratum for unusable sources only and never replace discrepancies. Compare the printed new 24-hour column against the target field, combining the two Dhaka components. Require fewer than two discrepancies in 100 readable comparisons. Report 95% uncertainty and incomplete verification separately.
* Changes in consecutive days of at least 10 and at least fourfold versus the preceding seven-day median (floor one) are review flags. Flag a return of five or more after three zero days, and a run of four equal positive values. Check weekends, public holidays and delayed reporting separately. Do not alter a positive observation just because it looks unusual.

## 29 December 2026 · Evidence decision

CHANGE. Keep district workload as the prediction target, narrow the novelty claim to out-of-time testing of reliability and abstention, and label historical timing assumptions. Prior 2025 results have circulated. Haque's full text is still missing. No priority claim is justified. See bd3/research/GAP.md.

Freeze the hundred dates in bd3/audit/selection.csv. Five primary dates could not be retrieved at selection. All replacements came from the preassigned same-stratum list. Independently read the raster-only Jamalpur cell visually and retain its failed automatic date flag. All original PDF copies matched their deposited digests. No PDF or review image will be posted. Zero sample differences met the observed target. Source error below 2% remains unproven. Use only complete weekly observations and retain flags as specified in bd3/audit/REPORT.md. No real fit, no unseen-year values decoded.

## 29 December 2026 · Protocol-v3 proposal

Issue at 07:00 Friday to precede the first target window. Use three local calendar days and seven complete local weather days as explicit fallbacks only for retrospective reconstruction without dated evidence. Propose four direct leads, three simple references, a pooled count GLM, a spline GAM, quantile LightGBM and a fixed ensemble. Require matched weather gains, keep the volume screen and apply prior-year support and error grades. Use reserved partial-year comparisons only after registration. Freeze a separate prospective archive procedure. The complete decisions and reasons are in bd3/PROTOCOL-v3.md. All thresholds are proposals awaiting author approval.

Build a small synthetic adapter to reuse scoring, NB quantiles, the tree container, both SHAP paths and the ensemble without weakening former protocol guards. Exercise eight lead and weather combinations. Keep the older settings and published workflow untouched.

## 29 December 2026 · Private interface

Deliver the health pages, review forms, images and fictional demonstration only in the author's private review archive. The GitHub repository is public. Do not put the medical prototype or source images there or connect it to Pages. Reuse Leaflet and the local area lookup. Use one grey status layer for all 64 districts. Keep clinical messages and fictional model templates deterministic. No tracking, geolocation before click, remote voice synthesis or outcome feed. A registered doctor must assess the exact build. A separate release decision is required.

## 29 December 2026 · Reporting and release checks

Revise the manuscript around later error, explanation reproducibility and lost service. Leave the four reserved sections blank and keep empty reporting templates separate. Use dated, category-specific SJR 2024 rankings and verify publisher charges and disclosure requirements. Treat 2025 as development and withhold priority claims. A further check returned publisher errors for Haque and no repository full text through OpenAlex. Record abstract-only access.

A visual audit showed that a neighbouring column was visible beside some highlighted totals. Crop each strip immediately after its blue box and add a hide-comparison option. Re-extraction gave identical worksheet values and selection. Run the gap-only calendar ceiling check. Do not lower the proposed grade support if sample size is limited. Keep one private package separate from the public research branch.

## 30 December 2026 · Bangladesh v3.4

[Current decisions](bd34/DECISIONS.md). The author approved changing only the review gate. Claude checked the 100 sampled district-days. After that review Claude listed a purposive subset of 20 and the author personally checked those rows. No disagreements were found. The 2026 outcomes remain sealed.

## 30 December 2026 · attribution erratum and completed development

Claude listed the 20 rows after the AI check. The author personally checked those rows. The tag and analysis design are unchanged. The [dated record](bd34/DECISIONS.md) documents the restored bounded source, solver correction, calendar implementation and private checkpoints. Development is complete for 2024–25. The only main-branch edit is the Bangladesh study README. No merge or site deployment.
