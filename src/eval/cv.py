"""V2 Phase 2 evaluation framework: honest out-of-sample metrics for calibration models.

Every model maps an observation table (see src/v2/obs_dataset.load_obs) to a
prediction of log10(observed t/yr). Two CV schemes:

  loo   leave-one-observation-out
  loco  leave-one-country-out (grouped k-fold with k = n countries). Japan has
        39/64 points, so this is the honest metric: it asks how well the model
        transfers to a country it has never seen.

Metrics on pooled out-of-fold predictions: log10 RMSE, R2 (vs the observed
mean), Spearman rho, and the calibration slope of obs ~ pred (ideal 1).
`rmse_country_mean` averages per-country RMSE so Japan counts once.
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import HuberRegressor


def _x(d, col):
    return np.log10(d[col].values)


def _y(d):
    return np.log10(d['obs_annual'].values)


class RawMeijer:
    """No fitting: prediction = the model's own emission."""
    name = 'raw'

    def __init__(self, pred='E_raw'):
        self.pred = pred

    def fit(self, d):
        return self

    def predict(self, d):
        return _x(d, self.pred)


class LogLog:
    """log10(obs) = a + b log10(E) [+ c * extra covariates], (weighted) OLS."""

    def __init__(self, pred='E_raw', extra=(), weight=None):
        self.pred, self.extra, self.weight = pred, list(extra), weight
        self.name = 'loglog' + ''.join(f'+{e}' for e in self.extra) + (f'[w={weight}]' if weight else '')

    def _X(self, d):
        return np.column_stack([np.ones(len(d)), _x(d, self.pred)] + [d[e].values for e in self.extra])

    def _w(self, d):
        if self.weight is None:
            return np.ones(len(d))
        if self.weight == 'japan_one_group':
            # every country counts once: weight = 1 / (n obs in that country)
            return 1.0 / d.groupby('country')['country'].transform('size').values
        return d[self.weight].values

    def fit(self, d):
        X, y, sw = self._X(d), _y(d), np.sqrt(self._w(d))
        self.coef_, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
        return self

    def predict(self, d):
        return self._X(d) @ self.coef_


class Huber:
    """Robust log-log line (Huber loss)."""

    def __init__(self, pred='E_raw', epsilon=1.35):
        self.pred, self.epsilon, self.name = pred, epsilon, 'huber'

    def fit(self, d):
        self.m_ = HuberRegressor(epsilon=self.epsilon, alpha=0.0, max_iter=1000).fit(_x(d, self.pred)[:, None], _y(d))
        self.coef_ = np.array([self.m_.intercept_, self.m_.coef_[0]])
        return self

    def predict(self, d):
        return self.m_.predict(_x(d, self.pred)[:, None])


class MixedCountry:
    """log-log with a country random intercept (statsmodels MixedLM).

    Out-of-sample prediction uses fixed effects only (BLUP for seen countries
    would leak information under LOCO; under LOO the country effect is used)."""

    def __init__(self, pred='E_raw', use_blup=False):
        self.pred, self.use_blup, self.name = pred, use_blup, 'mixed_country' + ('_blup' if use_blup else '')

    def fit(self, d):
        import statsmodels.api as sm
        X = sm.add_constant(_x(d, self.pred))
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            self.m_ = sm.MixedLM(_y(d), X, groups=d['country'].values).fit(reml=True)
        self.coef_ = np.asarray(self.m_.fe_params)
        self.re_ = {k: float(np.asarray(v)[0]) for k, v in self.m_.random_effects.items()}
        return self

    def predict(self, d):
        p = self.coef_[0] + self.coef_[1] * _x(d, self.pred)
        if self.use_blup:
            p = p + d['country'].map(self.re_).fillna(0).values
        return p


# --------------------------------------------------------------------------- CV
def oof_predictions(model, d: pd.DataFrame, scheme: str) -> np.ndarray:
    d = d.reset_index(drop=True)
    if scheme == 'insample':
        return model.fit(d).predict(d)
    groups = np.arange(len(d)) if scheme == 'loo' else d['country'].values
    pred = np.full(len(d), np.nan)
    for g in pd.unique(groups):
        te = groups == g
        pred[te] = model.fit(d[~te]).predict(d[te])
    return pred


def metrics(y, p, country=None) -> dict:
    res = y - p
    out = dict(rmse=float(np.sqrt(np.mean(res ** 2))),
               r2=float(1 - np.sum(res ** 2) / np.sum((y - y.mean()) ** 2)),
               spearman=float(stats.spearmanr(p, y).statistic),
               calib_slope=float(stats.linregress(p, y).slope),
               bias=float(np.mean(res)))
    if country is not None:
        out['rmse_country_mean'] = float(pd.Series(res ** 2).groupby(np.asarray(country)).mean().pow(0.5).mean())
    return out


def evaluate(models, d: pd.DataFrame, schemes=('insample', 'loo', 'loco')) -> pd.DataFrame:
    d = d.reset_index(drop=True)
    y = _y(d)
    rows = []
    for m in models:
        for s in schemes:
            p = oof_predictions(m, d, s)
            rows.append(dict(model=m.name, predictor=getattr(m, 'pred', ''), scheme=s, n=len(d),
                             **metrics(y, p, d['country'].values)))
    return pd.DataFrame(rows)


def cluster_bootstrap(model, d: pd.DataFrame, n_boot=2000, seed=42) -> np.ndarray:
    """Resample countries with replacement (keeps Japan's 39 points together)."""
    rng = np.random.default_rng(seed)
    d = d.reset_index(drop=True)
    groups = {c: idx.values for c, idx in d.groupby('country').groups.items()}
    keys = list(groups)
    coefs = []
    for _ in range(n_boot):
        pick = rng.choice(len(keys), len(keys), replace=True)
        idx = np.concatenate([groups[keys[k]] for k in pick])
        db = d.iloc[idx]
        if db['country'].nunique() < 3:
            continue
        coefs.append(model.fit(db).coef_[:2])
    return np.array(coefs)
