"""Generate a SYNTHETIC match-up table so the pipeline can be tested end to end.

The data are drawn from an assumed simple physical relationship (red reflectance
increases with turbidity, with noise). They are NOT measurements, say nothing
about any real river, and must never be reported as results.
"""
import numpy as np
import pandas as pd


def make_synthetic_matchups(n_dates=12, per_date=5, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    dates = pd.date_range("2026-11-01", periods=n_dates, freq="7D")
    for d in dates:
        day_effect = rng.normal(0, 0.12)  # shared atmosphere / river state
        for k in range(per_date):
            turb = float(np.exp(rng.normal(np.log(60), 0.7)))  # NTU, log-normal
            tss = max(1.0, turb * rng.normal(1.6, 0.25))        # mg/L
            lt = np.log10(turb)
            b4 = 0.02 + 0.045 * lt + day_effect * 0.02 + rng.normal(0, 0.006)
            b3 = 0.03 + 0.030 * lt + rng.normal(0, 0.005)
            b2 = 0.025 + 0.015 * lt + rng.normal(0, 0.004)
            b5 = 0.02 + 0.040 * lt + rng.normal(0, 0.006)
            b6 = 0.018 + 0.030 * lt + rng.normal(0, 0.005)
            b8 = 0.012 + 0.035 * lt + rng.normal(0, 0.006)
            b11 = 0.005 + 0.010 * lt + rng.normal(0, 0.004)
            rows.append({
                "id": f"SYN_{d:%Y%m%d}_{k}", "date": d.strftime("%Y-%m-%d"),
                "lat": 24.37 + rng.normal(0, 0.01), "lon": 88.60 + rng.normal(0, 0.01),
                "turb_ntu": round(turb, 2), "tss_mgl": round(tss, 2),
                "B2": b2, "B3": b3, "B4": b4, "B5": b5, "B6": b6, "B8": b8, "B11": b11,
                "ndti": (b4 - b3) / (b4 + b3), "ndci": (b5 - b4) / (b5 + b4),
                "mndwi": (b3 - b11) / (b3 + b11),
                "s2_found": 1, "dt_days": int(rng.integers(0, 3)),
                "is_synthetic": True,
            })
    return pd.DataFrame(rows)
