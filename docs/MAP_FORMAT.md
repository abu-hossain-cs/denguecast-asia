# Map exchange contract v1

This is a design for future review. Public loading and weekly production are disabled. No feed or uploaded file is read by the site. The [isolated validator](../site/live/contract.mjs) has an empty trusted catalogue. Passing a structure test never confers clearance.

One UTF-8 JSON object per area, model and target, at most 8 KiB. All eight fields are compulsory. Reject extra fields. The publisher would have to attest to the exact file bytes independently of the producer. No release is approved.

| Field | Rule |
| --- | --- |
| schema_version | Exact string `dca-map/1` |
| area_id | One of the pinned geographic codes, subject to a future agency crosswalk |
| issue_date | Local calendar date in YYYY-MM-DD |
| target_date | Local period end in YYYY-MM-DD after issue |
| model_version | Immutable identifier using letters, numbers, dots, dashes or underscores |
| intervals | Object containing lower90, lower50, median, upper50 and upper90, all finite, nonnegative and ordered. Central intervals are nested. |
| data_status | Exact string `verified`. Reject synthetic, mixed, provisional and unverified inputs. |
| protocol_tag | Exact string `protocol-v2.1` |

Dates alone cannot establish issue-time compliance. Before any future publication, require a separately authorised release process to verify dated evidence, geography, permissions, calendar membership, issue-archive timestamp, model identity and the immutable digest against a trusted source. No such records exist here. Never use a historical hindcast as a prospective forecast. No query string, environment switch or in-file field can activate this code.
