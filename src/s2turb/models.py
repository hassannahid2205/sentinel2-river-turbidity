"""Retrieval models and leave-one-date-out cross-validation."""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import LeaveOneGroupOut, cross_val_predict

SIMPLE = ["B4", "ndti"]
MULTI = ["B2", "B3", "B4", "B5", "B6", "B8", "B11", "ndti", "ndci"]


def _models(seed=42):
    return {
        "Linear (B4 + NDTI)": (LinearRegression(), SIMPLE),
        "Random Forest (all bands)": (
            RandomForestRegressor(n_estimators=300, min_samples_leaf=2, random_state=seed),
            MULTI,
        ),
    }


MODELS = list(_models().keys())


def evaluate_models(df, target, seed=42):
    """Leave-one-date-out CV on log10(target). Metrics reported on original scale.

    Grouping by date prevents optimistic bias: points sampled on the same day
    share atmosphere and river state, so random splits would leak information.

    Returns (metrics_df, predictions) where predictions maps model name to
    (observed, predicted) arrays.
    """
    n_dates = df["date"].nunique()
    if n_dates < 3:
        raise ValueError(f"Need at least 3 distinct dates for grouped CV, got {n_dates}.")
    y = np.log10(df[target].clip(lower=0.1))
    rows, preds = [], {}
    for name, (model, feats) in _models(seed).items():
        p = cross_val_predict(model, df[feats], y, groups=df["date"], cv=LeaveOneGroupOut())
        obs, pred = 10 ** y.to_numpy(), 10 ** p
        rows.append({
            "target": target, "model": name, "n": len(df), "n_dates": n_dates,
            "R2": r2_score(obs, pred),
            "RMSE": float(np.sqrt(mean_squared_error(obs, pred))),
            "MAE": mean_absolute_error(obs, pred),
            "MAPE_%": float(np.mean(np.abs((obs - pred) / obs)) * 100),
        })
        preds[name] = (obs, pred)
    return pd.DataFrame(rows).round(3), preds
