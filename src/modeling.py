"""Model training / evaluation / prediction for HousePrice AI.

Three regressors are compared (same idea as the dashboard design):
Linear Regression, Random Forest and Gradient Boosting.  Each one is trained on
log(price) - the same log transform used in the R analysis - and predictions are
converted back to dollars before the metrics are computed.
"""
from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

from .data import FEATURES, load_encoded

ROOT = Path(__file__).resolve().parent.parent
ARTIFACT_DIR = ROOT / "artifacts"
BUNDLE_PATH = ARTIFACT_DIR / "model_bundle.joblib"
METRICS_PATH = ARTIFACT_DIR / "metrics.json"
SEED = 42


def _make_models(seed: int = SEED) -> dict:
    base = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(
            n_estimators=400, min_samples_leaf=2, max_features=0.7,
            random_state=seed, n_jobs=-1,
        ),
        "Gradient Boosting": GradientBoostingRegressor(
            n_estimators=300, learning_rate=0.03, max_depth=3,
            subsample=0.8, random_state=seed,
        ),
    }
    return {
        name: TransformedTargetRegressor(regressor=m, func=np.log, inverse_func=np.exp)
        for name, m in base.items()
    }


def _scores(y_true, y_pred) -> dict:
    return {
        "RMSE": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "MAE": float(mean_absolute_error(y_true, y_pred)),
        "R2": float(r2_score(y_true, y_pred)),
    }


def train(seed: int = SEED) -> dict:
    """Train every model on an 80/20 split and return a bundle of results."""
    df = load_encoded()
    X, y = df[FEATURES], df["price"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=seed)

    models, rows, preds = {}, [], {}
    for name, model in _make_models(seed).items():
        model.fit(X_tr, y_tr)
        p = model.predict(X_te)
        models[name] = model
        preds[name] = p
        rows.append({"Model": name, **_scores(y_te, p)})

    metrics = pd.DataFrame(rows).set_index("Model")
    best = metrics["R2"].idxmax()

    rf = models["Random Forest"].regressor_
    importance = (
        pd.DataFrame({"feature": FEATURES, "importance": rf.feature_importances_})
        .sort_values("importance", ascending=False)
        .reset_index(drop=True)
    )

    lin = models["Linear Regression"].regressor_
    coefs = pd.DataFrame({"feature": FEATURES, "coef": lin.coef_})
    # coefficients are on the log scale -> approximate % change in price
    coefs["pct_effect"] = (np.exp(coefs["coef"]) - 1) * 100

    test_results = pd.DataFrame({"actual": y_te.to_numpy()}, index=y_te.index)
    for name, p in preds.items():
        test_results[name] = p

    return {
        "models": models,
        "metrics": metrics,
        "best": best,
        "importance": importance,
        "coefs": coefs,
        "test_results": test_results,
        "n_train": len(X_tr),
        "n_test": len(X_te),
        "features": FEATURES,
    }


def save(bundle: dict) -> None:
    ARTIFACT_DIR.mkdir(exist_ok=True)
    joblib.dump(bundle, BUNDLE_PATH, compress=3)
    out = {
        "best_model": bundle["best"],
        "n_train": bundle["n_train"],
        "n_test": bundle["n_test"],
        "metrics": bundle["metrics"].round(4).to_dict(orient="index"),
    }
    METRICS_PATH.write_text(json.dumps(out, indent=2))


def load_or_train() -> dict:
    """Load the saved bundle; retrain (and re-save) if missing or incompatible."""
    if BUNDLE_PATH.exists():
        try:
            return joblib.load(BUNDLE_PATH)
        except Exception:  # e.g. scikit-learn version mismatch
            pass
    bundle = train()
    try:
        save(bundle)
    except OSError:
        pass
    return bundle


def to_frame(inputs: dict) -> pd.DataFrame:
    """Build a one-row feature frame from a dict of UI values."""
    return pd.DataFrame([{f: inputs[f] for f in FEATURES}])


def predict_price(bundle: dict, inputs: dict, model_name: str | None = None) -> dict:
    name = model_name or bundle["best"]
    price = float(bundle["models"][name].predict(to_frame(inputs))[0])
    rmse = float(bundle["metrics"].loc[name, "RMSE"])
    return {
        "price": price,
        "low": max(price - rmse, 0.0),
        "high": price + rmse,
        "model": name,
    }
