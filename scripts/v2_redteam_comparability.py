"""Red-team 5: are the 64 observations comparable (precision, campaign type, match quality)?

Method/source per observation is not recorded in Table S3 or the repo, so methods are NOT
assigned here. Tested instead:
1. Stated observational precision: S3 gives observed lower/midpoint/upper per row; sigma_obs =
   median over the observation's rows of log10(upper/lower)/2 (rows with NoData -> median of all).
   Inverse-variance fit with weights 1/(tau^2 + sigma_obs^2), tau = 0.4 dex model noise.
2. Campaign type: residual mean (offset) and SD by group (annual / full monthly series / partial /
   single month); Levene test for unequal scatter; fit with a group offset.
3. Match quality: high-confidence matches only.
Uses the seasonal k=1 observations (primary after red-team 1) and the uncorrected ones.
Output: results/v2/redteam_comparability_{obs,groups,fits}.csv
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, '/tmp/claude-1000/s/646739993497/scratchpad/pylib')  # pypdf (not in venv)
from pypdf import PdfReader  # noqa: E402
from src.eval.cv import LogLog, cluster_bootstrap, evaluate  # noqa: E402
from src.v2.obs_dataset import load_obs  # noqa: E402

RES = ROOT / 'results/v2'
PDF = ROOT / 'data/raw/meijer2021/aaz5803_sm.pdf'
ALIAS = {'Kuanten': 'Kuantan', 'Cilliwung': 'Ciliwung', 'Rio Motagua': 'Motagua', 'Saigon River': 'Saigon',
         'Meycauayan': 'Meycuayan'}


def obs_sigma():
    rows = []
    for p in PdfReader(PDF).pages[15:19]:
        for line in p.extract_text().splitlines():
            m = re.match(r'^(.*?)\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|year)\s+(.*)$', line)
            if not m:
                continue
            v = m.group(3).split()
            if len(v) < 6:
                continue
            name = ALIAS.get(m.group(1).strip(), m.group(1).strip())
            try:
                lo, hi = float(v[0]), float(v[2])
                rows.append((name, m.group(2), np.log10(hi / lo) / 2 if lo > 0 and hi > lo else np.nan))
            except ValueError:  # NoData
                rows.append((name, m.group(2), np.nan))
    t = pd.DataFrame(rows, columns=['name', 'period', 'sigma'])
    return t.groupby('name')['sigma'].median()


def main():
    d0 = load_obs()
    sf = pd.read_csv(RES / 'redteam_seasonality_obs.csv').set_index('name')['season_factor']
    d1 = d0.copy()
    d1['obs_annual'] = d0['obs_annual'] / d0['name'].map(sf)
    sig = obs_sigma()
    grp = np.select([d0.s3_group.eq('annual'), d0.n_months.ge(12), d0.n_months.eq(1)],
                    ['annual row', 'full monthly series', 'single month'], 'partial series')
    fits, groups = [], []
    for lab, d in [('seasonal k=1', d1), ('uncorrected', d0)]:
        d = d.copy()
        d['sigma_obs'] = d['name'].map(sig)
        d['sigma_obs'] = d['sigma_obs'].fillna(sig.median())
        d['group'] = grp
        d['w_ivar'] = 1 / (0.4 ** 2 + d['sigma_obs'] ** 2)
        d['resid'] = np.log10(d.obs_annual) - LogLog('E_plastic_only').fit(d).predict(d)
        for g, x in d.groupby('group'):
            groups.append(dict(obs=lab, group=g, n=len(x), n_countries=x.country.nunique(),
                               mean_resid=x.resid.mean(), sd_resid=x.resid.std(), median_sigma_obs=x.sigma_obs.median()))
        lev = stats.levene(*[x.resid.values for _, x in d.groupby('group')])
        for g in ['annual row', 'single month']:
            d[f'is_{g.split()[0]}'] = (d.group == g).astype(float)
        variants = [('unweighted', d, {}),
                    ('inverse-variance (tau 0.4 + stated obs precision)', d, dict(weight='w_ivar')),
                    ('+ campaign-type offsets', d, dict(extra=['is_annual', 'is_single'])),
                    ('high-confidence matches only', d[d.match_confidence.eq('high')].reset_index(drop=True), {})]
        for vl, dd, kw in variants:
            m = LogLog('E_plastic_only', **kw).fit(dd)
            bt = cluster_bootstrap(LogLog('E_plastic_only', **kw), dd, n_boot=1000)[:, 1]
            rm = evaluate([LogLog('E_plastic_only', **kw)], dd, schemes=('loco',)).iloc[0]['rmse']
            row = dict(obs=lab, variant=vl, n=len(dd), n_countries=dd.country.nunique(), b=m.coef_[1],
                       b_lo=np.percentile(bt, 2.5), b_hi=np.percentile(bt, 97.5), p_b_lt_1=(bt < 1).mean(),
                       rmse_loco=rm, levene_p_all=lev.pvalue)
            if 'extra' in kw:
                row.update(offset_annual=m.coef_[2], offset_single=m.coef_[3])
            fits.append(row)
        if lab == 'seasonal k=1':
            d[['name', 'country', 'group', 'n_months', 'match_confidence', 'sigma_obs', 'resid']].to_csv(
                RES / 'redteam_comparability_obs.csv', index=False)
    pd.set_option('display.width', 230)
    for nm, t in [('groups', groups), ('fits', fits)]:
        t = pd.DataFrame(t)
        t.to_csv(RES / f'redteam_comparability_{nm}.csv', index=False)
        print(f'\n== {nm} ==')
        print(t.round(3).to_string(index=False))
    print('\nstated obs precision (sigma, dex): ', sig.describe().round(2).to_dict())


if __name__ == '__main__':
    main()
