"""The v2 primary calibration (adopted 2026-12-08 after red-teams 1-6, see DEV_NOTES).

log10 F = a + b log10(E_plastic_only), weighted least squares on the 64 location-matched
observations, where
- partial-year observations are seasonally corrected with Meijer's own month-specific model
  values: obs_annual / s, s = (mean Meijer-modelled t/month over the sampled months * 12) /
  (Meijer annual t/yr at the matched outfalls, E_raw)   [red-team 1; ERA5 confirms Manila]
- weights = 1 / (TAU^2 + sigma_obs^2), sigma_obs = stated observational precision from S3
  (data/reference/s3_obs_precision.csv), TAU = 0.4 dex model noise   [red-team 5]
Sensitivity: SENSITIVITY_MODEL (Japan weighted as one group).
Parallel scenario 'measured only' (red-team 8): measured_only(d) drops the 39 Japanese prefecture
values, which are model estimates (Nihei et al. 2020), not macroplastic measurements; same model.

Usage:
    from src.v2.primary import primary_obs, PRIMARY_MODEL
    d = primary_obs(); m = PRIMARY_MODEL().fit(d)
"""
from pathlib import Path

import numpy as np
import pandas as pd

from src.data.meijer_s3 import MULTI, SINGLE
from src.eval.cv import LogLog
from src.v2.obs_dataset import load_obs

ROOT = Path(__file__).resolve().parents[2]
TAU = 0.4


def season_factor(d: pd.DataFrame) -> pd.Series:
    """s per observation name (1 for full-year observations)."""
    s = pd.Series(1.0, index=d['name'].values)
    annual = d.set_index('name')['E_raw']
    for name, (_, _obs, mod) in MULTI.items():
        if name in s.index and len(mod) < 12:
            s[name] = np.mean(mod) * 12 / annual[name]
    for name, _iso, _obs, mod in SINGLE:
        if name in s.index:
            s[name] = mod * 12 / annual[name]
    return s


def primary_obs(predictors: pd.DataFrame | None = None, sum_cols: tuple = ()) -> pd.DataFrame:
    """load_obs() with seasonally corrected obs_annual (raw kept as obs_annual_raw) and w_ivar."""
    d = load_obs(predictors=predictors, sum_cols=sum_cols)
    s = season_factor(d)
    d['season_factor'] = d['name'].map(s).values
    d['obs_annual_raw'] = d['obs_annual']
    d['obs_annual'] = d['obs_annual'] / d['season_factor']
    prec = pd.read_csv(ROOT / 'data/reference/s3_obs_precision.csv').set_index('name')['sigma_obs_dex']
    d['sigma_obs'] = d['name'].map(prec)
    assert d['sigma_obs'].notna().all(), 'missing sigma_obs for some observations'
    d['w_ivar'] = 1.0 / (TAU ** 2 + d['sigma_obs'] ** 2)
    return d


def PRIMARY_MODEL(extra=()):
    return LogLog('E_plastic_only', extra=extra, weight='w_ivar')


def SENSITIVITY_MODEL(extra=()):
    return LogLog('E_plastic_only', extra=extra, weight='japan_one_group')


def measured_only(d: pd.DataFrame) -> pd.DataFrame:
    """Drop observations whose method_class is 'model_estimate' (data/reference/s3_obs_methods.csv)."""
    meth = pd.read_csv(ROOT / 'data/reference/s3_obs_methods.csv').set_index('name')['method_class']
    mc = d['name'].map(meth)
    assert mc.notna().all(), 'observation without method class'
    return d[mc != 'model_estimate'].reset_index(drop=True)
