# DengueCast Asia reading list

The researcher selected these **12 papers** for the first round of Stage 2.
All 12 were unread at the start on 21 December 2026. Each entry links to a
free PDF checked against its DOI on that date. The [access record](metadata.json)
contains the file checksums.

[Start with the Penang study](https://journals.itb.ac.id/index.php/jmfs/article/download/25266/7158).
As you read, note what was predicted, how far ahead and which weather data
were available on the forecast date. Save the page numbers with your notes.

## Suggested reading order

The numbers below match the serial numbers in the
[Excel workbook](https://raw.githubusercontent.com/abu-hossain-cs/denguecast-asia/main/paper/literature/literature_matrix.xlsx).
You can start without importing any DOIs.

| Group | Paper numbers | Question to answer |
| --- | --- | --- |
| [Regional forecasts](#regional-forecasts) | 1, 2, 3 | What would make the Malaysian and Bangladeshi forecasts comparable? |
| [Models and validation](#models-and-validation) | 4, 5, 7 | Did the models predict future observations and beat a seasonal baseline? |
| [Surveillance and outbreaks](#surveillance-and-outbreaks) | 6, 8, 12 | Which case definitions, reporting delays and changes in surveillance matter? |
| [Data, scoring and reporting](#data-scoring-and-reporting) | 9, 10, 11 | How can another researcher check the source data, scores and reporting? |

Record your notes in columns G–J of `Literature_Matrix`. After you finish a
paper, choose **Read in full** in column F of `Screening_Log` and enter the
date in column G. The five potential comparisons remain provisional.
The Stage 2 minimum is 15 full reads, so at least three additional eligible
papers will be needed after this list.

## Regional forecasts

### 1. Forecasting Climate-driven Dengue Incidence in Penang, Malaysia

Journal of Mathematical and Fundamental Sciences, 2025. [Free PDF](https://journals.itb.ac.id/index.php/jmfs/article/download/25266/7158) / [DOI](https://doi.org/10.5614/j.math.fund.sci.2025.57.1.2) / [OpenAlex](https://openalex.org/W4415491426)

Check the Penang forecast horizon and the weather data available at issue time. Use the verified PDF. The DOI landing page returned a different article during one check.

### 2. Application of multiple linear regression model and long short-term memory with compartmental model to forecast dengue cases in Selangor, Malaysia based on climate variables

Infectious Disease Modelling, 2025. [Free PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC11570709.1/PMC11570709.1.pdf) / [DOI](https://doi.org/10.1016/j.idm.2024.10.007) / [OpenAlex](https://openalex.org/W4403902047)

Check the Selangor holdout period and predictor dates. The journal issue is 2025. OpenAlex lists 2024. The PDF gives 28 October 2024 as the date of online availability.

### 3. Modelling climatic and temporal dynamics of dengue transmission in Bangladesh using deep learning models

PLOS Global Public Health, 2026. [Free PDF](https://journals.plos.org/globalpublichealth/article/file?id=10.1371/journal.pgph.0006405&type=printable) / [DOI](https://doi.org/10.1371/journal.pgph.0006405) / [OpenAlex](https://openalex.org/W7168123064)

Check the Bangladesh reporting unit, target definition and whether the validation preserves time order.

## Models and validation

### 4. A Deep Learning Approach for Dengue Fever Prediction in Malaysia Using LSTM with Spatial Attention

International Journal of Environmental Research and Public Health, 2023. [Free PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC10002017.1/PMC10002017.1.pdf) / [DOI](https://doi.org/10.3390/ijerph20054130) / [OpenAlex](https://openalex.org/W4322502585)

Check what the spatial attention weights represent and whether the authors test geographic transfer.

### 5. Identification of significant climatic risk factors and machine learning models in dengue outbreak prediction

BMC Medical Informatics and Decision Making, 2021. [Free PDF](https://link.springer.com/content/pdf/10.1186/s12911-021-01493-y.pdf) / [DOI](https://doi.org/10.1186/s12911-021-01493-y) / [OpenAlex](https://openalex.org/W3157670769)

Check the outbreak definition, the horizon and whether the validation simulates an alert date.

### 7. Time-series decomposition and modeling of dengue cases in Malaysia, 2022–2024: a nationwide observational study

Osong Public Health and Research Perspectives, 2026. [Free PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC12980637.1/PMC12980637.1.pdf) / [DOI](https://doi.org/10.24171/j.phrp.2025.0397) / [OpenAlex](https://openalex.org/W7125813534)

Check the geographic level and whether the authors compare against seasonal forecasts.

## Surveillance and outbreaks

### 6. Two decades of endemic dengue in Bangladesh (2000–2022): trends, seasonality, and impact of temperature and rainfall patterns on transmission dynamics

Journal of Medical Entomology, 2024. [Free PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC10936167.1/PMC10936167.1.pdf) / [DOI](https://doi.org/10.1093/jme/tjae001) / [OpenAlex](https://openalex.org/W4391143877)

Distinguish an analysis of seasonal associations from a prospective forecasting evaluation.

### 8. The effects of the COVID-19 pandemic on dengue cases in Malaysia

Frontiers in Public Health, 2023. [Free PDF](https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2023.1213514/pdf) / [DOI](https://doi.org/10.3389/fpubh.2023.1213514) / [OpenAlex](https://openalex.org/W4386165513)

Check the definition and release timing of Malaysian cases. Confirm data access separately.

### 12. Recent outbreak of dengue in Bangladesh: A threat to public health

Health Science Reports, 2023. [Free PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC10090488.1/PMC10090488.1.pdf) / [DOI](https://doi.org/10.1002/hsr2.1210) / [OpenAlex](https://openalex.org/W4365148425)

Check how the authors distinguish reported cases, admissions and transmission in Bangladesh.

## Data, scoring and reporting

### 9. A global dataset of publicly available dengue case count data

Scientific Data, 2024. [Free PDF](https://www.nature.com/articles/s41597-024-03120-7.pdf) / [DOI](https://doi.org/10.1038/s41597-024-03120-7) / [OpenAlex](https://openalex.org/W4392799600)

Check source coverage, administrative boundaries and revisions before comparing the countries.

### 10. Evaluating epidemic forecasts in an interval format

PLOS Computational Biology, 2021. [Free PDF](https://journals.plos.org/ploscompbiol/article/file?id=10.1371/journal.pcbi.1008618&type=printable) / [DOI](https://doi.org/10.1371/journal.pcbi.1008618) / [OpenAlex](https://openalex.org/W3031381838)

Check how the authors define and scale the interval score. Use the
[publisher’s correction](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1010592)
when checking the examples.

**Companion correction for paper 10**

Workbook record 13 stays outside the paper count.

PLOS Computational Biology, 2022. [Free PDF](https://journals.plos.org/ploscompbiol/article/file?id=10.1371/journal.pcbi.1010592&type=printable) / [DOI](https://doi.org/10.1371/journal.pcbi.1010592) / [OpenAlex](https://openalex.org/W4302012254)

### 11. Recommended reporting items for epidemic forecasting and prediction research: The EPIFORGE 2020 guidelines

PLOS Medicine, 2021. [Free PDF](https://journals.plos.org/plosmedicine/article/file?id=10.1371/journal.pmed.1003793&type=printable) / [DOI](https://doi.org/10.1371/journal.pmed.1003793) / [OpenAlex](https://openalex.org/W3207646715)

Map reporting items to the study design, validation plan and data availability statement.
