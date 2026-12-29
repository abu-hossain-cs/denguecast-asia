"""Fully synthetic scenario analysis. No study input, estimates or fitting."""

from pathlib import Path

import numpy as np
import pandas as pd

from denguecast.bd31 import grade_diagnostic

PROFILES = {
    "Poor": (0.40, 0.32, 0.80),
    "Borderline": (0.60, 0.16, 0.89),
    "Good": (0.85, 0.05, 0.92),
}


def simulate(reps=50000, seed=295011):
    rows = []
    rng = np.random.default_rng(seed)
    for mode in ("Independent", "Four-week shared"):
        for ne in (8, 12):
            # Episodes and common random numbers keep profiles comparable.
            event = np.zeros(33, dtype=int)
            event[4:8] = event[16:20] = 1
            if ne == 12:
                event[24:28] = 1
            i = np.arange(33) if mode == "Independent" else np.arange(33) // 4
            u, v = [rng.random((reps, i.max() + 1))[:, i] for _ in range(2)]
            for profile, (tpr, fpr, cov) in PROFILES.items():
                p = np.where(u < np.where(event, tpr, fpr), 0.65, 0.12)
                grades = grade_diagnostic(np.broadcast_to(event, p.shape), p, v < cov)
                a, b = (int((grades == g).sum()) for g in ("A", "B"))
                share = (a + b) / reps
                rows.append(
                    dict(
                        data="SYNTHETIC",
                        mode=mode,
                        profile=profile,
                        n=33,
                        events=ne,
                        sensitivity=tpr,
                        fpr=fpr,
                        coverage=cov,
                        replicates=reps,
                        n_a=a,
                        n_b=b,
                        n_no_grade=reps - a - b,
                        p_a=a / reps,
                        p_b=b / reps,
                        p_either=share,
                        p_no_grade=(reps - a - b) / reps,
                        mcse=np.sqrt(share * (1 - share) / reps),
                    )
                )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    simulate().to_csv(
        Path(__file__).parent / "evidence/simulation.csv", index=False, float_format="%.6f"
    )
