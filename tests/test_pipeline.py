import numpy as np
import pandas as pd
import pytest

from s2turb import evaluate_models, load_matchups, make_synthetic_matchups


@pytest.fixture
def syn_csv(tmp_path):
    p = tmp_path / "syn.csv"
    make_synthetic_matchups(seed=1).to_csv(p, index=False)
    return p


def test_synthetic_shape_and_flag():
    df = make_synthetic_matchups(n_dates=6, per_date=4)
    assert len(df) == 24
    assert df["is_synthetic"].all()
    assert (df["turb_ntu"] > 0).all()


def test_loader_refuses_synthetic_when_real_required(syn_csv):
    with pytest.raises(ValueError):
        load_matchups(syn_csv, "turb_ntu", require_real=True)


def test_loader_missing_column(tmp_path):
    p = tmp_path / "bad.csv"
    pd.DataFrame({"date": ["2026-01-01"], "B4": [0.1]}).to_csv(p, index=False)
    with pytest.raises(KeyError):
        load_matchups(p, "turb_ntu")


def test_cv_runs_and_metrics_are_sane(syn_csv):
    df = load_matchups(syn_csv, "turb_ntu")
    m, preds = evaluate_models(df, "turb_ntu")
    assert set(m["model"]) == set(preds)
    assert (m["RMSE"] > 0).all()
    assert (m["R2"] <= 1).all()
    for obs, pred in preds.values():
        assert len(obs) == len(pred) == len(df)
        assert np.isfinite(pred).all()


def test_cv_needs_enough_dates():
    df = make_synthetic_matchups(n_dates=2, per_date=10)
    with pytest.raises(ValueError):
        evaluate_models(df, "turb_ntu")
