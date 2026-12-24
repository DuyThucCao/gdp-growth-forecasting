"""
Pseudo out-of-sample forecasts of U.S. real GDP growth.

Six models are compared at one and four quarters ahead with an expanding window
that starts in 2015Q1. The logic is the same as notebooks/FinalProject_GDP.ipynb.

    python src/run_forecasting_experiment.py             # uses data/panel_cleaned.csv
    python src/run_forecasting_experiment.py --refresh   # rebuilds the panel from FRED
"""

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.linear_model import LassoCV, RidgeCV
from sklearn.model_selection import TimeSeriesSplit
from sklearn.preprocessing import StandardScaler
from statsmodels.regression.linear_model import OLS
from statsmodels.tools import add_constant

ROOT = Path(__file__).resolve().parents[1]
DATA, RESULTS, FIGURES = ROOT / "data", ROOT / "results", ROOT / "figures"

TRAIN_END = "2014-10-01"       # last training quarter, so the first target is 2015Q1
HORIZONS = (1, 4)
K_FACTORS = 3
MODELS = ["NaiveMean", "RW", "RWD", "DiffusionIndex", "Ridge", "Lasso"]
RIDGE_ALPHAS = np.logspace(-3, 4, 30)
LASSO_ALPHAS = np.logspace(-3, 1, 30)

# FRED series and transformation: 2 = first difference, 5 = log difference in percent
PANEL = {
    "INDPRO": 5, "PAYEMS": 5, "UNRATE": 2, "CMRMTSPL": 5, "ICSA": 5,
    "CPIAUCSL": 5, "CPILFESL": 5, "PPIACO": 5, "PCEPILFE": 5,
    "FEDFUNDS": 2, "GS1": 2, "GS10": 2, "TB3MS": 2, "BAA": 2, "AAA": 2,
    "M1SL": 5, "M2SL": 5, "TOTRESNS": 5, "HOUST": 5, "PERMIT": 5,
    "UMCSENT": 2, "TCU": 2, "DCOILWTICO": 5, "AWHMAN": 2,
}


def build_panel_from_fred():
    import pandas_datareader.data as web

    def fetch(code):
        return web.DataReader(code, "fred", "1980-01-01").iloc[:, 0]

    def transform(series, kind):
        return series.diff() if kind == 2 else 100 * np.log(series).diff()

    columns = {"y": transform(fetch("GDPC1"), 5)}
    for code, kind in PANEL.items():
        columns[code] = transform(fetch(code).resample("QS").mean(), kind)
    panel = pd.DataFrame(columns).dropna()
    panel.index.name = "DATE"
    return panel


