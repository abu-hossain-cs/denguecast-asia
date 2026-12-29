# Offline build record

The private v3 website was recovered from the previous review ZIP, checked against its manifest and copied into a separate v3.2 package. The public repository contains no new medical pages, district cards, source images or reviewer decisions. The [new asset digests](evidence/private_site.sha256) can be compared with the files in the private Prototype directory.

The new build removes the former categorical fields, labels, status sentence and print wording. Fictional examples now use directions instead of letters in both languages. Unavailable evidence is stated explicitly. The service worker uses a new cache identifier. Medical content, triage logic, map geometry, voice files, local-only behaviour and the synthetic separation are unchanged.

Local checks passed in Chromium at 1440 × 1000 and 390 × 844. They included all four leads in both languages, synthetic-only displays, export text, one-page PDF, real-place suppression, 64 combinations for the symptom logic, audio, the 64-shape map, click-only location, denial and outside-country handling, no stored answers or coordinates, offline reload and direct local opening. No physical device or medical validation is implied. Health content remains private and awaits clinician review.
