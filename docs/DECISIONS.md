# Decisions

All dates use Malaysia time. Entries preserve the decision at the time it was made. The current design is the [authorised protocol-v2.1 amendment](PROTOCOL.md). Both surveillance gates remain closed. See the [amendment review](reviews/PROTOCOL_V2_1.md).

| Date | Decision | Reason | Evidence |
| --- | --- | --- | --- |
| 2026-12-21 | Start with Stage 0 only. | The build prompt requires a separate session for each stage and a passing checkpoint before advancing. | P06 Master Build Prompt v1.0, “Read this before you start” and Stage 0. |
| 2026-12-21 | Use Python 3.12, uv and a small initial environment. | The setup and configuration tests only need PyYAML, Ruff, pytest and pre-commit. Add scientific packages when their stage requires them. | [Project settings](../pyproject.toml) and [dependency lock](../uv.lock). |
| 2026-12-21 | Use 42 as the initial seed. | The prompt requests a reproducible seed without specifying a value. No experiments have used it. | [Project configuration](../config/project.yaml). |
| 2026-12-21 | Carry forward the four horizons, 23 quantiles and prior-season outbreak rule. | These are fixed design inputs from the master prompt. | [Project configuration](../config/project.yaml) and [tests](../tests/test_project.py). |
| 2026-12-21 | Leave the test period locked with both dates unset. | The researcher will review dates at the protocol stage. A setting alone cannot enforce data access. | P06 Master Build Prompt, Stages 3 and 11. |
| 2026-12-21 | Treat both sets of sources and reporting delays as unverified. | The guide lists candidates. Stage 1 must establish evidence before approval of coverage or resolution. | Guide pp. 7–8 and 21–24, [Malaysia](../config/malaysia.yaml), [Bangladesh](../config/bangladesh.yaml). |
| 2026-12-21 | Keep raw downloads out of Git and use header-only provenance and experiment logs. | There is no evidence of reuse rights and there are no experiments. | [Git exclusions](../.gitignore), [manifest](../data/raw/manifest.csv), [log](EXPERIMENT_LOG.csv). |
| 2026-12-21 | Keep the original MIT copyright and use collective contributor attribution in the software citation stub. | No person, institutional affiliation or paper authorship has been confirmed. | [Citation stub](../CITATION.cff) and guide p. 23. |
| 2026-12-21 | Run CI on pushes, pull requests and manual dispatch. | Pushes are required by Stage 0. The other triggers support review and rechecks without data credentials. | [Workflow](../.github/workflows/tests.yml) and [uv integration guide](https://docs.astral.sh/uv/guides/integration/github/). |
| 2026-12-21 | Preserve the existing repository and enable tracking of Quarto sources. | The initial Python ignore file excluded the entire site folder. Only the generated site should be ignored. | [Initial commit](https://github.com/abu-hossain-cs/denguecast-asia/commit/89a9d213c8951fe38c74fe10d9aa447942c9ac41) and [updated ignore rules](../.gitignore). |

## Stage 1 · Source feasibility

| Date | Decision | Reason | Evidence |
| --- | --- | --- | --- |
| 2026-12-21 | Record the researcher's conditional approval of state–week for Malaysia. | No public panel across states has met the five-season rule. The next route is an aggregate MOH extract. | Researcher response on 21 December and [Malaysia configuration](../config/malaysia.yaml). |
| 2026-12-21 | Record the researcher's conditional approval of division–month for Bangladesh, subject to DGHS verification. | A complete district-week panel across five seasons was not established. Treat the monthly workbook as unverified. | Researcher response on 21 December, [Bangladesh configuration](../config/bangladesh.yaml) and [coverage](DATA_FEASIBILITY.md). |
| 2026-12-21 | Leave the title and Malaysia horizons unchanged. Do not assign monthly horizons. | The approvals cover further data verification. Cross-country transfer still requires compatible definitions and calendar alignment. | [Decision rules](DECISION_RULES.md) and [project settings](../config/project.yaml). |
| 2026-12-21 | Add iDengue, the restricted eDengue study, an independent daily division compilation and OpenDengue as checks on the initial candidates. | Annual totals and partial report archives cannot establish weekly availability. The extra records test possible alternatives. | [Request registry](../config/probes.yaml) and [dictionary](DATA_DICTIONARY.md). |
| 2026-12-21 | Exclude the 2018 Malaysian state group with a conflicting OpenDengue source identifier. | Its UUID links to Indonesia and DHF. Its true provenance and outcome are unresolved. | [Inventory](evidence/structure.json), group MYS / Admin1 / Year / Total. |
| 2026-12-21 | Preserve unknown reporting delays, unapproved denominators and the locked test settings. | A dated release is insufficient to establish availability at forecast time. No test period has been selected. | [Timing review](DATA_FEASIBILITY.md) and [access evidence](../data/raw/manifest.csv). |
| 2026-12-21 | Keep all downloaded files local and log failed attempts. | Coverage, terms and release history differ across providers. Retrieval success alone cannot establish suitability. | [Evidence notes](evidence/README.md). |

## Stage 2 · Literature support

| Date | Decision | Reason | Evidence |
| --- | --- | --- | --- |
| 2026-12-21 | Start with 12 unscreened paper records and link a correction separately. | The guide and earlier data review supplied leads. No researcher-confirmed reading log was available. The correction is linked to the original scoring article and cannot count as a second study. | [Reading list](../paper/literature/READING_LIST.md), [PLOS correction](https://doi.org/10.1371/journal.pcbi.1010592) and P06 guide pp. 5–6, 14. |
| 2026-12-21 | Use Crossref publication years for the bibliography and preserve OpenAlex years separately. | The Selangor paper appeared online in 2024 and in its journal issue in 2025. Both records share a DOI. | [Article PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC11570709.1/PMC11570709.1.pdf) and [registry checks](../paper/literature/metadata.json). |
| 2026-12-21 | Keep official DOI links separate from verified PDF links. | The Penang landing page served unrelated article metadata during a check. The direct PDF matched the intended title and DOI. Unpaywall links for later imports must be checked before being marked verified. | [Publisher PDF](https://journals.itb.ac.id/index.php/jmfs/article/download/25266/7158), [Crossref](https://api.crossref.org/works/10.5614/j.math.fund.sci.2025.57.1.2) and PDF_Tracker. |
| 2026-12-21 | Keep manuscript evidence and gap approval pending. | A title-based comparison suggestion is insufficient for a novelty claim. The researcher controls full reads and the approved paragraph. The temporal units remain conditional and incompatible for a direct weekly comparison. | P06 Stage 2, [review workbook](../paper/literature/literature_matrix.xlsx), [draft outlines](../paper/sections/) and [country decisions](DATA_FEASIBILITY.md). |
| 2026-12-21 | Adopt the 12 verified papers for the first round of reading. | The researcher selected this set and confirmed zero full reads. Keep the correction with paper 10 and preserve the 15-paper checkpoint. | Researcher confirmation and [reading order with workbook serial numbers](../paper/literature/READING_LIST.md). |
| 2026-12-21 | Apply the amended AI extraction checkpoint and proceed to Stage 3. | The researcher expressly replaced personal reading with full-text AI extraction pending author review. Author checks remain separate. | [Stage 2 review](reviews/STAGE_2.md) and [evidence register](../paper/literature/evidence.json). |
| 2026-12-21 | Count 19 papers and exclude the linked correction. | Seven full-text articles supplement the original twelve. The search was targeted. Unassessed records do not justify absence claims. | [Search register](../paper/literature/search_hits.csv) and [audit](../paper/literature/full_text_audit.csv). |
| 2026-12-21 | Narrow the contribution to matched timing, weather contribution, adaptation and explanatory stability. | Existing studies evaluate probabilistic scoring, working platforms, warning maps and explanations. Transfer needs comparable monthly targets. | [Comparators](../paper/literature/COMPARISONS.md) and [gap draft](../paper/sections/03_research_gap.md). |

## Stage 3 · Original proposal, retained in protocol-v1

| Date | Decision | Reason | Evidence |
| --- | --- | --- | --- |
| 2026-12-21 | Reserve 1 January–31 December 2027 for the final test, assigned by target end date. | Earlier structural review examined sources through 2026. A forward year avoids overlap and delays final scoring until mature reports are available. Test permission remains withheld. | [Protocol §§2–3](https://github.com/abu-hossain-cs/denguecast-asia/blob/protocol-v1/docs/PROTOCOL.md) and [access guard](https://github.com/abu-hossain-cs/denguecast-asia/blob/protocol-v1/src/denguecast/holdout.py). |
| 2026-12-21 | Use 2023, 2024 and January–September 2025 for validation. Reserve January–September 2026 for adjustment. | Separate tuning and adjustment before the earliest locked-target issue. The schedule defines intended folds only. Missing or late data must be disclosed. | [Calendar](https://github.com/abu-hossain-cs/denguecast-asia/blob/protocol-v1/docs/forecast_origins.csv) and [generator](https://github.com/abu-hossain-cs/denguecast-asia/blob/protocol-v1/src/denguecast/origins.py). |
| 2026-12-21 | Propose 1 and 2 calendar months for comparable secondary tasks and retain Malaysia’s four weekly leads. | Countries have conditional, different resolutions. Exact counts with shared definitions are required for both directions of transfer. | [Stage 3 review](reviews/STAGE_3.md) and [decision rules](https://github.com/abu-hossain-cs/denguecast-asia/blob/protocol-v1/docs/DECISION_RULES.md). |
| 2026-12-21 | Freeze a reviewable plan separately from author approval. | The researcher requests a package at each stage. The protocol snapshot, pipeline approval, agency data verification and test release are separate events. | [Configuration](https://github.com/abu-hossain-cs/denguecast-asia/blob/protocol-v1/config/project.yaml) and [protocol tests](https://github.com/abu-hossain-cs/denguecast-asia/blob/protocol-v1/tests/test_protocol.py). |

## Stage 3 revision · Protocol v2 proposed on 28 December 2026

The author withheld approval of v1 and requested the following changes. The original [v1 commit](https://github.com/abu-hossain-cs/denguecast-asia/commit/a31623165cec6c39c82fdaa0edb54c8bc440a18c) remains at its original tag. This entry records design choices only. No case values were opened and no test, fitting or external registration was authorised.

| Date | Change | Reason | Evidence |
| --- | --- | --- | --- |
| 2026-12-28 | Preserve v1 and record v2 as a separate review snapshot. Mark the prior review historical and point it to the original artifacts. | The author requested a revision without moving v1 or granting approval. | [Comparison](reviews/STAGE_3_V2.md) and [versioned checks](../.github/workflows/tests.yml). |
| 2026-12-28 | Use full 2023 and 2024 validation, full 2025 recalibration and full 2026 locked retrospective testing. | This removes the partial third validation fold, preserves complete target years and assigns every label to a single evaluation role. | [Project settings](../config/project.yaml) and [calendar](forecast_origins.csv). |
| 2026-12-28 | Record that 2026 outcomes already existed at registration but were neither assembled nor scored. | A historical replay cannot be described as prospective. The repository record makes no claim of OSF filing or year-end completeness. | [Protocol §1](PROTOCOL.md). |
| 2026-12-28 | Use 2027 only for secondary prospective evaluation, without backfilling. | Several issue dates precede this revision. Only timely archived forecasts can support prospective claims. | [Protocol §§2 and 10](PROTOCOL.md). |
| 2026-12-28 | Freeze labels at the verified day-90 vintage. Move annual fit caps to 31 July 2022, 2023 and 2024 and close each on 31 October. | Labels must mature before the earliest November issue. Neither 2025 nor 2026 may supply base-fitting labels. | [Calendar generator](../src/denguecast/origins.py). |
| 2026-12-28 | Keep all final grid candidates fixed. Select with 2023–24 labels by 31 March 2025. Use separately sealed forecasts per candidate for the 2025 residuals. | Early recalibration origins precede the maturity of late 2024 outcomes. Selecting a model retrospectively must not alter those predictions. | [Protocol §§3 and 6](PROTOCOL.md). |
| 2026-12-28 | Limit both interval and transfer adjustments to the 2025 labels mature by the day before each issue, capped at 31 March 2026. | An 8 November 2025 issue cannot use later 2025 observations. Adjacent full target years require forecast-specific cutoffs. | [Cutoff tests](../tests/test_protocol.py) and [calendar](forecast_origins.csv). |
| 2026-12-28 | Regenerate 1,280 scheduled combinations with explicit label and adjustment dates. | Preserve both early cross-year issues and later target maturity without disclosing outcomes. | [Schedule](forecast_origins.csv). |
| 2026-12-28 | Require three prior matched seasons per area and period. Tabulate both Bangladesh scenarios and mark Bangladesh exploratory unless both validation folds are supported. | The 2022-only start provides just one prior year in 2023 and two in 2024. A later eligible year cannot repair a missing fold. | [Protocol §4](PROTOCOL.md) and [eligibility checks](../tests/test_eligibility.py). |
| 2026-12-28 | Require verified outcome comparability. Move to Malaysia-only analysis only through a recorded scope decision if Bangladesh is unusable. | Unverified data and admissions cannot substitute for comparable surveillance notifications. | [Decision rules](DECISION_RULES.md). |
| 2026-12-28 | Require source, case definition, delay and reuse evidence per participating country. Forbid all fitting through Stage 4. | The author allows only acquisition, checks and pipeline code. A country cannot be silently omitted or approved by toggling a single flag. | [Gate](../src/denguecast/eligibility.py), [Malaysia](../config/malaysia.yaml) and [Bangladesh](../config/bangladesh.yaml). |
| 2026-12-28 | Reject unknown, mixed and prospective partitions. Require the separate Stage 11 controls for a 2026 release. Check legacy probes before network and archives before opening. | A dated download or a matching checksum alone cannot rule out a protected observation. | [Guard](../src/denguecast/holdout.py), [probe policy](evidence/README.md) and [synthetic checks](../tests/test_protocol.py). |
| 2026-12-28 | Use year-specific paired circular blocks of eight weeks or two months, 2,000 draws and seed 42. Suppress intervals with inadequate support. | Two validation years are insufficient for season-level resampling. Keep model pairing and temporal dependence, separate 2026 and 2027 and exclude 2025 from performance inference. | [Protocol §8](PROTOCOL.md) and [support tests](../tests/test_eligibility.py). |
| 2026-12-28 | Finalise two unsent requests using published agency routing contacts. Ask for development extracts through 2025 and only later coverage metadata. | Confirm provenance, reporting definitions, revision timing and permitted reuse without receiving protected totals. Avoid private sender details in the public repository. | [Agency requests and routing sources](DATA_REQUESTS.md). |
| 2026-12-28 | Replace the completed v1 snapshot job with a single push-specific, create-only v2 job. Check the original tag before and after. | Version the review package independently without moving the prior tag or implying approval. | [GitHub workflow](../.github/workflows/tests.yml) and [review](reviews/STAGE_3_V2.md). |

## Author approval and Stage 4 · 28 December 2026

| Date | Decision | Reason | Record |
| --- | --- | --- | --- |
| 2026-12-28 | The author confirmed reading and approving [protocol-v2](https://github.com/abu-hossain-cs/denguecast-asia/tree/protocol-v2) at commit `6b22315ba9a4fdd79d1dd6ddc2627ec884fe91a7`. Preserve that tag. | This is protocol approval and permission for Stage 4 acquisition, verification checks and pipeline code only. It does not permit fitting, tuning, recalibration, opening 2026 outcomes, prospective forecasts or deployment. | Author instruction of 28 December 2026 and [settings](../config/project.yaml). |
| 2026-12-28 | Record the 31 July 2024 base-training ceiling as a planned limitation for both 2026 and 2027. | A fixed base fit may become less representative as reporting and transmission patterns evolve. The 2025 adjustment window does not update that fit. The analysis design and calendar have not changed. | [Approved protocol §3](PROTOCOL.md) and [planned limitations](../paper/sections/limitations.md). |
| 2026-12-28 | The author will submit the OSF registration personally. | The [guide](OSF_REGISTRATION.md) distinguishes prior access to structure and climate from the sealed 2026 outcomes. No submission or agency communication occurred. | Author instruction and the OSF Open-Ended Registration template. |
| 2026-12-28 | Keep all case inputs fictional and generated offline. Use only invented areas, dates through 2025, populations, release histories and weather in this exercise. | No custodian evidence clears either country. The mock seven-day delay, week identifiers and missingness are tests, with no evidentiary value. The 90-day maturity rule is unchanged. | [Synthetic pipeline](../src/denguecast/process/synthetic.py) and [recorded checks](evidence/stage4_synthetic.json). |
| 2026-12-28 | Use PyArrow for typed Parquet outputs, dataset markers and read-back checks. Keep raw archives local and preserve hashes. | Prevent silent mixing of weather and invented case data, preserve nullable counts, and make repeat runs auditable. | [Locked environment](../uv.lock) and [pipeline tests](../tests/test_stage4_synthetic.py). |
| 2026-12-28 | Acquire ERA5 via Open-Meteo under CC BY 4.0 for the two existing test boxes through December 2025. Use UTC padding, local day boundaries and preceding-hour precipitation. | Direct CDS credentials were unavailable. The open route permits a limited academic weather check. Full administrative coverage and historical release evidence remain outstanding. | [Pilot methods and attribution](../data/climate_pilot/README.md) and [receipts](../data/climate_pilot/manifest.csv). |
| 2026-12-28 | Flag any dew point up to 0.1°C above air temperature, preserve the raw pair and cap only derived humidity at 100% for the pilot. Reject larger excesses. | One hourly reading exceeded air temperature by a single displayed increment. This provisional handling requires review before any study use. | [Timestamp, grid cell and original readings](../data/climate_pilot/quality.json). |
| 2026-12-28 | Stop at the data gate. Keep Bangladesh exploratory pending verification. Retain both countries in the gate. | Neither country has verified source, case definition, delay or reuse permission. There is no modelling authority, no test release and no prospective release. | [Stage 4 review](reviews/STAGE_4.md), [Malaysia](../config/malaysia.yaml) and [Bangladesh](../config/bangladesh.yaml). |

## Standing authorisation · 28 December 2026

The author authorises continued implementation and testing with synthetic records only, plus licensed weather and geography acquisition. Part B requires supplied official records and verified source, definition, delay and permission evidence before any country is admitted. Keep the real-data stage at 4 while blocked. No protected outcome access, prospective issue, DOI release or submission. Check the presence of the CDS secret in a push-only job without passing its value to a process. Prefer CDS where available and use the authorised Open-Meteo fallback otherwise.

### Stage 4 climate reconstruction and evidence audit · 28 December 2026

Use the licensed Open-Meteo AWS archive because the CDS presence check failed. Pin geoBoundaries, aggregate WorldPop by pixel centre, record unmatched mass and quarantine later vintages. Compare against public CDS-derived ARCO at matched points. Direct CDS access remains untested. Record a proposed evidence-dependent seven-day minimum for synthetic exercises only. Correct the Bangladesh country-code conversion using an explicit ISO lookup. See [audit](../data/geography/README.md).

### Stage 5 issue-time features and leakage tests · 28 December 2026

Use separately timestamped fictional vintages. Test mutable future information, delayed labels, missing windows, week 53 and dates. Simulate earlier history from 2010 to test folds without using historical case observations. No gate change.

### Stage 6 rolling selection, baselines and scoring · 28 December 2026

Pool baseline errors only inside each task and its permitted training window. Use shared dates within contiguous runs for bootstrap draws, preserve missingness, and exclude 2025 from selection. Test tied quantiles, empty denominators and deterministic scores.

### Stage 7 synthetic candidate banks and time-limited recalibration · 28 December 2026

Synthetic-only GLM dispersion is estimated iteratively. Fit each negative binomial GAM with R dlnm and mgcv REML. Introduce independent fictional min/max variations after the first fixed offsets made the weather columns collinear. Use the first registered setting for the short exercise and a separate full grid. Fit every 2025 candidate before validation-only selection. Fit guards still reject actual cases.

### Stage 8 private fictional dashboard with weekly releases disabled · 28 December 2026

Deploy an owner-only [preview](https://denguecast-asia-lab.hello-gpt-student.chatgpt.site) with fictional geography. All five views share the demo banner. A static validation fixture illustrates the map, ranges, drivers and scoring. No scheduled job, clinical data or issued forecast. Check the identical export against the diagnostics run.

### Stage 10 synthetic transfer in both directions · 28 December 2026

Keep source selection independent of destination outcomes. Exercise both monthly leads in both directions with the full tree grid, a local reference, source-range diagnostics and nonnegative local slope. Check adaptation on time-eligible 2025 pairs without issuing evaluation forecasts. Exercise all six held-out fictional areas with the first tree setting at one month as a fallback smoke test. This does not trigger a country exclusion or title change.

### Stage 11 synthetic diagnostics and sensitivity checks · 28 December 2026

Test the full development grid with synthetic inputs only. Keep both years together for paired bands after a one-year attempt correctly failed the support check. Recode tree splits by comparison rank to avoid floating-point changes in SHAP traversal and require native prediction equality and additivity. Explain median components and fixed-threshold probability separately. Retain the qualifying misses without substituting alert examples. Use a synthetic weather alternative for the ERA5-Land branch and never interpret that as product validation. Archive checksums and sizes only. Stage 11 here covers code diagnostics only. The one-use real evaluation remains sealed.

### Verify selection ties and paired lead summaries on archived synthetic predictions · 28 December 2026

An exact ensemble and tree tie below the distributed lag score must go to the ensemble. Correct the priority order and verify that all eight existing selections are unchanged. Add joint date resampling of the equally weighted weekly ratios, reject malformed alert targets and check the requested year before file access. Verify synthetic task identity and digest before parsing a panel. Check all scheduled adjustment caps on synthetic 2025 rows with a forced interval correction. Future dates supply metadata only.

### Stage 12 manuscript draft and consolidated Part A review · 28 December 2026

Use planned methods throughout. Keep the screened bibliography intact, with six additional verified method sources separate. Preserve four explicitly empty sections. Report the two distinct evaluation years, the registration disclosure, 31 July 2024 base training ceiling and unconfirmed declarations. Map all 19 EPIFORGE items with partial and pending statuses. Leave the availability rule as a proposal. The author will handle OSF and official correspondence. No protocol tag, real-country flag, forecast job, DOI or external submission has changed.

### Stage 4 follow-up · 28 December 2026

The [second credential presence check](https://github.com/abu-hossain-cs/denguecast-asia/actions/runs/52146125540/job/161781764334) returned absent. Use Open-Meteo under the standing authorisation. Check the actual bulk product at the same 12 UTC hours as the original API comparison to avoid conflating time selection with a difference in delivery. Match the public ARCO replica at all cells inside the two grid rectangles and apply identical population weights to both sources. Verify the bulk and ARCO receipts, orientation and pilot coordinates before exporting differences. Leave all issue-time evidence fields null. The temporary cache was pruned, so the GitHub receipts are the reference for a fresh rebuild. Unchanged protocol tags and closed surveillance gates are mandatory.

### Bangladesh training support · 28 December 2026

Apply the existing three-season requirement at each historical pseudo-origin as well as at the validation target. With January 2020 as the earliest history, no historical target through July 2022 has three prior matching months. The first validation fold therefore cannot supply the required 30 seasonal errors per lead, even if its own target months have three prior seasons. With eight divisions and a complete 2019 start the maximum is 56. Ask DGHS for earlier records where available in the unsent request. These are optimistic calendar bounds, without evidence that the records exist. Test by shortening synthetic histories. Keep the eligibility rule, scope, tags and release locks unchanged. Use actual evidence before applying a fallback.

### Reproduction audit and registration wording · 28 December 2026

Recover the tracked project at 5baf44d after temporary storage cleanup. Use the saved geographic weights and a new private weather cache. Rebuild outside the tracked data directory to prevent overwriting reference evidence. The 237 objects reproduced the 456-row archive manifest, both regional Parquet files and the quality JSON byte for byte. The separate synthetic ingestion report also matched. Do not infer forecast-time availability from checksum agreement.

Use an independent archive check to detect incorrect selections that still have valid quantile shapes. Recompute seasonal, persistence and historical baselines within each training period, repeat the full family searches using only the two validation folds, and verify the matched no-weather settings and equal-weight ensembles. Exercise exact alert and threshold ties with unit fixtures. Run sensitivity tasks as their source banks finish and preserve registered order in the combined checks. Correct the OSF guide's obsolete statement about no prior fitting by disclosing synthetic model tests and confirming no analysis of official outcomes. The approved protocol PDF and calendar retain their original file digests. No submission was made.

### Part A verification complete · 28 December 2026

Retain the earlier receipt at Git revision 5baf44d and update the current receipt with the rerun revision and reconstruction counts. The previous and new receipts agree on every recorded checksum, including the full bidirectional transfer exercise. The registered design, both tags, approval flags, issued forecast count and release status remain unchanged. Stop at the official data gate because the required evidence has not been supplied. Missing data do not establish that a country failed its verified checks.

### Authorised protocol-v2.1 amendment · 28 December 2026

The author explicitly authorised the seven-part amendment before OSF registration and before opening case data. Preserve protocol-v1 at `a31623165cec6c39c82fdaa0edb54c8bc440a18c` and protocol-v2 at `6b22315ba9a4fdd79d1dd6ddc2627ec884fe91a7`. The amendment replaces the proposed availability rule for historical work. It grants no case access, test release or prospective issuance.

| Decision | Reason and safeguard |
| --- | --- |
| Prefer each eligible dated vintage and enforce both release and delay. Permit documented fixed delays only if there is no dated history. | Some final archives lack earlier snapshots. Preserve known late releases, date-only next-day treatment and missing or suppressed records. Use seven local days for weather and the agency’s documented delay for cases. Never shorten either or substitute one for the other. Keep population and boundaries dated. |
| Freeze the latest available day-90 version. Otherwise allow only a verified agency final label in historical work. | Distinguish label maturity from input availability. Keep the 90-day wait, fit caps, label cutoffs and recalibration sequence. A final label never licenses a feature. Retain the source evidence separately from the simulated date. |
| Use “retrospective hindcasts using final data with simulated information cutoffs” for affected analyses, including mixed histories. | Final case revisions and changes between preliminary ERA5T and final ERA5 can bias apparent skill in either direction. Count fallback use and repeat checks with one and two extra native reporting periods. No fallback is permitted for 2027, even at an issue dated 2026. |
| Retain the primary relative WIS against seasonal naive. Add one key secondary relative WIS against the equal-weight ensemble of matched no-weather models. | Test incremental weather information while keeping the non-weather model structure fixed. Use the intersection of Malaysian state-weeks across all four leads. Form ratios of means for each lead before equal averaging. Recompute the statistic within paired eight-week block draws. Preserve zero-denominator suppression and the original primary comparison. |
| Refit without weather on the same rows and settings. | Remove temperature and rain cross-bases entirely from the distributed lag model. Retain area effects, four transformed case lags, cyclic seasonality, log link and negative binomial family. Re-estimate smoothing and dispersion by REML. Match GLM and tree settings and remove weather age. Independently tuned alternatives stay exploratory. |
| Require both earlier-season support and 30 training errors for each baseline, lead and validation fold. | Passing a target slot alone cannot establish historical error support. Bangladesh remains exploratory when either requirement fails. Only a documented finding of unusable data triggers the Malaysia-only fallback. |

### Implementation and release checks · 29 December 2026

- Keep the calendar byte-identical. No issue, fitting, label maturity, adjustment or evaluation dates changed. Rebuild the [registration PDF](PROTOCOL.pdf) and [draft manuscript](../paper/Manuscript.pdf), update the [OSF text](OSF_REGISTRATION.md) and record [SHA-256 fingerprints](FINGERPRINTS.sha256). Keep earlier log entries as history.
- Keep release metadata outside model features so availability methods and label provenance cannot leak into the design matrix. Verify existing synthetic inputs and selected weather predictions against the earlier bank. Fit the matched GAM separately, keep 2025 predictions unscored and repeat both longer-delay checks without retuning. Record only software checks in the review.
- Publish the [fictional dashboard](https://abu-hossain-cs.github.io/denguecast-asia/) from a separate five-file GitHub Pages branch. The four public assets match the demo directory byte for byte. The fifth file disables Jekyll. The permanent banner and disabled weekly job prevent a simulated display from being mistaken for a live service.
- Restrict creation of the new tag to the tested amendment push on main. Verify the two fixed tag IDs before and after creating the new reference and refuse replacement. No OSF, DOI, paper or real forecast submission is authorised here.
- The phone-width check exposed a partially visible navigation tab and an unsupported arrow glyph. Fit all five navigation labels at 320 pixels and use an inline vector icon. Recheck the published files at four widths. The fictional JSON remains unchanged.

### Part C · A · Live weather map · 29 December 2026

Serve Natural Earth locally with Leaflet to avoid tile requests. Simplify the pinned geoBoundaries coverage with shared edges and distribute the transformed geography under ODbL. Retain original labels and identifiers while normalising familiar display names. Match location inside the tab and request weather only at precomputed interior points. Compare the last complete month with matching 2014–25 Malaysian or 2020–25 Bangladeshi ERA5 months. The point and population-weighted products differ. Keep geographic shading neutral and the demo isolated. Next comes the disabled forecast contract.

### Part C · B · Closed publication contract · 29 December 2026

Use dca-map/1 with all eight mandatory fields and nested interval checks. A verified string alone is insufficient. No digest is approved, the map imports no forecast loader and the weekly job is disabled. Node contract tests run under pytest. Next is web accessibility, translation and deployment.

### Part C · C · Website quality and release · 29 December 2026

Run the browser checks at 1440, 390 and 320 pixels. Use same-origin scripts, installed system fonts and a static offline allowlist. Cache weather in tab memory and preserve the exact grey-layer notice. Include English, Malay and Bangla map labels pending human review. Keep the existing English demo identical under /demo/. Ship the two trees alone to Pages. Next is E, isolated local intake and rehearsal.

A publication check blocked an unrecognised font binary. Use the device’s Bengali fonts and generic fallback instead. This removes font downloads and reduces startup size. Retain only the desktop and mobile map screenshots as evidence.

### Part C · E · Private intake, synthetic runner and agency contingency · 29 December 2026

Kept the clearance check ahead of all receipt access. The local screen quarantines unknown structures, personal fields and unclear or later dates. Passing it grants no fitting rights. The agency decoder remains disconnected until an approved mapping exists. Tested the automatic renderer with the prior synthetic grid and launched a fresh end-to-end timed grid in private temporary storage. Record its receipt at final review. Prepared the 31 January options note without selecting a source and drafted reminders without sending them. Continue with metadata-only literature review while that run finishes.

### Part C · C2 · Fix the published Demo link · 29 December 2026

The public project root sits one level higher than the source folder. A browser check found that the original relative link left the project. Use the assembled Pages root, bump the offline cache and assert the resolved destination in CI. Both dashboards stay isolated.
