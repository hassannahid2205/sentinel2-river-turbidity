"""Loading and validating match-up tables (GEE export joined with in situ data)."""
import pandas as pd

REQUIRED = ["date", "B4", "ndti"]
SYNTHETIC_WARNING = (
    "SYNTHETIC DATA: generated for pipeline testing only. "
    "Results from it must never be reported as real findings."
)


def load_matchups(path, target, require_real=False):
    """Read a match-up CSV and return only usable rows for `target`.

    Parameters
    ----------
    path : str
        CSV exported from gee/gee_s2_matchup.js (with in situ columns).
    target : str
        Column name, e.g. "turb_ntu" or "tss_mgl".
    require_real : bool
        If True, refuse to load files flagged as synthetic (use for real runs).
    """
    df = pd.read_csv(path)
    if "is_synthetic" in df.columns and df["is_synthetic"].astype(bool).any():
        if require_real:
            raise ValueError("Refusing to load synthetic data with require_real=True.")
        print(SYNTHETIC_WARNING)
    missing = [c for c in REQUIRED + [target] if c not in df.columns]
    if missing:
        raise KeyError(f"Missing required columns: {missing}")
    if "s2_found" in df.columns:
        df = df[df["s2_found"] == 1]
    df = df.dropna(subset=REQUIRED + [target]).copy()
    df = df[df[target] > 0]
    return df.reset_index(drop=True)
