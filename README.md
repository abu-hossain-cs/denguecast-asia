# Can District-Level Dengue Alerts Be Trusted? Evaluating the Reliability of Forecasts and Explanations from Explainable AI in Bangladesh

**This is a Bangladesh-only research study. There is no live forecast.**

We study weekly reported hospital admissions in 64 districts, one to four weeks ahead. A district identifies the reporting hospital’s location. The analysis asks when forecasts improve on simple baselines, how reliably they flag busy weeks, and how stable the model explanations are across refits.

## Current status

Protocol v3.5 was registered on OSF on 30 December 2026 ([doi 10.17605/OSF.IO/P2CKH](https://doi.org/10.17605/OSF.IO/P2CKH)) as a retrospective registration. The 2024 and 2025 analyses were done before registration. The paper has not been submitted or peer reviewed.

- **2025 development results.** The ensemble detected 1,338 of 1,477 busy-week decisions (91%) and persistence detected 926 (63%). The ensemble raised 1,029 false alarms in 2,367 alerts. Persistence raised 200 in 1,126. The ensemble did not improve forecast accuracy over persistence (log WIS difference +0.0025, 95% interval −0.0943 to +0.1087).
- **2026 reserved evaluation.** Run once on 30 December 2026. The primary comparison was not estimable, because only 4 of 44 issue dates had complete report histories.
- **Website.** A Bangla and English information site is awaiting review by a registered doctor. Its health text is not in this repository.

Research record:

- [Protocol v3.5, registered version](https://github.com/abu-hossain-cs/dengue-alert-bangladesh/blob/protocol-v3.5/bd35/PROTOCOL-v3.5.md)
- [Research branch](https://github.com/abu-hossain-cs/dengue-alert-bangladesh/tree/bangladesh-v3/bd35)
- Data: [doi 10.17632/xmkrm5mpjt.1](https://doi.org/10.17632/xmkrm5mpjt.1), CC BY 4.0

The earlier Malaysia–Bangladesh design is [archived](https://github.com/abu-hossain-cs/dengue-alert-bangladesh/tree/archive-two-country).
