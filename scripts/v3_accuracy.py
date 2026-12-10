"""V3 simple accuracy metrics (working copy): how often is each model within 2x, 3x, 10x of the measured flux?

Per analysis unit (the model-test set from v3_other_models.unit_table): Meijer 2021 and Lebreton 2017 as published
(raw), and after a leave-one-out log-log recalibration (OLS on the other units; censoring ignored). Baselines:
a constant (leave-one-out geometric mean of the measurements) and a leave-one-out log-log fit on upstream area.
All fitted predictors are also run leave-one-source-out (all units of the held-out source dropped from the fit),
with and without a method offset (mass converted from item counts vs weighed) and a Europe offset.
Censored units (collection systems = lower bounds) are reported in all units and also excluded ('uncensored').
Share CIs: bootstrap over units (2,000).
Output: data/reference/v3/accuracy_metrics.csv
Run: .river-env/bin/python scripts/v3_accuracy.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v3_other_models as om  # noqa: E402
from v3_revalidate import vis_out  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'data/reference/v3'
FACTORS = (2, 3, 10)


def loo_fit(x, y, groups=None):
    """leave-one-out (or leave-one-group-out) predictions of y from x (OLS on log10); x None = constant"""
    out = np.empty(len(y))
    groups = np.arange(len(y)) if groups is None else np.asarray(groups)
    for i in range(len(y)):
        m = groups != groups[i]
        if x is None:
            out[i] = y[m].mean()
        else:
            b, a = np.polyfit(x[m], y[m], 1)
            out[i] = a + b * x[i]
    return out


def logo_design(cols, y, groups, slope_one=None):
    """leave-one-group-out OLS predictions of y from design columns (intercept added).
    slope_one: a log-prediction column whose slope is fixed at 1 (offset-only correction)."""
    X = np.column_stack([np.ones(len(y))] + list(cols))
    yy = y - (slope_one if slope_one is not None else 0)
    out = np.empty(len(y))
    groups = np.asarray(groups)
    for gname in np.unique(groups):
        te = groups == gname
        b = np.linalg.lstsq(X[~te], yy[~te], rcond=None)[0]
        out[te] = X[te] @ b
    return out + (slope_one if slope_one is not None else 0)


def metrics(err, rng):
    a = np.abs(err)
    r = dict(n=len(err), median_abs_err_dex=np.median(a), mean_err_dex=err.mean(), rmse_dex=np.sqrt((err ** 2).mean()))
    B = rng.integers(0, len(err), (2000, len(err)))
    for f in FACTORS:
        w = a <= np.log10(f)
        bs = w[B].mean(1)
        r[f'within_{f}x'] = w.mean()
        r[f'within_{f}x_lo'], r[f'within_{f}x_hi'] = np.percentile(bs, [2.5, 97.5])
    return r


def main():
    d = om.unit_table()
    d = d[(d.meijer_t_yr > 0) & (d.lebreton_t_yr > 0)].reset_index(drop=True)
    y = np.log10(d.obs_t_yr.values)
    preds = {
        'Meijer 2021 (raw)': np.log10(d.meijer_t_yr.values),
        'Lebreton 2017 (raw)': np.log10(d.lebreton_t_yr.values),
        'Meijer 2021 (recalibrated, LOO)': loo_fit(np.log10(d.meijer_t_yr.values), y),
        'Lebreton 2017 (recalibrated, LOO)': loo_fit(np.log10(d.lebreton_t_yr.values), y),
        'upstream area fit (LOO)': loo_fit(np.log10(d.upland_km2.values), y),
        'constant: geometric mean (LOO)': loo_fit(None, y),
    }
    g = d.source_key.values  # leave-one-campaign(source)-out: the held-out campaign's level is not learned
    preds.update({
        'Meijer 2021 (recalibrated, leave-source-out)': loo_fit(np.log10(d.meijer_t_yr.values), y, g),
        'Lebreton 2017 (recalibrated, leave-source-out)': loo_fit(np.log10(d.lebreton_t_yr.values), y, g),
        'upstream area fit (leave-source-out)': loo_fit(np.log10(d.upland_km2.values), y, g),
        'constant (leave-source-out)': loo_fit(None, y, g),
    })
    # method offsets: item counts converted to mass (visual counting, cameras) vs weighed catches; optional Europe offset
    conv = (d.mass_basis == 'converted').astype(float).values
    eur = d.europe.astype(float).values
    lm, ll, la = np.log10(d.meijer_t_yr.values), np.log10(d.lebreton_t_yr.values), np.log10(d.upland_km2.values)
    preds.update({
        'Meijer + method offset (leave-source-out)': logo_design([lm, conv], y, g),
        'Meijer + method + Europe offsets (leave-source-out)': logo_design([lm, conv, eur], y, g),
        'Meijer slope 1 + method offset (leave-source-out)': logo_design([conv], y, g, slope_one=lm),
        'Lebreton + method offset (leave-source-out)': logo_design([ll, conv], y, g),
        'upstream area + method offset (leave-source-out)': logo_design([la, conv], y, g),
        'constant + method offset (leave-source-out)': logo_design([conv], y, g),
    })
    subsets = {'all units': np.ones(len(d), bool), 'uncensored': ~d.censored.values.astype(bool),
               'Europe': d.europe.values.astype(bool), 'outside Europe': ~d.europe.values.astype(bool)}
    rows = []
    for sname, m in subsets.items():
        for pname, p in preds.items():
            rng = np.random.default_rng(20261209)
            rows.append(dict(subset=sname, predictor=pname, **metrics(p[m] - y[m], rng)))
    r = pd.DataFrame(rows)
    r.to_csv(vis_out(REF / 'accuracy_metrics.csv'), index=False, float_format='%.4g')
    with pd.option_context('display.width', 250):
        print(r[['subset', 'predictor', 'n', 'within_2x', 'within_3x', 'within_10x', 'within_10x_lo', 'within_10x_hi',
                 'median_abs_err_dex', 'mean_err_dex']].round(2).to_string(index=False))


if __name__ == '__main__':
    main()
