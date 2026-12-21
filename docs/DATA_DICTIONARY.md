# Data dictionary

**Stage 0 template.** No dataset has been accessed. Country YAML files list
candidate sources. Empty tables here mean that evidence is still needed.

## Source evidence

Use one row per source version. Retain failed checks, including HTTP status
or a redacted error log. Use UNVERIFIED whenever a fact remains unknown.

| Source ID | Country | Provider | Case definition or measure | Period and gaps | Weeks or months | Spatial unit | Format | Licence and attribution | Access date (UTC) | Evidence path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## Variable definitions

Record the original field name and all unit conversions. Keep raw counts distinct
from derived incidence. Document how missing values differ from reported zeros.

| Source ID | Original field | Canonical field | Definition | Type | Unit | Geography | Time step | Years | Missing values | Transformation | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## Publication and availability

Record both the observation date and the first time that a forecast could have
used the observation. Do not assume a zero reporting delay.

| Source ID | Observation date meaning | Release schedule | Delay and unit | Revision policy | Delay evidence | As-of rule |
| --- | --- | --- | --- | --- | --- | --- |

## Evidence conventions

- Match each source ID to a candidate in the country configuration.
- For every downloaded file, add the source URL, final URL, UTC timestamp,
  status, byte count, SHA-256 and reuse conditions to
  [the manifest](../data/raw/manifest.csv). Remove credentials and signed query strings.
- Record week numbering, week 53, boundary changes, population vintage and
  the coverage of any weather product before combining sources.
- Link to the exact licence or archive its terms where permitted. Keep raw files
  outside version control. Confirm institutional ethics requirements separately.
