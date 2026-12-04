"""V2 Phase 2 -- evaluation framework: baselines, robustness variants, bootstrap CIs, external checks.

Run after scripts/match_observations_by_location.py.
Outputs (results/v2/): phase2_cv_table.csv, phase2_bootstrap_coefs.csv, phase2_external_checks.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.eval.cv import Huber, LogLog, MixedCountry, RawMeijer, cluster_bootstrap, evaluate  # noqa: E402
from src.v2.geo import haversine_km, outfall_admin  # noqa: E402
from src.v2.nb08_pipeline import build_outfall_predictors  # noqa: E402
from src.v2.obs_dataset import load_obs  # noqa: E402

RES = ROOT / 'results/v2'


def model_grid():
    m = [RawMeijer('E_raw')]
    for pred in ('E_raw', 'E_plastic_only', 'E_corrected'):
        m += [LogLog(pred), LogLog(pred, extra=['dNL']), Huber(pred), MixedCountry(pred),
              LogLog(pred, weight='japan_one_group'), LogLog(pred, weight='w_months')]
    return m


def main():
    P = build_outfall_predictors()
    d = load_obs(predictors=P)
    d['w_months'] = d['n_months'] / 12
    datasets = {'all': d, 'no_kuantan': d[d.name != 'Kuantan']}

    tabs = []
    for dname, dd in datasets.items():
        t = evaluate(model_grid(), dd)
        t.insert(0, 'dataset', dname)
        tabs.append(t)
    cv = pd.concat(tabs, ignore_index=True)
    RES.mkdir(parents=True, exist_ok=True)
    cv.to_csv(RES / 'phase2_cv_table.csv', index=False)

    pd.set_option('display.width', 250)
    for dname in datasets:
        piv = cv[(cv.dataset == dname) & (cv.scheme != 'insample')].pivot_table(
            index=['predictor', 'model'], columns='scheme', values=['rmse', 'rmse_country_mean', 'spearman', 'calib_slope'])
        piv.columns = [f'{a}_{b}' for a, b in piv.columns]
        print(f'\n=== CV table, dataset={dname} (n={len(datasets[dname])}) ===')
        print(piv.round(3).sort_values('rmse_loco').to_string())

    # ---- cluster bootstrap CIs (countries resampled) ----
    boots = []
    for pred in ('E_raw', 'E_corrected'):
        for m in (LogLog(pred), LogLog(pred, weight='japan_one_group')):
            c = cluster_bootstrap(m, d)
            boots.append(dict(model=m.name, predictor=pred, n_boot=len(c),
                              intercept_med=np.median(c[:, 0]), intercept_lo=np.percentile(c[:, 0], 2.5),
                              intercept_hi=np.percentile(c[:, 0], 97.5), slope_med=np.median(c[:, 1]),
                              slope_lo=np.percentile(c[:, 1], 2.5), slope_hi=np.percentile(c[:, 1], 97.5),
                              p_slope_lt_1=float(np.mean(c[:, 1] < 1))))
    boots = pd.DataFrame(boots)
    boots.to_csv(RES / 'phase2_bootstrap_coefs.csv', index=False)
    print('\n=== Country-cluster bootstrap (n=2000) ===')
    print(boots.round(3).to_string(index=False))

    # ---- external checks (not used in fitting) ----
    ext = pd.read_csv(ROOT / 'data/reference/external_checks.csv')
    adm = outfall_admin()
    up = pd.read_csv(ROOT / 'data/processed/feature_matrix_v1.csv', usecols=['UPLAND_SKM'])['UPLAND_SKM'].values
    fits = {'loglog_raw': LogLog('E_raw').fit(d), 'loglog_raw_japan1': LogLog('E_raw', weight='japan_one_group').fit(d)}
    rows = []
    for _, r in ext.iterrows():
        rec = r.to_dict()
        if pd.notna(r['lat']):
            dist = haversine_km(r['lon'], r['lat'], adm['lon'].values, adm['lat'].values)
            cand = np.where((dist <= 10) & (adm['iso3'].values == r['country']))[0]
            if len(cand):
                i = cand[np.nanargmax(np.nan_to_num(up[cand], nan=-1))]
                row = P.iloc[[i]].assign(obs_annual=np.nan, country=r['country'])
                rec.update(outfall_idx=int(adm.index[i]), meijer_raw_t_yr=float(P['E_raw'].iloc[i]))
                for k, m in fits.items():
                    pred = 10 ** m.predict(row)[0]
                    rec[f'pred_{k}_t_yr'] = pred
                    if pd.notna(r['value_t_yr']):
                        rec[f'resid_{k}_log10'] = np.log10(r['value_t_yr']) - np.log10(pred)
                if pd.notna(r['value_t_yr']):
                    rec['resid_raw_meijer_log10'] = np.log10(r['value_t_yr']) - np.log10(rec['meijer_raw_t_yr'])
        rows.append(rec)
    ext_out = pd.DataFrame(rows)
    ext_out.to_csv(RES / 'phase2_external_checks.csv', index=False)
    print('\n=== External checks (residual = log10(check) - log10(model); not used in fitting) ===')
    cols = [c for c in ext_out.columns if c.startswith(('pred_', 'resid_')) or c in ('check_id', 'check_type', 'value_t_yr', 'meijer_raw_t_yr')]
    print(ext_out[cols].round(2).to_string(index=False))


if __name__ == '__main__':
    main()