def forecast_one(y, X, h):
    """Direct h-step forecasts from the last row of (y, X). Uses no later data."""
    out = {"NaiveMean": y.mean(), "RW": y.iloc[-1], "RWD": y.iloc[-1] + h * y.diff().mean()}
    scaler = StandardScaler().fit(X.iloc[:-h].to_numpy())
    Z, z_now = scaler.transform(X.iloc[:-h].to_numpy()), scaler.transform(X.iloc[[-1]].to_numpy())
    target = y.iloc[h:].to_numpy()

    pca = PCA(n_components=K_FACTORS).fit(Z)
    ols = OLS(target, add_constant(pca.transform(Z), has_constant="add")).fit()
    out["DiffusionIndex"] = float(ols.predict(add_constant(pca.transform(z_now), has_constant="add"))[0])

    cv = TimeSeriesSplit(n_splits=min(5, max(2, len(target) // 20)))
    out["Ridge"] = float(RidgeCV(alphas=RIDGE_ALPHAS, cv=cv).fit(Z, target).predict(z_now)[0])
    lasso = LassoCV(alphas=LASSO_ALPHAS, cv=cv, max_iter=20000).fit(Z, target)
    out["Lasso"] = float(lasso.predict(z_now)[0])
    return out


def run(panel):
    y, X = panel["y"], panel.drop(columns="y")
    forecasts = {}
    for h in HORIZONS:
        rows = {}
        for date in y.index[y.index > TRAIN_END]:
            origin = y.index.get_loc(date) - h
            rows[date] = forecast_one(y.iloc[:origin + 1], X.iloc[:origin + 1], h)
        forecasts[h] = pd.DataFrame(rows).T[MODELS]
    return forecasts


def score(y, forecasts):
    rows = []
    for h, table in forecasts.items():
        errors = table.rsub(y.loc[table.index], axis=0)
        msfe = (errors**2).mean()
        for model in MODELS:
            rows.append({"Horizon": h, "Model": model, "MSFE": msfe[model], "MAE": errors[model].abs().mean(),
                         "RelMSFE_vs_RW": msfe[model] / msfe["RW"], "n_obs": len(errors)})
    return pd.DataFrame(rows)


def make_figures(panel, forecasts, results):
    y, X = panel["y"], panel.drop(columns="y")

    fig, ax = plt.subplots(figsize=(9, 3.2))
    ax.plot(y, color="#1f4e79", lw=1.2); ax.axhline(0, color="grey", lw=0.6)
    ax.set_title("U.S. real GDP growth"); ax.set_ylabel("% per quarter")
    fig.tight_layout(); fig.savefig(FIGURES / "01_gdp_growth.png", dpi=150); plt.close(fig)

    share = PCA(n_components=10).fit(StandardScaler().fit_transform(X)).explained_variance_ratio_
    fig, ax = plt.subplots(figsize=(7, 3.4))
    ax.bar(range(1, 11), share, color="#9dc3e6", label="Each factor")
    ax.plot(range(1, 11), share.cumsum(), "o-", color="#1f4e79", label="Cumulative")
    ax.set_xticks(range(1, 11)); ax.set_xlabel("Factor"); ax.set_ylabel("Share of variance")
    ax.set_title("Principal components of the 24-series panel"); ax.legend()
    fig.tight_layout(); fig.savefig(FIGURES / "02_scree.png", dpi=150); plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    for ax, h in zip(axes, HORIZONS):
        rel = results[results["Horizon"] == h].set_index("Model")["RelMSFE_vs_RW"]
        bars = ax.bar(rel.index, rel, color=["#1f4e79" if v < 1 else "#c55a11" for v in rel])
        ax.bar_label(bars, fmt="%.2f", fontsize=8)
        ax.axhline(1, color="black", ls="--", lw=0.8)
        ax.set_title(f"{h} quarter{'s' if h > 1 else ''} ahead"); ax.tick_params(axis="x", rotation=30)
    axes[0].set_ylabel("MSFE relative to random walk")
    fig.tight_layout(); fig.savefig(FIGURES / "03_relative_msfe.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 3.6))
    table = forecasts[4]
    ax.plot(y.loc[table.index], color="black", lw=1.4, label="Actual")
    for model, color in (("NaiveMean", "#7f7f7f"), ("Ridge", "#1f4e79"), ("RW", "#c55a11")):
        ax.plot(table[model], lw=1.1, color=color, label=model)
    ax.set_title("Four-quarter-ahead forecasts against actual growth"); ax.set_ylabel("% per quarter"); ax.legend(ncol=4, fontsize=8)
    fig.tight_layout(); fig.savefig(FIGURES / "04_forecasts_h4.png", dpi=150); plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="rebuild the panel from FRED")
    args = parser.parse_args()
    path = DATA / "panel_cleaned.csv"
    if args.refresh:
        build_panel_from_fred().to_csv(path)
    panel = pd.read_csv(path, index_col="DATE", parse_dates=True)

    FIGURES.mkdir(exist_ok=True)
    forecasts = run(panel)
    results = score(panel["y"], forecasts)
    results.to_csv(RESULTS / "results_table.csv", index=False)
    no_covid = {h: t[t.index.year != 2020] for h, t in forecasts.items()}
    score(panel["y"], no_covid).to_csv(RESULTS / "results_table_excluding_2020.csv", index=False)
    for h, table in forecasts.items():
        table.to_csv(RESULTS / f"forecasts_h{h}.csv", index_label="DATE")
        table.rsub(panel["y"].loc[table.index], axis=0).to_csv(RESULTS / f"errors_h{h}.csv", index_label="DATE")
    make_figures(panel, forecasts, results)
    print(results.round(3).to_string(index=False))
    print("\nExcluding targets in 2020")
    print(score(panel["y"], no_covid).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
