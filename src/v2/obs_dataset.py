"""Per-observation modelling table for v2 (location-matched S3 observations).

Columns: name, country, obs_annual, n_months, match_confidence, and predictors
aggregated over each observation's member outfalls:
  E_raw          sum of untouched Meijer 2021 emission
  E_plastic_only sum of Meijer x WaW 3.0 plastic ratio
  E_corrected    sum of notebook-08 E (data fixes + plastic ratio)
  dNL            E_corrected-weighted mean within-country nightlight deviation
"""
from pathlib import Path

import numpy as np
import pandas as pd

from src.v2.nb08_pipeline import build_outfall_predictors

PROC = Path(__file__).resolve().parents[2] / 'data/processed/v2'


def load_obs(drop_unmatched: bool = True, predictors: pd.DataFrame | None = None,
             sum_cols: tuple = ()) -> pd.DataFrame:
    """sum_cols: extra per-outfall emission columns in `predictors` to sum per observation."""
    P = build_outfall_predictors() if predictors is None else predictors
    match = pd.read_csv(PROC / 'observed_flux_matched_v2.csv')
    mem = pd.read_csv(PROC / 'observed_flux_members_v2.csv')
    mem = mem.join(P[['E_corrected', 'E_raw', 'E_plastic_only', 'nl_deviation', 'hi_fix_applied', *sum_cols]],
                   on='outfall_idx')
    mem['w_nl'] = mem['E_corrected'] * mem['nl_deviation']
    agg = mem.groupby('name').agg(E_corrected=('E_corrected', 'sum'), E_raw=('E_raw', 'sum'),
                                  E_plastic_only=('E_plastic_only', 'sum'), wnl=('w_nl', 'sum'),
                                  nl_mean=('nl_deviation', 'mean'), hi_fix=('hi_fix_applied', 'any'))
    agg['dNL'] = np.where(agg['E_corrected'] > 0, agg['wnl'] / agg['E_corrected'].where(agg['E_corrected'] > 0),
                          agg['nl_mean'])
    if sum_cols:
        agg = agg.join(mem.groupby('name')[list(sum_cols)].sum())
    d = match.join(agg[['E_corrected', 'E_raw', 'E_plastic_only', 'dNL', 'hi_fix', *sum_cols]], on='name')
    if drop_unmatched:
        d = d[d['match_method'] != 'not_matchable'].reset_index(drop=True)
    return d
