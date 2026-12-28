# Evidence update · 29 December 2026

[Working manuscript](Manuscript.pdf) · [Introduction](01_introduction.md) · [Related work](02_related_work.md) · [Results plan](RESULTS_PLAN.md) · [Journal comparison](JOURNALS.md)

This working revision leaves the [protocol-v2.1 files](../../docs/FINGERPRINTS.sha256) intact. The research question, model families, validation design, decision rules and safeguards remain unchanged. Abstract, Results, Discussion and Conclusion remain blank. The historical [Stage 2 matrix](../literature/README.md) retains its original search snapshot.

## Reading list

The original 20 entries were **19 papers and one correction**. This update adds **40 reading candidates** for a total of **59 papers plus the correction**. Neither the size of this list nor an open-access identifier establishes eligibility after full-text review. None is classified as read by the author. Do not use the additional titles as evidence of performance or the absence of a design choice. No new full texts, case tables or dashboards were opened.

| File | What it records |
| --- | --- |
| [Reading guide](READING.md) | Clickable papers and an order for checking the closest claims |
| [Reading list](Reading_List.csv) | DOI, Crossref, OpenAlex, publication year, 2024 SJR best quartile and an attaining category, reading status and verification links |
| [Search log](Search_Log.csv) | Eleven planned terms, four native runs, adaptations, returned totals, actual limits and query URLs |
| [Screening log](Screening_Log.csv) | All 107 pending titles H1–H107 in source order, plus 24 new candidates N1–N24 with reasons |
| [Hit index](Query_Index.csv) | Every exported position, resolved record or first automatic exclusion reason |
| [Citation library](additions.bib) | Crossref metadata for the 40 additions. The manuscript cites only those needed for its argument |

## What the new papers change

**The broad novelty claim fails.** Malaysia already has outbreak prediction, weather-based prediction and surveillance threshold work (N1, H57, H50). Bangladesh has climate forecasting, horizon-specific models, XAI and temporal downscaling (H80, H84, H85, H91, H93). A global ensemble evaluation (N3), the Vietnam seasonal superensemble (H67), probabilistic challenges (H104, H101) and operational warning systems (N4, N18) rule out treating those individual components as new.

**The narrow question remains open in this sample.** How much incremental predictive value does weather bring on identical Malaysian state-weeks under a stated information deadline? Test the locked unadjusted ensemble against seasonal naive first. Then compare with matched weather-removed members, give the four leads equal weight and report paired uncertainty. Country transfer is a separate conditional question. Publish the limitations of simulated release dates, including revision bias. No claim of priority, causal effect, clinical utility or real-world deployment follows.

Before submission, check N3 and H80 for matching rules, horizons and weather ablations, H67 and H103 for uncertainty evaluation, H5 and H6 for revision handling and H85 and N7 for attribution stability. Record page-level evidence separately when permitted. If a study used the same design, frame this as replication or transportability testing.

## How to audit the search

On 29 December 2026 the four native PubMed ESearch queries returned 599 positions. ESummary supplied bibliographic metadata for all of them. The Scopus and IEEE endpoints returned HTTP 403. Web of Science returned 401. Google Scholar had no supported bulk export here. Each of the 11 questions also ran in Europe PMC. The seven substitutes **do not establish coverage of their named databases**. The European queries dropped proprietary field wrappers, made implicit conjunctions explicit, restricted to open access through the review date and used default search fields. Full-text indexing can match incidental mentions. Only record metadata was returned for screening.

Europe PMC returned 12,880 hits including overlap. We retained the first 1,000 by relevance per query or all when fewer, yielding 6,671 positions. The 7,270 combined positions resolved to 4,577 identifier keys using lower-case DOI, then PMCID, then source and accession. P and E denote native PubMed and Europe PMC in the index. For example E06-12 is position 12 of adaptation Q06. O numbers refer to Stage 2. H numbers refer to the pending register. These are keys, not unique studies. Version duplicates can have distinct keys.

We screened all 107 pending titles individually, retaining 29. Among the combined queries, 16 keys matched the original collection and 101 matched the pending register. Of the other 4,460 keys, the automatic title filter set aside 4,436 and flagged 24 for review. Eleven entered the reading list. The filter required a MED or PMC source, DOI and PMCID, a dengue title, a forecast, prediction or early-warning term, and a focal location or comparison method. Clinical, review, laboratory and commentary terms screened out. The [filter](screen_titles.py) reproduces that first-reason decision. The earlier H records were reviewed separately so that methodological studies could be included. Final selection was purposive. An adjacent example omitted in favour of another remains potentially relevant. This is neither an exhaustive nor a systematic review.

All 60 retained DOI records were independently looked up in Crossref and OpenAlex. Agreement was required on normalised titles and identifiers, with no OpenAlex retraction flag. Crossref published year was retained. O2 and H2 have an earlier year in OpenAlex. N18 has different online and print years. PMCID is an access lead only. Identifier strings for excluded search hits are index metadata, not verified citations.

### Ranking evidence

A single 2024 [SCImago](https://www.scimagojr.com/journalrank.php?year=2024) edition makes comparisons reproducible across publication years. We matched ISSN, checked the title and recorded a category that attained the best quartile. This is a journal metric, not an assessment of paper quality or a claim about the year of publication. Two public copies of the export, [copy A](https://github.com/reypapin/scimago-journal-finder/blob/main/data/scimagojr%202024.csv) and [copy B](https://github.com/saramabrouk173/zotero-sjr-ranker/blob/main/scimagojr%202024.csv), were byte-identical. The publisher's direct bulk endpoint presented a verification page. SHA-256 of the retrieved file was `ec1d6d1b29f0298f1ff40b87bbe17b652514167c6fbad48eb475891409364148`. Follow the linked SJR source identifiers for category context.
