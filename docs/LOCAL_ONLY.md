# Offline intake and rehearsal

**Keep both gates closed. No delivery is requested here.** Use a disconnected, encrypted, access-controlled local volume outside repositories, backup agents, cloud sync and sharing. Install the pinned environment and R dependencies before going offline. Never put an agency file, path, hash, receipt or log in a ticket, chat or Git. Use generic file names at source and an empty private working directory. Use the installed interpreter with Python isolated mode, without a web app or notebook.

## Preflight only

```sh
.venv/bin/python -I -m denguecast.local.intake /private/aggregate.csv --vault /private/vault
```

Use a private POSIX vault (0700). The tool stages a bounded copy in a new sealed directory and leaves the original sealed. An unsafe path or oversized input can be refused before staging. Keep the original isolated either way. The tool emits only a status. Exit 2 means quarantine or refusal. Seek a newly redacted, correctly bounded export without opening the file. Exit 0 means **METADATA_SCREENED_ONLY**. The private receipt never authorises fitting.

* Accepted export envelope for tests and future adaptation only. Plain UTF-8 CSV without quotes or one visible, simply named, macro-free XLSX sheet. Use e.g. aggregate.csv or aggregate.xlsx and Sheet1. Maximum 16 MiB. One row per area and period. Only area_id, period_end, cases and optional period_start and release_date. The provisional code vocabulary MY-01 through MY-16 or BD-A through BD-H does not establish an agency crosswalk.
* First pass checks names, structure, header and every date column. Use literal ISO dates through 2025, even for optional dates. A later date anywhere in those columns, ambiguous serial, extra field, second sheet, formula or missing value in a required date fails closed. Raw bytes must pass through local memory for copying, hashing and delimiter/XML scanning. No case value is interpreted in the metadata pass.
* Only after **all** dates pass, a second private shape check rejects unrecognised area codes and measures outside the unsigned integer or NA grammar. It neither converts nor displays the measures. An identifier disguised as a valid small integer cannot reliably be recognised. This is a conservative schema screen, no guarantee of anonymisation or file safety. Require separate documented agency assurance of aggregate-only contents. Never open an untrusted workbook. Common sync paths are rejected but filesystem names cannot prove a drive is private.

## One command

```sh
.venv/bin/python -I -m denguecast.local.run --rehearse /private/SYNTHETIC
```

Use a new directory, the locked Python environment and the project R libraries on PATH. The rehearsal generates two fictional areas per task, shuffles and screens a local CSV, reassembles it by unique keys and requires exact equality to its deterministic source. It runs the full candidate grid across eight tasks, evaluates the two validation years, selects using validation only and computes eligible 2025 adjustments on a constant vector using calendar dates only. It never constructs protected targets. Timings include fitting and rendering. The matched comparison is a software test. Derived tables and figures come from SYNTHETIC-results.json, stay outside the manuscript and carry a SYNTHETIC mark. Temporary banks are deleted. Only the timing receipt belongs in this repository.

The reserved command below checks the existing fitting gate **before touching the receipt**. It cannot fit agency data. A source-specific decoder, signed-off area crosswalk and separate release are still required. Treating a clean schema as authority to fit would bypass the protocol.

```sh
.venv/bin/python -I -m denguecast.local.run --cleared /private/vault/sealed-ID/receipt.json
```
